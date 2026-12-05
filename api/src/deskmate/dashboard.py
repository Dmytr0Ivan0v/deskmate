"""dashboard: HTTP routes of the teacher's dashboard under /api/dashboard; a visitor teaches only their own sandbox."""

from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from deskmate import attempts, browser, decks, events, sandbox
from deskmate.access import BrowserCookie, Db, own_sandbox, sandbox_of
from deskmate.levels import level_for
from deskmate.models import Attempt, Deck, Group, Question, School, Student, Test
from deskmate.report import pdf_name
from deskmate.tests import FormatError, add_test, parse_test

router = APIRouter(prefix='/api/dashboard')

Sandbox = Annotated[School, Depends(sandbox_of)]


def average(results: list[Attempt], totals: dict[int, int], thresholds: dict[str, float]) -> str | None:
    # the level of all their answers together
    if not results:
        return None
    return level_for(sum(a.right for a in results), sum(totals[a.test_id] for a in results), thresholds)


async def overview(request: Request, session: AsyncSession, school: School, sid: str | None) -> dict:
    thresholds = request.app.state.res.config.levels
    groups = list(await session.scalars(select(Group).where(Group.school_id == school.id).order_by(Group.id)))
    students = list(await session.scalars(select(Student).where(Student.school_id == school.id).order_by(Student.id)))
    tests = (await session.execute(
        select(Test, func.count(Question.id)).join(Question, Question.test_id == Test.id)
        .where(Test.school_id == school.id).group_by(Test.id).order_by(Test.created_at.desc(), Test.id.desc())
    )).all()
    results = list(await session.scalars(
        select(Attempt).join(Student, Student.id == Attempt.student_id)
        .where(Student.school_id == school.id, Attempt.finished_at.is_not(None))
        .order_by(Attempt.finished_at.desc())
    ))
    totals = {test.id: count for test, count in tests}
    latest: dict[int, Attempt] = {}
    for a in results:
        latest.setdefault(a.student_id, a)
    you = await browser.student_of(request.app.state.res.redis, sid, school.id) if sid else None
    limits = request.app.state.res.config.sandbox
    # the level test every school starts with is the oldest
    first = min(t.id for t, _ in tests)
    return {
        'school': {'slug': school.slug, 'name': school.name, 'accent': school.accent, 'expires_at': school.expires_at},
        'stats': {
            'students': len(students),
            'groups': len(groups),
            'taken': len(results),
            'level': average(list(latest.values()), totals, thresholds),
        },
        'groups': [
            {
                'id': g.id,
                'name': g.name,
                'students': sum(s.group_id == g.id for s in students),
                'level': average([latest[s.id] for s in students if s.group_id == g.id and s.id in latest],
                                 totals, thresholds),
            }
            for g in groups
        ],
        'students': [{'id': s.id, 'name': s.name, 'group_id': s.group_id, 'you': s.id == you} for s in students],
        'results': [
            {'id': a.id, 'student_id': a.student_id, 'test_id': a.test_id, 'right': a.right,
             'total': totals[a.test_id], 'level': a.level, 'finished_at': a.finished_at}
            for a in results
        ],
        'tests': [
            {'id': t.id, 'name': t.name, 'questions': count, 'created_at': t.created_at, 'current': i == 0,
             'own': t.id != first}
            for i, (t, count) in enumerate(tests)
        ],
        'decks': [
            {'id': d.id, 'name': d.name, 'level': d.level, 'cards': count, 'created_at': d.created_at}
            for d, count in await decks.decks_of(session, school.id)
        ],
        'limits': {'tests': limits.max_tests, 'decks': limits.max_decks},
    }


@router.post('/sandbox')
async def open_sandbox(request: Request, response: Response, session: Db, sid: BrowserCookie = None) -> dict:
    # one sandbox a visitor at a time: the button opens the live one again
    res = request.app.state.res
    school = await own_sandbox(request, session, sid)
    sid = sid or browser.new_sid()
    if school is None:
        live = await session.scalar(select(func.count()).select_from(School).where(School.expires_at.is_not(None)))
        if live >= res.config.sandbox.max_live:
            raise HTTPException(503, {'code': 'busy'})
        school = await sandbox.create(session, res.redis, res.config, sid)
        await events.record(request, school, f'sandbox open -> {res.config.sandbox.minutes} min, demo data')
    browser.give_cookie(response, sid, res.config.browser_days)
    return await overview(request, session, school, sid)


@router.get('')
async def get_dashboard(
    request: Request, session: Db, school: Annotated[School | None, Depends(own_sandbox)], sid: BrowserCookie = None,
) -> dict:
    # no sandbox yet: the page offers the button, in the colours the sandbox will have; a normal answer, not an error
    if school is None:
        rows = await sandbox.visitor_attempts(session, request.app.state.res.redis, sid) if sid else []
        return {'start': {'accent': sandbox.accent_of(rows, request.app.state.res.config)}}
    return await overview(request, session, school, sid)


