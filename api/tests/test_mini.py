from deskmate.config import load_config
from deskmate.tests import parse_test

# the test file is the answer key, so the API never has to send it
KEY = [q.correct for q in parse_test(load_config().level_test.read_text(encoding='utf-8')).questions]


def run_test(client, slug, right):
    # answers the first `right` questions correctly and the rest wrongly; returns the attempt id
    test = client.get(f'/api/mini/{slug}/test').json()
    attempt = client.post(f'/api/mini/{slug}/attempts', json={'test_id': test['id']}).json()['id']
    for i, q in enumerate(test['questions']):
        correct = KEY[q['number'] - 1]
        choice = correct if i < right else next(key for key in q['options'] if key != correct)
        response = client.put(f'/api/mini/{slug}/attempts/{attempt}/answers/{q["id"]}', json={'choice': choice})
        assert response.json() == {'answered': i + 1}
    return attempt


def test_test_to_pdf(client):
    opened = client.post('/api/mini/maple/open').json()
    assert opened['telegram'] is False
    assert opened['school']['name'] == 'Maple English School'
    assert opened['student']['name'].startswith('Guest ')
    assert 'correct' not in client.get('/api/mini/maple/test').json()['questions'][0]

    attempt = run_test(client, 'maple', right=8)
    assert client.post(f'/api/mini/maple/attempts/{attempt}/finish').json() == {'right': 8, 'total': 15, 'level': 'B1'}
    pdf = client.get(f'/api/mini/maple/attempts/{attempt}/pdf', params={'lang': 'uk'})
    assert pdf.headers['content-type'] == 'application/pdf'
    assert pdf.content.startswith(b'%PDF')


def test_same_visitor_same_student(client):
    first = client.post('/api/mini/maple/open').json()['student']
    assert client.post('/api/mini/maple/open').json()['student'] == first


def test_finish_needs_every_answer(client):
    client.post('/api/mini/maple/open')
    test = client.get('/api/mini/maple/test').json()
    attempt = client.post('/api/mini/maple/attempts', json={'test_id': test['id']}).json()['id']
    assert client.post(f'/api/mini/maple/attempts/{attempt}/finish').status_code == 409


def test_schools_are_isolated(client):
    client.post('/api/mini/maple/open')
    attempt = run_test(client, 'maple', right=15)
    maple_question = client.get('/api/mini/maple/test').json()['questions'][0]['id']

    # the same browser in the other school is another student there
    client.post('/api/mini/harbor/open')
    assert client.post(f'/api/mini/harbor/attempts/{attempt}/finish').status_code == 404
    harbor_test = client.get('/api/mini/harbor/test').json()
    # the seed gives maple its test first, so this id is maple's
    assert client.post('/api/mini/harbor/attempts', json={'test_id': harbor_test['id'] - 1}).status_code == 404
    harbor_attempt = client.post('/api/mini/harbor/attempts', json={'test_id': harbor_test['id']}).json()['id']
    put = client.put(f'/api/mini/harbor/attempts/{harbor_attempt}/answers/{maple_question}', json={'choice': 'A'})
    assert put.status_code == 404

    # another visitor of the same school
    client.cookies.clear()
    assert client.post(f'/api/mini/maple/attempts/{attempt}/finish').status_code == 401
    client.post('/api/mini/maple/open')
    assert client.post(f'/api/mini/maple/attempts/{attempt}/finish').status_code == 404
    assert client.get(f'/api/mini/maple/attempts/{attempt}/pdf').status_code == 404
