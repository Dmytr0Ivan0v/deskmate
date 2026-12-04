"""sandbox: one button -> a school for an hour with made-up students and the visitor's own results; and its deletion."""

import asyncio
import random
import secrets
from datetime import UTC, datetime, timedelta

import yaml
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy import Row, delete, exists, select
from sqlalchemy.exc import DBAPIError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from deskmate import attempts, browser, events, schools
from deskmate.config import Config
from deskmate.levels import level_for
from deskmate.models import Answer, Attempt, Group, Question, School, Student


def made_up_choices(rng: random.Random, questions: list[Question], right: int) -> dict[int, str]:
    # the questions go from A1 to C1, so the right answers lean to the first ones
    order = sorted(questions, key=lambda q: q.number + rng.uniform(0, 6))
    hits = {q.id for q in order[:right]}
    return {
        q.id: q.correct if q.id in hits else rng.choice([key for key in q.options if key != q.correct])
        for q in questions
    }


async def add_attempt(
    session: AsyncSession, student_id: int, test_id: int, choices: dict[int, str], right: int, level: str,
    finished_at: datetime,
) -> None:
    attempt = Attempt(student_id=student_id, test_id=test_id, started_at=finished_at - timedelta(minutes=6),
                      finished_at=finished_at, right=right, level=level)
    session.add(attempt)
    await session.flush()
    session.add_all(Answer(attempt_id=attempt.id, question_id=q, choice=c) for q, c in choices.items())


async def add_made_up(
    session: AsyncSession, config: Config, school: School, test_id: int, questions: list[Question], now: datetime,
) -> None:
    with config.sandbox.demo.open(encoding='utf-8') as f:
        demo = yaml.safe_load(f)
    rng = random.Random()
    for name, members in [(g['name'], g['students']) for g in demo['groups']] + [(None, demo['ungrouped'])]:
        group = Group(school_id=school.id, name=name) if name else None
        if group:
            session.add(group)
            await session.flush()
        for s in members:
            student = Student(school_id=school.id, group_id=group.id if group else None, name=s['name'])
            session.add(student)
            await session.flush()
            if 'right' not in s:
                continue
            if s['right'] > len(questions):
                raise ValueError(f'{config.sandbox.demo}: {s["name"]}: {s["right"]} right of {len(questions)}')
            finished_at = now - timedelta(days=s['took'], minutes=rng.randint(10, 300))
            level = level_for(s['right'], len(questions), config.levels)
            choices = made_up_choices(rng, questions, s['right'])
            await add_attempt(session, student.id, test_id, choices, s['right'], level, finished_at)


async def visitor_attempts(session: AsyncSession, redis: Redis, sid: str) -> list[Row]:
    # the visitor's finished attempts in the permanent schools, the latest last: (attempt, name, accent)
    return list((await session.execute(
        select(Attempt, Student.name, School.accent).join(Student, Student.id == Attempt.student_id)
        .join(School, School.id == Student.school_id)
        .where(Attempt.student_id.in_(await browser.students_of(redis, sid)), Attempt.finished_at.is_not(None),
               School.expires_at.is_(None))
        .order_by(Attempt.finished_at)
    )).all())


def accent_of(rows: list[Row], config: Config) -> str:
    # the school the visitor tried last; without a test the first one, so the start screen and the sandbox agree
    return rows[-1].accent if rows else config.schools[0].accent


async def copy_visitor(
    session: AsyncSession, school: School, test_id: int, questions: list[Question], rows: list[Row],
) -> int | None:
    # the attempts -> one student of the sandbox
    if not rows:
        return None
    you = Student(school_id=school.id, name=rows[-1].name)
    session.add(you)
    await session.flush()
    # the permanent schools have only the level test the sandbox starts with: question numbers match
    by_number = {q.number: q.id for q in questions}
    for attempt, _, _ in rows:
        answers = await session.execute(
            select(Question.number, Answer.choice).join(Answer, Answer.question_id == Question.id)
            .where(Answer.attempt_id == attempt.id))
        choices = {by_number[number]: choice for number, choice in answers}
        await add_attempt(session, you.id, test_id, choices, attempt.right, attempt.level, attempt.finished_at)
    return you.id


async def create(session: AsyncSession, redis: Redis, config: Config, sid: str) -> School:
    now = datetime.now(UTC)
    rows = await visitor_attempts(session, redis, sid)
    school = await schools.open_school(
        session, f'demo-{secrets.token_hex(4)}', config.sandbox.name, accent_of(rows, config), schools.start_of(config),
        expires_at=now + timedelta(minutes=config.sandbox.minutes))
    test = await attempts.current_test(session, school.id)
    questions = await attempts.questions_of(session, test.id)
    await add_made_up(session, config, school, test.id, questions, now)
    you = await copy_visitor(session, school, test.id, questions, rows)
    await session.commit()
    await browser.remember(redis, sid, browser.SANDBOX, school.id, config.browser_days)
    # the student link of the sandbox opens as the same student
    if you:
        await browser.remember(redis, sid, school.id, you, config.browser_days)
    return school


async def sweep(session: AsyncSession, browser_days: int, now: datetime) -> tuple[int, int]:
    # every row of a school goes with it, see models.py
    sandboxes = await session.execute(delete(School).where(School.expires_at <= now))
    # a guest stays while taking tests; one idle as long as the cookie lives goes
    cutoff = now - timedelta(days=browser_days)
    busy = exists().where(Attempt.student_id == Student.id, Attempt.started_at >= cutoff)
    guests = await session.execute(delete(Student).where(Student.tg_id.is_(None), Student.created_at < cutoff, ~busy))
    await session.commit()
    return sandboxes.rowcount, guests.rowcount


async def sweeper(sessions: async_sessionmaker, redis: Redis, config: Config) -> None:
    while True:
        try:
            async with sessions() as session:
                sandboxes, guests = await sweep(session, config.browser_days, datetime.now(UTC))
            if sandboxes or guests:
                await events.emit(redis, 'system', f'sweep -> {sandboxes} sandboxes, {guests} guests deleted')
        except (DBAPIError, RedisError):
            # PostgreSQL or Redis is restarting: the next round deletes what this one could not
            pass
        await asyncio.sleep(config.sandbox.sweep_minutes * 60)