class Move(BaseModel):
    group_id: int | None


@router.put('/students/{student_id}')
async def move(
    student_id: int, body: Move, request: Request, session: Db, school: Sandbox, sid: BrowserCookie = None,
) -> dict:
    student = await session.get(Student, student_id)
    group = await session.get(Group, body.group_id) if body.group_id else None
    # another school's student or group looks the same as a missing one
    if student is None or student.school_id != school.id:
        raise HTTPException(404, 'student')
    if body.group_id and (group is None or group.school_id != school.id):
        raise HTTPException(404, 'group')
    student.group_id = body.group_id
    await session.commit()
    await events.record(request, school, 'student -> another group')
    return await overview(request, session, school, sid)


@router.post('/tests')
async def upload(request: Request, session: Db, school: Sandbox, name: str = '', sid: BrowserCookie = None) -> dict:
    # the body is the .txt itself; the newest test is the one students take
    limits = request.app.state.res.config.sandbox
    body = await request.body()
    if len(body) > limits.upload_kb * 1024:
        raise HTTPException(413, {'code': 'too_big', 'kb': limits.upload_kb})
    # all but the level test the school started with
    own = await session.scalar(select(func.count()).select_from(Test).where(Test.school_id == school.id)) - 1
    if own >= limits.max_tests:
        raise HTTPException(409, {'code': 'too_many_tests', 'max': limits.max_tests})
    try:
        # editors on Windows start the file with a BOM
        text = body.decode('utf-8-sig')
    except UnicodeDecodeError as error:
        raise HTTPException(400, {'code': 'encoding'}) from error
    try:
        parsed = parse_test(text)
    except FormatError as error:
        await events.record(request, school, f'test upload .txt rejected -> line {error.line}')
        raise HTTPException(422, {'code': 'format', 'line': error.line, 'reason': error.reason}) from error
    if len(parsed.questions) > limits.max_questions:
        raise HTTPException(422, {'code': 'too_many', 'max': limits.max_questions})
    test_name = (parsed.name or Path(name).stem or 'Test')[:80]
    if await session.scalar(select(Test.id).where(Test.school_id == school.id, Test.name == test_name)):
        raise HTTPException(409, {'code': 'name_taken', 'name': test_name})
    await add_test(session, school.id, test_name, parsed.questions)
    await session.commit()
    await events.record(request, school, f'test upload .txt -> {len(parsed.questions)} questions')
    return await overview(request, session, school, sid)


class NewDeck(BaseModel):
    name: str
    text: str                    # one card per line: 'word - meaning'


@router.post('/decks')
async def add_deck(body: NewDeck, request: Request, session: Db, school: Sandbox, sid: BrowserCookie = None) -> dict:
    # by hand, no model: the cards have no mp3, the student's browser reads them aloud
    limits = request.app.state.res.config.sandbox
    own = await session.scalar(
        select(func.count()).select_from(Deck).where(Deck.school_id == school.id, Deck.level.is_(None))
    )
    if own >= limits.max_decks:
        raise HTTPException(409, {'code': 'too_many_decks', 'max': limits.max_decks})
    name = body.name.strip()[:80]
    if not name:
        raise HTTPException(422, {'code': 'no_name'})
    try:
        cards = decks.parse_cards(body.text)
    except FormatError as error:
        await events.record(request, school, f'deck add rejected -> line {error.line}')
        raise HTTPException(422, {'code': 'format', 'line': error.line, 'reason': error.reason}) from error
    if len(cards) > limits.max_cards:
        raise HTTPException(422, {'code': 'too_many_cards', 'max': limits.max_cards})
    if await session.scalar(select(Deck.id).where(Deck.school_id == school.id, Deck.name == name)):
        raise HTTPException(409, {'code': 'name_taken', 'name': name})
    await decks.add_deck(session, school.id, name, cards)
    await session.commit()
    await events.record(request, school, f'deck add -> {len(cards)} cards')
    return await overview(request, session, school, sid)


@router.get('/attempts/{attempt_id}/pdf')
async def pdf(
    attempt_id: int, request: Request, session: Db, school: Sandbox, lang: Literal['en', 'uk'] = 'en',
) -> Response:
    attempt = await session.get(Attempt, attempt_id)
    student = await session.get(Student, attempt.student_id) if attempt else None
    if student is None or student.school_id != school.id or attempt.finished_at is None:
        raise HTTPException(404, 'attempt')
    content = await attempts.pdf_of(session, school, student, attempt, lang, request.app.state.res.config.pdf_fonts)
    return attempts.download(content, pdf_name(school.slug, attempt.level))
