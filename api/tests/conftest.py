import asyncio
import json
import time
from datetime import UTC, datetime
from urllib.parse import urlencode

import fakeredis
import pytest
from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.methods import SendDocument, SendMessage
from aiogram.types import Chat, Message
from fastapi.testclient import TestClient
from sqlalchemy import text

from deskmate import app as app_module
from deskmate import db, initdata, models
from deskmate.seed import seed

# a database of its own next to the dev one: make infra has to be up
TEST_DB = 'deskmate_test'
TOKENS = {'maple': '1001:maple-token', 'harbor': '1002:harbor-token'}
SECRET = 'webhook-secret'


class FakeTelegram(BaseSession):
    # the Bot API as far as the bots use it: every call is kept, messages come back as sent
    def __init__(self):
        super().__init__()
        self.calls = []

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        if isinstance(method, SendMessage | SendDocument):
            return Message(message_id=len(self.calls), date=datetime.now(UTC),
                           chat=Chat(id=method.chat_id, type='private'))
        return True

    async def stream_content(self, *args, **kwargs):
        yield b''

    async def close(self):
        pass


def init_data(slug, user_id=42, first_name='Olena', age=0, token=None):
    # what Telegram gives the Mini App, signed with the school's bot token
    fields = {
        'auth_date': str(int(time.time()) - age),
        'query_id': 'AAH',
        'user': json.dumps({'id': user_id, 'first_name': first_name, 'language_code': 'uk'}),
    }
    fields['hash'] = initdata.sign(fields, token or TOKENS[slug])
    return urlencode(fields)


@pytest.fixture(scope='session')
def database():
    async def create():
        server = db.connect('postgres')
        async with server.connect() as connection:
            connection = await connection.execution_options(isolation_level='AUTOCOMMIT')
            found = await connection.scalar(text('select 1 from pg_database where datname = :name'), {'name': TEST_DB})
            if not found:
                await connection.execute(text(f'create database {TEST_DB}'))
        await server.dispose()
        engine = db.connect(TEST_DB)
        async with engine.begin() as connection:
            await connection.run_sync(models.Base.metadata.drop_all)
            await connection.run_sync(models.Base.metadata.create_all)
        await engine.dispose()

    asyncio.run(create())


@pytest.fixture
def client(database, monkeypatch):
    # the engine has to live in the event loop of the app, so it opens here and not in the fixture above
    async def opened(config):
        engine = db.connect(TEST_DB)
        async with engine.begin() as connection:
            await connection.execute(text('truncate schools restart identity cascade'))
        sessions = db.sessions(engine)
        await seed(sessions, config)
        bots = {slug: Bot(token, session=FakeTelegram()) for slug, token in TOKENS.items()}
        return app_module.Resources(config, engine, sessions, fakeredis.FakeAsyncRedis(decode_responses=True),
                                    bots, SECRET, 'https://deskmate.test')

    monkeypatch.setattr(app_module, 'open_resources', opened)
    # the cookie is Secure, so the client has to speak https
    with TestClient(app_module.app, base_url='https://testserver') as client:
        yield client
