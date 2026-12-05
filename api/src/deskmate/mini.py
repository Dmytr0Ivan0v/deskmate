"""mini: HTTP routes of the Mini App under /api/mini/{slug}; every row is looked up within the school.

Inside Telegram the app sends 'Authorization: tma <initData>', signed with the school's bot token;
in a browser a cookie stands for a guest student.
"""

from datetime import UTC, datetime
from typing import Annotated, Literal

from aiogram.exceptions import TelegramAPIError
from aiogram.types import BufferedInputFile
from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from deskmate import attempts, browser, decks, events, initdata, students
from deskmate.access import BrowserCookie, Db, school_of
from deskmate.initdata import TelegramUser
from deskmate.models import Attempt, Deck, Question, School, Student
from deskmate.report import caption, pdf_name, render

router = APIRouter(prefix='/api/mini/{slug}')

Lang = Literal['en', 'uk']
InitData = Annotated[str | None, Header(alias='Authorization')]


def telegram_user(request: Request, school: School, authorization: str) -> TelegramUser:
    res = request.app.state.res
    bot = res.bots.get(school.slug)
    scheme, _, init_data = authorization.partition(' ')
    # signed by another school's bot is as good as forged
    user = initdata.verify(init_data, bot.token, res.config.init_data_hours * 3600) if bot and scheme == 'tma' else None
    if user is None:
        raise HTTPException(401, 'init_data')
    return user


async def student_of(
    session: Db, request: Request, school: Annotated[School, Depends(school_of)],
    sid: BrowserCookie = None, authorization: InitData = None,
) -> Student:
    if authorization:
        user = telegram_user(request, school, authorization)
        student = await session.scalar(select(Student).where(Student.school_id == school.id, Student.tg_id == user.id))
    else:
        student_id = await browser.student_of(request.app.state.res.redis, sid, school.id) if sid else None
        student = await session.get(Student, student_id) if student_id else None
    if student is None or student.school_id != school.id:
        raise HTTPException(401, 'no_student')
    return student


async def attempt_of(attempt_id: int, session: Db, student: Annotated[Student, Depends(student_of)]) -> Attempt:
    attempt = await session.get(Attempt, attempt_id)
    # someone else's attempt looks the same as a missing one
    if attempt is None or attempt.student_id != student.id:
        raise HTTPException(404, 'attempt')
    return attempt


async def opened(session: AsyncSession, school: School, student: Student, telegram: bool) -> dict:
    # the home screen tells how long the current test is; a sandbox teacher may have uploaded another
    test = await attempts.current_test(session, school.id)
    return {
        'school': {'slug': school.slug, 'name': school.name, 'accent': school.accent},
        'student': {'name': student.name},
        'telegram': telegram,
        'questions': await attempts.size_of(session, test.id) if test else 0,
    }


@router.post('/open')
async def open_app(
    session: Db, request: Request, response: Response, school: Annotated[School, Depends(school_of)],
    sid: BrowserCookie = None, authorization: InitData = None,
) -> dict:
    res = request.app.state.res
    if authorization:
        user = telegram_user(request, school, authorization)
        student = await students.from_telegram(session, school.id, user.id, user.name)
        await session.commit()
        await events.record(request, school, 'mini app open -> telegram')
        return await opened(session, school, student, telegram=True)

    sid = sid or browser.new_sid()
    student_id = await browser.student_of(res.redis, sid, school.id)
    student = await session.get(Student, student_id) if student_id else None
    if student is None or student.school_id != school.id:
        student = Student(school_id=school.id, name=browser.guest_name())
        session.add(student)
        await session.commit()
    await browser.remember(res.redis, sid, school.id, student.id, res.config.browser_days)
    browser.give_cookie(response, sid, res.config.browser_days)
    await events.record(request, school, 'mini app open -> browser')
    return await opened(session, school, student, telegram=False)


@router.get('/test')
async def get_test(session: Db, school: Annotated[School, Depends(school_of)]) -> dict:
    test = await attempts.current_test(session, school.id)
    if test is None:
        raise HTTPException(404, 'test')
    questions = await attempts.questions_of(session, test.id)
    return {
        'id': test.id,
        'name': test.name,
        'questions': [{'id': q.id, 'number': q.number, 'text': q.text, 'options': q.options} for q in questions],
    }


@router.get('/decks')
async def get_decks(session: Db, school: Annotated[School, Depends(school_of)]) -> list[dict]:
    # like the test, the decks are the school's, not a student's: what a student knows stays in their app
    return [{'id': d.id, 'name': d.name, 'level': d.level, 'cards': count}
            for d, count in await decks.decks_of(session, school.id)]


