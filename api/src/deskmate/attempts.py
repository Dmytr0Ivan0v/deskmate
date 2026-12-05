"""attempts: a student's run of a test -> answers -> right answers and level."""

from datetime import UTC, datetime
from pathlib import Path

from fastapi import Response
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from deskmate.levels import level_for
from deskmate.models import Answer, Attempt, Question, School, Student, Test
from deskmate.report import Report, render


async def current_test(session: AsyncSession, school_id: int) -> Test | None:
    return await session.scalar(
        select(Test).where(Test.school_id == school_id).order_by(Test.created_at.desc(), Test.id.desc()).limit(1))


async def size_of(session: AsyncSession, test_id: int) -> int:
    return await session.scalar(select(func.count()).where(Question.test_id == test_id))


async def questions_of(session: AsyncSession, test_id: int) -> list[Question]:
    return list(await session.scalars(select(Question).where(Question.test_id == test_id).order_by(Question.number)))


async def answer(session: AsyncSession, attempt: Attempt, question: Question, choice: str) -> int:
    # going back to a question replaces the answer
    await session.execute(
        insert(Answer).values(attempt_id=attempt.id, question_id=question.id, choice=choice)
        .on_conflict_do_update(index_elements=['attempt_id', 'question_id'], set_={'choice': choice}))
    return await session.scalar(select(func.count()).where(Answer.attempt_id == attempt.id))


async def choices_of(session: AsyncSession, attempt_id: int) -> dict[int, str]:
    rows = await session.execute(select(Answer.question_id, Answer.choice).where(Answer.attempt_id == attempt_id))
    return dict(rows.all())


def finish(attempt: Attempt, questions: list[Question], choices: dict[int, str], thresholds: dict[str, float]) -> None:
    attempt.right = sum(choices.get(q.id) == q.correct for q in questions)
    attempt.level = level_for(attempt.right, len(questions), thresholds)
    attempt.finished_at = datetime.now(UTC)


async def report_of(session: AsyncSession, school: School, student: Student, attempt: Attempt) -> Report:
    # of a finished attempt
    test = await session.get(Test, attempt.test_id)
    return Report(
        school=school.name, accent=school.accent, student=student.name, test=test.name,
        finished_at=attempt.finished_at, right=attempt.right, level=attempt.level,
        questions=await questions_of(session, attempt.test_id),
        choices=await choices_of(session, attempt.id),
    )


async def pdf_of(
    session: AsyncSession, school: School, student: Student, attempt: Attempt, lang: str, fonts: dict[str, Path],
) -> bytes:
    report = await report_of(session, school, student, attempt)
    return await run_in_threadpool(render, report, lang, fonts)


def download(content: bytes, name: str) -> Response:
    return Response(content, media_type='application/pdf',
                    headers={'Content-Disposition': f'attachment; filename="{name}"'})
