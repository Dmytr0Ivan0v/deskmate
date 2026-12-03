"""attempts: a student's run of a test -> answers -> right answers and level."""

from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from deskmate.levels import level_for
from deskmate.models import Answer, Attempt, Question, Test


async def current_test(session: AsyncSession, school_id: int) -> Test | None:
    return await session.scalar(
        select(Test).where(Test.school_id == school_id).order_by(Test.created_at.desc(), Test.id.desc()).limit(1))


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
