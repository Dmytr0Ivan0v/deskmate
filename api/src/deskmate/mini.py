"""mini: HTTP routes of the Mini App under /api/mini/{slug}; every row is looked up within the school.

Inside Telegram the app sends 'Authorization: tma <initData>', signed with the school's bot token;
in a browser a cookie stands for a guest student.
"""

from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Annotated, Literal

from aiogram.exceptions import TelegramAPIError
from aiogram.types import BufferedInputFile
from fastapi import APIRouter, Cookie, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from deskmate import attempts, browser, initdata, students
from deskmate.initdata import TelegramUser
from deskmate.models import Attempt, Question, School, Student, Test
from deskmate.report import Report, caption, render

router = APIRouter(prefix='/api/mini/{slug}')

Lang = Literal['en', 'uk']


async def db(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.res.sessions() as session:
        yield session


Db = Annotated[AsyncSession, Depends(db)]
BrowserCookie = Annotated[str | None, Cookie(alias=browser.COOKIE)]
InitData = Annotated[str | None, Header(alias='Authorization')]


async def school_of(slug: str, session: Db) -> School:
    school = await session.scalar(select(School).where(School.slug == slug))
    if school is None:
        raise HTTPException(404, 'school')
    return school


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


def public(school: School) -> dict:
    return {'slug': school.slug, 'name': school.name, 'accent': school.accent}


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
        return {'school': public(school), 'student': {'name': student.name}, 'telegram': True}

    sid = sid or browser.new_sid()
    student_id = await browser.student_of(res.redis, sid, school.id)
    student = await session.get(Student, student_id) if student_id else None
    if student is None or student.school_id != school.id:
        student = Student(school_id=school.id, name=browser.guest_name())
        session.add(student)
        await session.commit()
    await browser.remember(res.redis, sid, school.id, student.id, res.config.browser_days)
    response.set_cookie(browser.COOKIE, sid, max_age=res.config.browser_days * 86400, httponly=True, secure=True,
                        samesite='strict', path='/api')
    return {'school': public(school), 'student': {'name': student.name}, 'telegram': False}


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


class Start(BaseModel):
    test_id: int


@router.post('/attempts')
async def start(body: Start, session: Db, student: Annotated[Student, Depends(student_of)]) -> dict:
    test = await attempts.current_test(session, student.school_id)
    if test is None or test.id != body.test_id:
        raise HTTPException(404, 'test')
    attempt = Attempt(student_id=student.id, test_id=test.id)
    session.add(attempt)
    await session.commit()
    return {'id': attempt.id}


class Choice(BaseModel):
    choice: str


@router.put('/attempts/{attempt_id}/answers/{question_id}')
async def put_answer(
    question_id: int, body: Choice, session: Db, attempt: Annotated[Attempt, Depends(attempt_of)],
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
    return {'answered': answered}


@router.post('/attempts/{attempt_id}/finish')
async def finish(request: Request, session: Db, attempt: Annotated[Attempt, Depends(attempt_of)]) -> dict:
    questions = await attempts.questions_of(session, attempt.test_id)
    if attempt.finished_at is None:
        choices = await attempts.choices_of(session, attempt.id)
        if len(choices) < len(questions):
            raise HTTPException(409, 'unanswered')
        attempts.finish(attempt, questions, choices, request.app.state.res.config.levels)
        await session.commit()
    return {'right': attempt.right, 'total': len(questions), 'level': attempt.level}


async def report_of(session: AsyncSession, school: School, student: Student, attempt: Attempt) -> Report:
    if attempt.finished_at is None:
        raise HTTPException(409, 'unfinished')
    test = await session.get(Test, attempt.test_id)
    return Report(
        school=school.name, accent=school.accent, student=student.name, test=test.name,
        finished_at=attempt.finished_at, right=attempt.right, level=attempt.level,
        questions=await attempts.questions_of(session, attempt.test_id),
        choices=await attempts.choices_of(session, attempt.id),
    )


def pdf_name(school: School, attempt: Attempt) -> str:
    return f'{school.slug}-level-{attempt.level}.pdf'


@router.get('/attempts/{attempt_id}/pdf')
async def pdf(
    request: Request, session: Db, school: Annotated[School, Depends(school_of)],
    student: Annotated[Student, Depends(student_of)], attempt: Annotated[Attempt, Depends(attempt_of)],
    lang: Lang = 'en',
) -> Response:
    report = await report_of(session, school, student, attempt)
    content = await run_in_threadpool(render, report, lang, request.app.state.res.config.pdf_font)
    return Response(content, media_type='application/pdf',
                    headers={'Content-Disposition': f'attachment; filename="{pdf_name(school, attempt)}"'})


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
    report = await report_of(session, school, student, attempt)
    content = await run_in_threadpool(render, report, lang, res.config.pdf_font)
    try:
        await res.bots[school.slug].send_document(
            student.tg_id, BufferedInputFile(content, pdf_name(school, attempt)), caption=caption(report, lang))
    except TelegramAPIError as error:
        # the student has blocked the bot, or Telegram is down: the app offers to try again
        raise HTTPException(502, 'telegram') from error
    attempt.sent_at = datetime.now(UTC)
    await session.commit()
    return {'sent': True}
