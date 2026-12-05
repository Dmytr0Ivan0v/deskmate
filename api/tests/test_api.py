import pytest

from deskmate.config import DEFAULT_PATH, load_config


def test_health(client):
    assert client.get('/api/health').json() == {'status': 'ok'}


def test_schools(client):
    assert [s['slug'] for s in client.get('/api/schools').json()] == ['maple', 'harbor']


def broken_config(tmp_path, old, new):
    path = tmp_path / 'config.yaml'
    text = DEFAULT_PATH.read_text(encoding='utf-8')
    assert old in text
    path.write_text(text.replace(old, new), encoding='utf-8')
    return path


def test_config_loads():
    config = load_config()
    assert config.level_test.is_file()
    assert all(path.is_file() for path in config.pdf_fonts.values())


def test_repeated_slug_fails(tmp_path):
    with pytest.raises(ValueError, match='repeat'):
        load_config(broken_config(tmp_path, 'slug: harbor', 'slug: maple'))


def test_misspelt_key_fails(tmp_path):
    with pytest.raises(TypeError, match='title'):
        load_config(broken_config(tmp_path, 'name: Maple', 'title: Maple'))


def test_bad_accent_fails(tmp_path):
    with pytest.raises(ValueError, match='harbor'):
        load_config(broken_config(tmp_path, "'#0f766e'", 'teal'))


def test_unordered_levels_fail(tmp_path):
    with pytest.raises(ValueError, match='grow'):
        load_config(broken_config(tmp_path, 'B1: 0.45', 'B1: 0.95'))
