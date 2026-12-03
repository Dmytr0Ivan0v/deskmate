"""students: a Telegram user -> the student row of the school, made on first contact."""

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from deskmate.models import Student


async def from_telegram(session: AsyncSession, school_id: int, tg_id: int, name: str) -> Student:
    # the name follows the Telegram profile
    stmt = (
        insert(Student).values(school_id=school_id, tg_id=tg_id, name=name)
        .on_conflict_do_update(index_elements=['school_id', 'tg_id'], set_={'name': name})
        .returning(Student)
    )
    return await session.scalar(stmt, execution_options={'populate_existing': True})
