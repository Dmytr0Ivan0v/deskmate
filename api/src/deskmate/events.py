"""events: what the API does -> a short line in a Redis stream -> the live log on the outer page over SSE.

A line names the school and the step, never a person: no names, no Telegram ids, no sandbox slugs.
"""

import asyncio
import re
from collections.abc import AsyncIterable
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent
from redis.asyncio import Redis
from redis.exceptions import ConnectionError as RedisDown
from redis.exceptions import TimeoutError as RedisSlow

from deskmate.models import School

STREAM = 'events'
KEEP = 200                       # lines Redis holds; older ones go
RECENT = 20                      # lines a new visitor gets at once
LISTENER_QUEUE = 100             # lines a slow visitor may lag behind before missing some
MAX_LISTENERS = 200              # open logs at once; each holds a connection to the API

router = APIRouter(prefix='/api/events')


def label(school: School) -> str:
    # a sandbox slug is random and private to its teacher
    return 'sandbox' if school.expires_at else school.slug


async def emit(redis: Redis, school: str, line: str) -> None:
    await redis.xadd(STREAM, {'school': school, 'line': line}, maxlen=KEEP, approximate=True)


async def record(request: Request, school: School, line: str) -> None:
    await emit(request.app.state.res.redis, label(school), line)


def order(entry_id: str) -> tuple[int, int]:
    ms, seq = entry_id.split('-')
    return int(ms), int(seq)


def event_of(entry_id: str, fields: dict) -> ServerSentEvent:
    # the id goes back as Last-Event-ID when the browser reconnects
    return ServerSentEvent(id=entry_id, data={'at': order(entry_id)[0], **fields})


async def relay(redis: Redis, listeners: set[asyncio.Queue]) -> None:
    # one reader for every open log, so a visitor costs a queue, not a Redis connection
    last = '$'
    while True:
        try:
            # redis-py gives up on a read after 5 s, so the wait for new lines stays shorter
            batches = await redis.xread({STREAM: last}, block=3_000, count=50)
        except (RedisDown, RedisSlow):
            # Redis restarts with the stack and keeps nothing: wait for it and go on, the open logs stay
            await asyncio.sleep(2)
            continue
        for _, entries in batches:
            for entry_id, fields in entries:
                last = entry_id
                for queue in listeners:
                    if queue.full():
                        continue
                    queue.put_nowait((entry_id, fields))


async def missed(redis: Redis, last_seen: str | None) -> list[tuple[str, dict]]:
    # the header comes from the browser: anything but a stream id counts as a first visit
    if last_seen and re.fullmatch(r'\d+-\d+', last_seen):
        return await redis.xrange(STREAM, min=f'({last_seen}', count=KEEP)
    return list(reversed(await redis.xrevrange(STREAM, count=RECENT)))


def room(request: Request) -> None:
    # checked before the stream starts: an error inside it would come after the 200
    if len(request.app.state.res.listeners) >= MAX_LISTENERS:
        raise HTTPException(503, 'busy')


@router.get('', response_class=EventSourceResponse, dependencies=[Depends(room)])
async def stream(
    request: Request, last_event_id: Annotated[str | None, Header(alias='Last-Event-ID')] = None,
) -> AsyncIterable[ServerSentEvent]:
    res = request.app.state.res
    queue: asyncio.Queue = asyncio.Queue(LISTENER_QUEUE)
    # listen first, then read the past: a line that comes in between arrives twice and is dropped below
    res.listeners.add(queue)
    try:
        # a first byte at once: a proxy that holds the headers until the body starts lets them through
        yield ServerSentEvent(comment='deskmate events')
        sent = (0, 0)
        for entry_id, fields in await missed(res.redis, last_event_id):
            sent = order(entry_id)
            yield event_of(entry_id, fields)
        while True:
            entry_id, fields = await queue.get()
            if order(entry_id) > sent:
                yield event_of(entry_id, fields)
    finally:
        res.listeners.discard(queue)
