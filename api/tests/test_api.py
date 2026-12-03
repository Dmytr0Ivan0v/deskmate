import pytest
from fastapi.testclient import TestClient

from deskmate.app import app
from deskmate.config import DEFAULT_PATH, load_config


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


def test_health(client):
    assert client.get('/api/health').json() == {'status': 'ok'}


def test_schools(client):
    assert [s['slug'] for s in client.get('/api/schools').json()] == ['maple', 'harbor']


def test_repeated_slug_fails(tmp_path):
    path = tmp_path / 'config.yaml'
    text = DEFAULT_PATH.read_text(encoding='utf-8')
    path.write_text(text.replace('slug: harbor', 'slug: maple'), encoding='utf-8')
    with pytest.raises(ValueError, match='repeat'):
        load_config(path)


def test_misspelt_key_fails(tmp_path):
    path = tmp_path / 'config.yaml'
    text = DEFAULT_PATH.read_text(encoding='utf-8')
    path.write_text(text.replace('name: Maple', 'title: Maple'), encoding='utf-8')
    with pytest.raises(TypeError, match='title'):
        load_config(path)


def test_bad_accent_fails(tmp_path):
    path = tmp_path / 'config.yaml'
    text = DEFAULT_PATH.read_text(encoding='utf-8')
    path.write_text(text.replace("'#0f766e'", 'teal'), encoding='utf-8')
    with pytest.raises(ValueError, match='harbor'):
        load_config(path)
