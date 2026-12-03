import asyncio

import fakeredis
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from deskmate import app as app_module
from deskmate import db, models
from deskmate.seed import seed

# a database of its own next to the dev one: make infra has to be up
TEST_DB = 'deskmate_test'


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
        return app_module.Resources(config, engine, sessions, fakeredis.FakeAsyncRedis(decode_responses=True))

    monkeypatch.setattr(app_module, 'open_resources', opened)
    # the cookie is Secure, so the client has to speak https
    with TestClient(app_module.app, base_url='https://testserver') as client:
        yield client
