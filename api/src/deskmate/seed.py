"""seed: config.yaml -> the permanent schools with the level test; safe to run again."""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from deskmate import db, schools
from deskmate.config import Config, load_config
from deskmate.models import School


async def seed(sessions: async_sessionmaker, config: Config) -> None:
    test = schools.level_test(config)
    async with sessions() as session, session.begin():
        for s in config.schools:
            school = await session.scalar(select(School).where(School.slug == s.slug))
            # a school keeps the tests it has, the seed only gives the first one
            if school is None:
                await schools.open_school(session, s.slug, s.name, s.accent, test)
            else:
                school.name, school.accent = s.name, s.accent


async def main() -> None:
    engine = db.connect()
    await seed(db.sessions(engine), load_config())
    await engine.dispose()


if __name__ == '__main__':
    asyncio.run(main())
