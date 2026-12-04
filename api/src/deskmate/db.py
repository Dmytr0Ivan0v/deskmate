"""db: environment -> the PostgreSQL engine and sessions."""

import os

from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker, create_async_engine


def connect(database: str | None = None) -> AsyncEngine:
    # the password comes separately, not inside the URL
    url = make_url(os.environ['DATABASE_URL']).set(
        drivername='postgresql+asyncpg',
        username=os.environ['POSTGRES_USER'],
        password=os.environ['POSTGRES_PASSWORD'],
        database=database or os.environ['POSTGRES_DB'],
    )
    return create_async_engine(url, pool_size=4, max_overflow=0)


def sessions(engine: AsyncEngine) -> async_sessionmaker:
    return async_sessionmaker(engine, expire_on_commit=False)
