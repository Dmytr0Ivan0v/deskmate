"""schools: a new school -> its row with the level test every school starts with."""

from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from deskmate.config import Config
from deskmate.models import School
from deskmate.tests import ParsedTest, add_test, parse_test


def level_test(config: Config) -> ParsedTest:
    return parse_test(config.level_test.read_text(encoding='utf-8'))


async def open_school(
    session: AsyncSession, slug: str, name: str, accent: str, test: ParsedTest, expires_at: datetime | None = None,
) -> School:
    school = School(slug=slug, name=name, accent=accent, expires_at=expires_at)
    session.add(school)
    await session.flush()
    await add_test(session, school.id, test.name or 'Level test', test.questions)
    return school
