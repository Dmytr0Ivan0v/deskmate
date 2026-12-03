"""mini: HTTP routes of the Mini App under /api/mini/{slug}; every row is looked up within the school."""

from collections.abc import AsyncIterator
from typing import Annotated, Literal

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from deskmate import attempts, browser
from deskmate.models import Attempt, Question, School, Student, Test
from deskmate.report import Report, render

router = APIRouter(prefix='/api/mini/{slug}')


async def db(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.res.sessions() as session:
        yield session


Db = Annotated[AsyncSession, Depends(db)]


async def school_of(slug: str, session: Db) -> School:
    school = await session.scalar(select(School).where(School.slug == slug))
    if school is None:
        raise HTTPException(404, 'school')
    return school


async def student_of(
    session: Db, request: Request, school: Annotated[School, Depends(school_of)],
    sid: Annotated[str | None, Cookie(alias=browser.COOKIE)] = None,
) -> Student:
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


@router.post('/browser')
async def open_browser(
    session: Db, request: Request, response: Response, school: Annotated[School, Depends(school_of)],
    sid: Annotated[str | None, Cookie(alias=browser.COOKIE)] = None,
) -> dict:
    res = request.app.state.res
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
    return {'school': public(school), 'student': {'name': student.name}}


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


@router.get('/attempts/{attempt_id}/pdf')
async def pdf(
    request: Request, session: Db, school: Annotated[School, Depends(school_of)],
    student: Annotated[Student, Depends(student_of)], attempt: Annotated[Attempt, Depends(attempt_of)],
    lang: Literal['en', 'uk'] = 'en',
) -> Response:
    if attempt.finished_at is None:
        raise HTTPException(409, 'unfinished')
    test = await session.get(Test, attempt.test_id)
    report = Report(
        school=school.name, accent=school.accent, student=student.name, test=test.name,
        finished_at=attempt.finished_at, right=attempt.right, level=attempt.level,
        questions=await attempts.questions_of(session, attempt.test_id),
        choices=await attempts.choices_of(session, attempt.id),
    )
    content = await run_in_threadpool(render, report, lang, request.app.state.res.config.pdf_font)
    name = f'{school.slug}-level-{attempt.level}.pdf'
    return Response(content, media_type='application/pdf', headers={'Content-Disposition': f'attachment; filename="{name}"'})
