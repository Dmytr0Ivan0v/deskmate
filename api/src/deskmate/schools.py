"""schools: a new school -> its row with the level test and the decks every school starts with."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from deskmate.config import Config
from deskmate.decks import ReadyDeck, give_ready_decks, ready_decks
from deskmate.models import School
from deskmate.tests import ParsedTest, add_test, parse_test


@dataclass(frozen=True)
class Start:
    # what every new school gets
    test: ParsedTest
    decks: tuple[ReadyDeck, ...]


def start_of(config: Config) -> Start:
    return Start(parse_test(config.level_test.read_text(encoding='utf-8')), ready_decks(config.decks))


async def open_school(
    session: AsyncSession, slug: str, name: str, accent: str, start: Start, expires_at: datetime | None = None,
) -> School:
    school = School(slug=slug, name=name, accent=accent, expires_at=expires_at)
    session.add(school)
    await session.flush()
    await add_test(session, school.id, start.test.name or 'Level test', start.test.questions)
    await give_ready_decks(session, school.id, start.decks)
    return school
