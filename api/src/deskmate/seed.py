"""seed: config.yaml -> the permanent schools with the level test; safe to run again."""

import asyncio

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from deskmate import db
from deskmate.config import Config, load_config
from deskmate.models import School, Test
from deskmate.tests import add_test, parse_test


async def seed(sessions: async_sessionmaker, config: Config) -> None:
    parsed = parse_test(config.level_test.read_text(encoding='utf-8'))
    async with sessions() as session, session.begin():
        for s in config.schools:
            school = await session.scalar(select(School).where(School.slug == s.slug))
            if school is None:
                school = School(slug=s.slug, name=s.name, accent=s.accent)
                session.add(school)
                await session.flush()
            else:
                school.name, school.accent = s.name, s.accent
            # a school keeps the tests it has, the seed only gives the first one
            if await session.scalar(select(Test.id).where(Test.school_id == school.id).limit(1)) is None:
                await add_test(session, school.id, parsed.name or 'Level test', parsed.questions)


async def main() -> None:
    engine = db.connect()
    await seed(db.sessions(engine), load_config())
    await engine.dispose()


if __name__ == '__main__':
    asyncio.run(main())
