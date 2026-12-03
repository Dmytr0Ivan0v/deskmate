"""app: HTTP routes of the Deskmate API under /api."""

import os
from contextlib import asynccontextmanager
from dataclasses import dataclass

from fastapi import FastAPI, Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from deskmate import db, mini
from deskmate.config import Config, School, load_config


@dataclass(frozen=True)
class Resources:
    config: Config
    engine: AsyncEngine
    sessions: async_sessionmaker
    redis: Redis


async def open_resources(config: Config) -> Resources:
    # a missing variable fails here, at start
    engine = db.connect()
    return Resources(
        config=config,
        engine=engine,
        sessions=db.sessions(engine),
        # the password comes separately, not inside the URL
        redis=Redis.from_url(os.environ['REDIS_URL'], password=os.environ['REDIS_PASSWORD'], decode_responses=True),
    )


async def close_resources(res: Resources) -> None:
    await res.redis.aclose()
    await res.engine.dispose()


@asynccontextmanager
async def lifespan(app: FastAPI):
    res = await open_resources(load_config())
    app.state.res = res
    yield
    await close_resources(res)


# no /docs: the API serves the apps of this project only
app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(mini.router)


@app.get('/api/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


@app.get('/api/schools')
def schools(request: Request) -> tuple[School, ...]:
    return request.app.state.res.config.schools
