import json

from conftest import SECRET
from test_dashboard import open_sandbox
from test_mini import run_test
from test_telegram import MAPLE_BOT, start_update, tma

from deskmate import events


def lines(client):
    entries = client.portal.call(client.app.state.res.redis.xrange, events.STREAM)
    return [(fields['school'], fields['line']) for _, fields in entries]


def received(response, count):
    data = []
    for line in response.iter_lines():
        if line.startswith('data: '):
            data.append(json.loads(line.removeprefix('data: ')))
        if len(data) == count:
            return data
    return data


def test_a_test_in_the_log_without_people(client):
    headers = {'X-Telegram-Bot-Api-Secret-Token': SECRET}
    client.post(f'/api/telegram/{MAPLE_BOT}', json=start_update(user_id=777001), headers=headers)
    client.post(f'/api/telegram/{MAPLE_BOT}', json=start_update(user_id=777001, text='my name is Olena'), headers=headers)
    client.post('/api/mini/maple/open', headers=tma('maple', user_id=777001))
    client.post('/api/mini/maple/open')
    attempt = run_test(client, 'maple', right=8)
    client.post(f'/api/mini/maple/attempts/{attempt}/finish')
    slug = open_sandbox(client)['school']['slug']

    log = lines(client)
    assert log[:5] == [
        ('maple', 'telegram update -> /start'),
        ('maple', 'telegram update -> message'),
        ('maple', 'mini app open -> telegram'),
        ('maple', 'mini app open -> browser'),
        ('maple', 'test start -> 15 questions'),
    ]
    assert ('maple', 'answer 15/15 -> postgres') in log
    assert ('maple', 'result B1 (8/15) -> postgres') in log
    assert log[-1] == ('sandbox', 'sandbox open -> 60 min, demo data')
    text = ' '.join(line for _, line in log)
    for private in ('777001', 'Olena', slug):
        assert private not in text


def test_the_log_streams_the_recent_lines_then_the_missed_ones(client):
    for i in range(events.RECENT + 5):
        client.portal.call(events.emit, client.app.state.res.redis, 'maple', f'line {i}')

    with client.stream('GET', '/api/events') as response:
        assert response.headers['content-type'].startswith('text/event-stream')
        recent = received(response, events.RECENT)
    assert [e['line'] for e in recent] == [f'line {i}' for i in range(5, events.RECENT + 5)]

    # a browser that reconnects names the last line it has and gets only the newer ones
    last = client.portal.call(client.app.state.res.redis.xrange, events.STREAM)[-3][0]
    with client.stream('GET', '/api/events', headers={'Last-Event-ID': last}) as response:
        assert [e['line'] for e in received(response, 2)] == [f'line {events.RECENT + 3}', f'line {events.RECENT + 4}']


def test_a_new_line_reaches_an_open_log(client):
    with client.stream('GET', '/api/events') as response:
        client.portal.call(events.emit, client.app.state.res.redis, 'harbor', 'answer 3/15 -> postgres')
        assert [e['line'] for e in received(response, 1)] == ['answer 3/15 -> postgres']
