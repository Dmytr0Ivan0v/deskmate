"""app: HTTP routes of the Deskmate API under /api."""

import asyncio
import os
from contextlib import asynccontextmanager
from dataclasses import dataclass, field

from aiogram import Bot
from fastapi import FastAPI, Request
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncEngine, async_sessionmaker

from deskmate import bots, dashboard, db, events, mini, sandbox, webhooks
from deskmate.config import Config, School, load_config


@dataclass(frozen=True)
class Resources:
    config: Config
    engine: AsyncEngine
    sessions: async_sessionmaker
    redis: Redis
    bots: dict[str, Bot]         # school slug -> its bot
    webhook_secret: str          # Telegram sends it with every update
    public_url: str              # https://deskmate.devspace.pp.ua, the Mini App button opens it
    listeners: set = field(default_factory=set)  # a queue for every open event log


async def open_resources(config: Config) -> Resources:
    # a missing variable fails here, at start
    engine = db.connect()
    return Resources(
        config=config,
        engine=engine,
        sessions=db.sessions(engine),
        # the password comes separately, not inside the URL
        redis=Redis.from_url(os.environ['REDIS_URL'], password=os.environ['REDIS_PASSWORD'], decode_responses=True),
        bots=bots.open_bots(config),
        webhook_secret=os.environ['TELEGRAM_WEBHOOK_SECRET'],
        public_url=os.environ['PUBLIC_URL'],
    )


async def close_resources(res: Resources) -> None:
    for bot in res.bots.values():
        await bot.session.close()
    await res.redis.aclose()
    await res.engine.dispose()


@asynccontextmanager
async def lifespan(app: FastAPI):
    res = await open_resources(load_config())
    app.state.res = res
    # one API process, so one cleaner
    sweeper = asyncio.create_task(sandbox.sweeper(res.sessions, res.redis, res.config))
    relay = asyncio.create_task(events.relay(res.redis, res.listeners))
    yield
    sweeper.cancel()
    relay.cancel()
    await close_resources(res)


# no /docs: the API serves the apps of this project only
app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(mini.router)
app.include_router(dashboard.router)
app.include_router(webhooks.router)
app.include_router(events.router)


@app.get('/api/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


@app.get('/api/schools')
def schools(request: Request) -> tuple[School, ...]:
    return request.app.state.res.config.schools
