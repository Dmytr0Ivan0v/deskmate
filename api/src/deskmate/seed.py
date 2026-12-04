"""seed: config.yaml -> the permanent schools with the level test and the decks; safe to run again."""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from deskmate import db, schools
from deskmate.config import Config, load_config
from deskmate.decks import give_ready_decks
from deskmate.models import Deck, School


async def seed(sessions: async_sessionmaker, config: Config) -> None:
    start = schools.start_of(config)
    async with sessions() as session, session.begin():
        for s in config.schools:
            school = await session.scalar(select(School).where(School.slug == s.slug))
            # a school keeps the tests and decks it has, the seed only gives the first ones
            if school is None:
                await schools.open_school(session, s.slug, s.name, s.accent, start)
                continue
            school.name, school.accent = s.name, s.accent
            if await session.scalar(select(Deck.id).where(Deck.school_id == school.id).limit(1)) is None:
                await give_ready_decks(session, school.id, start.decks)


async def main() -> None:
    engine = db.connect()
    await seed(db.sessions(engine), load_config())
    await engine.dispose()


if __name__ == '__main__':
    asyncio.run(main())