@router.get('/decks/{deck_id}')
async def get_deck(
    deck_id: int, request: Request, session: Db, school: Annotated[School, Depends(school_of)],
) -> dict:
    deck = await session.get(Deck, deck_id)
    if deck is None or deck.school_id != school.id:
        raise HTTPException(404, 'deck')
    cards = await decks.cards_of(session, deck.id)
    await events.record(request, school, f'deck {deck.level or "of the teacher"} -> {len(cards)} cards')
    return {
        'id': deck.id,
        'name': deck.name,
        'level': deck.level,
        'cards': [{'id': c.id, 'term': c.term, 'meaning': c.meaning, 'translation': c.translation, 'audio': c.audio}
                  for c in cards],
    }


class Start(BaseModel):
    test_id: int


@router.post('/attempts')
async def start(
    body: Start, request: Request, session: Db, school: Annotated[School, Depends(school_of)],
    student: Annotated[Student, Depends(student_of)],
) -> dict:
    test = await attempts.current_test(session, student.school_id)
    if test is None or test.id != body.test_id:
        raise HTTPException(404, 'test')
    attempt = Attempt(student_id=student.id, test_id=test.id)
    session.add(attempt)
    await session.commit()
    await events.record(request, school, f'test start -> {await attempts.size_of(session, test.id)} questions')
    return {'id': attempt.id}


class Choice(BaseModel):
    choice: str


@router.put('/attempts/{attempt_id}/answers/{question_id}')
async def put_answer(
    question_id: int, body: Choice, request: Request, session: Db, school: Annotated[School, Depends(school_of)],
    attempt: Annotated[Attempt, Depends(attempt_of)],
) -> dict:
    if attempt.finished_at is not None:
        raise HTTPException(409, 'finished')
    question = await session.get(Question, question_id)
    if question is None or question.test_id != attempt.test_id:
        raise HTTPException(404, 'question')
    if body.choice not in question.options:
        raise HTTPException(400, 'choice')
    answered = await attempts.answer(session, attempt, question, body.choice)
    await session.commit()
    total = await attempts.size_of(session, attempt.test_id)
    await events.record(request, school, f'answer {answered}/{total} -> postgres')
    return {'answered': answered}


@router.post('/attempts/{attempt_id}/finish')
async def finish(
    request: Request, session: Db, school: Annotated[School, Depends(school_of)],
    attempt: Annotated[Attempt, Depends(attempt_of)],
) -> dict:
    questions = await attempts.questions_of(session, attempt.test_id)
    if attempt.finished_at is None:
        choices = await attempts.choices_of(session, attempt.id)
        if len(choices) < len(questions):
            raise HTTPException(409, 'unanswered')
        attempts.finish(attempt, questions, choices, request.app.state.res.config.levels)
        await session.commit()
        await events.record(request, school, f'result {attempt.level} ({attempt.right}/{len(questions)}) -> postgres')
    return {'right': attempt.right, 'total': len(questions), 'level': attempt.level}


@router.get('/attempts/{attempt_id}/pdf')
async def pdf(
    request: Request, session: Db, school: Annotated[School, Depends(school_of)],
    student: Annotated[Student, Depends(student_of)], attempt: Annotated[Attempt, Depends(attempt_of)],
    lang: Lang = 'en',
) -> Response:
    if attempt.finished_at is None:
        raise HTTPException(409, 'unfinished')
    content = await attempts.pdf_of(session, school, student, attempt, lang, request.app.state.res.config.pdf_fonts)
    await events.record(request, school, f'pdf {attempt.level} -> download')
    return attempts.download(content, pdf_name(school.slug, attempt.level))


@router.post('/attempts/{attempt_id}/send')
async def send(
    request: Request, session: Db, school: Annotated[School, Depends(school_of)],
    student: Annotated[Student, Depends(student_of)], attempt: Annotated[Attempt, Depends(attempt_of)],
    lang: Lang = 'en',
) -> dict:
    # into the student's chat with the school's bot; once, so the app can't be used to flood it
    res = request.app.state.res
    if student.tg_id is None:
        raise HTTPException(409, 'not_telegram')
    if attempt.sent_at is not None:
        raise HTTPException(409, 'sent')
    if attempt.finished_at is None:
        raise HTTPException(409, 'unfinished')
    report = await attempts.report_of(session, school, student, attempt)
    content = await run_in_threadpool(render, report, lang, res.config.pdf_fonts)
    try:
        document = BufferedInputFile(content, pdf_name(school.slug, attempt.level))
        await res.bots[school.slug].send_document(student.tg_id, document, caption=caption(report, lang))
    except TelegramAPIError as error:
        # the student has blocked the bot, or Telegram is down: the app offers to try again
        raise HTTPException(502, 'telegram') from error
    attempt.sent_at = datetime.now(UTC)
    await events.record(request, school, f'pdf {attempt.level} -> telegram chat')
    await session.commit()
    return {'sent': True}
