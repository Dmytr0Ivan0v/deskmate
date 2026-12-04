"""browser: a visitor outside Telegram -> a guest student of each school they open and their sandbox, kept by a cookie.

Redis keeps one hash per visitor, browser:{sid}: school id -> student id, and 'sandbox' -> the school they teach.
"""

import secrets

from fastapi import Response
from redis.asyncio import Redis

COOKIE = 'browser'
SANDBOX = 'sandbox'


def new_sid() -> str:
    return secrets.token_urlsafe(24)


def guest_name() -> str:
    # tells two guests apart in the dashboard; nothing about the visitor
    return f'Guest {secrets.randbelow(9000) + 1000}'


def give_cookie(response: Response, sid: str, days: int) -> None:
    response.set_cookie(COOKIE, sid, max_age=days * 86400, httponly=True, secure=True, samesite='strict', path='/api')


async def student_of(redis: Redis, sid: str, school_id: int) -> int | None:
    student_id = await redis.hget(f'browser:{sid}', str(school_id))
    return int(student_id) if student_id else None


async def students_of(redis: Redis, sid: str) -> list[int]:
    fields = await redis.hgetall(f'browser:{sid}')
    return [int(student_id) for key, student_id in fields.items() if key != SANDBOX]


async def sandbox_of(redis: Redis, sid: str) -> int | None:
    school_id = await redis.hget(f'browser:{sid}', SANDBOX)
    return int(school_id) if school_id else None


async def remember(redis: Redis, sid: str, key: int | str, value: int, days: int) -> None:
    # key: a school id with its student, or SANDBOX with the school
    name = f'browser:{sid}'
    await redis.hset(name, str(key), value)
    await redis.expire(name, days * 86400)
