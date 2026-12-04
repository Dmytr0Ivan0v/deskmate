"""access: a request -> the database session and the school it may touch."""

from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Annotated

from fastapi import Cookie, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from deskmate import browser
from deskmate.models import School


async def db(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.res.sessions() as session:
        yield session


Db = Annotated[AsyncSession, Depends(db)]
BrowserCookie = Annotated[str | None, Cookie(alias=browser.COOKIE)]


def live(school: School | None) -> bool:
    # an expired sandbox is gone at once, before the cleaner deletes its rows
    return school is not None and (school.expires_at is None or school.expires_at > datetime.now(UTC))


async def school_of(slug: str, session: Db) -> School:
    school = await session.scalar(select(School).where(School.slug == slug))
    if not live(school):
        raise HTTPException(404, 'school')
    return school


async def own_sandbox(request: Request, session: Db, sid: BrowserCookie = None) -> School | None:
    # the teacher of a sandbox is the browser that made it
    school_id = await browser.sandbox_of(request.app.state.res.redis, sid) if sid else None
    school = await session.get(School, school_id) if school_id else None
    return school if live(school) else None


async def sandbox_of(school: Annotated[School | None, Depends(own_sandbox)]) -> School:
    if school is None:
        raise HTTPException(401, 'no_sandbox')
    return school
