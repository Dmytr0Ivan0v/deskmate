import pytest
from test_dashboard import open_sandbox

from deskmate.decks import NewCard, parse_cards, ready_decks
from deskmate.tests import FormatError


def test_parse_cards():
    text = 'apple - яблуко\n\nwell-known – відомий\nrely on — покладатися на\n'
    assert parse_cards(text) == [
        NewCard('apple', 'яблуко'), NewCard('well-known', 'відомий'), NewCard('rely on', 'покладатися на')]


@pytest.mark.parametrize(('text', 'line', 'reason'), [
    ('apple - яблуко\nborrow', 2, "expected 'word - meaning'"),
    ('apple -', 1, "expected 'word - meaning'"),
    ('\n\n', 1, 'no cards'),
])
def test_parse_cards_fails_by_line(text, line, reason):
    with pytest.raises(FormatError) as error:
        parse_cards(text)
    assert (error.value.line, error.value.reason) == (line, reason)


def test_ready_decks_need_make_decks(tmp_path):
    path = tmp_path / 'decks.yaml'
    path.write_text('decks:\n- level: A1\n  name: First words\n  cards:\n  - term: apple\n', encoding='utf-8')
    with pytest.raises(ValueError, match='apple.*make decks'):
        ready_decks(path)


def test_every_school_starts_with_the_ready_decks(client):
    maple = client.get('/api/mini/maple/decks').json()
    assert [(d['level'], d['cards']) for d in maple] == [(level, 12) for level in ('A1', 'A2', 'B1', 'B2', 'C1')]
    card = client.get(f'/api/mini/maple/decks/{maple[0]["id"]}').json()['cards'][0]
    assert card['term'] == 'apple'
    assert card['meaning'] and card['translation'] and card['audio'] == 'apple.mp3'
    # a deck of another school looks the same as a missing one
    assert client.get(f'/api/mini/harbor/decks/{maple[0]["id"]}').status_code == 404


def add_deck(client, name, text):
    return client.post('/api/dashboard/decks', json={'name': name, 'text': text})


def test_the_teacher_adds_a_deck(client):
    slug = open_sandbox(client)['school']['slug']
    board = add_deck(client, 'Food', 'bread - хліб\ncheese - сир').json()
    assert [(d['name'], d['level'], d['cards']) for d in board['decks']][-1] == ('Food', None, 2)

    # the sandbox's students get it after the ready ones, read by the browser's voice
    decks = client.get(f'/api/mini/{slug}/decks').json()
    assert decks[-1]['name'] == 'Food'
    cards = client.get(f'/api/mini/{slug}/decks/{decks[-1]["id"]}').json()['cards']
    assert [(c['term'], c['meaning'], c['audio']) for c in cards] == [('bread', 'хліб', None), ('cheese', 'сир', None)]
    assert 'Food' not in [d['name'] for d in client.get('/api/mini/maple/decks').json()]

    assert add_deck(client, 'Food', 'tea - чай').json()['detail'] == {'code': 'name_taken', 'name': 'Food'}

    broken = add_deck(client, 'Drinks', 'tea - чай\ncoffee')
    assert broken.status_code == 422
    assert broken.json()['detail'] == {'code': 'format', 'line': 2, 'reason': "expected 'word - meaning'"}

    # another teacher's deck stays theirs
    client.cookies.clear()
    other = open_sandbox(client)['school']['slug']
    assert client.get(f'/api/mini/{other}/decks/{decks[-1]["id"]}').status_code == 404


def test_a_sandbox_takes_five_decks_of_the_teacher(client):
    open_sandbox(client)
    for i in range(5):
        board = add_deck(client, f'Deck {i}', 'tea - чай').json()
    assert sum(d['level'] is None for d in board['decks']) == 5
    response = add_deck(client, 'One more', 'tea - чай')
    assert response.status_code == 409
    assert response.json()['detail'] == {'code': 'too_many_decks', 'max': 5}
