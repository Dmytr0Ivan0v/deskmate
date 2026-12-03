"""browser: a visitor outside Telegram -> a guest student of each school they open, kept by a cookie."""

import secrets

from redis.asyncio import Redis

COOKIE = 'browser'


def new_sid() -> str:
    return secrets.token_urlsafe(24)


def guest_name() -> str:
    # tells two guests apart in the dashboard; nothing about the visitor
    return f'Guest {secrets.randbelow(9000) + 1000}'


async def student_of(redis: Redis, sid: str, school_id: int) -> int | None:
    student_id = await redis.hget(f'browser:{sid}', str(school_id))
    return int(student_id) if student_id else None


async def remember(redis: Redis, sid: str, school_id: int, student_id: int, days: int) -> None:
    key = f'browser:{sid}'
    await redis.hset(key, str(school_id), student_id)
    await redis.expire(key, days * 86400)
