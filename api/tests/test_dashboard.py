from dataclasses import replace
from datetime import UTC, datetime, timedelta

from conftest import init_data
from sqlalchemy import func, select, update
from test_mini import run_test

from deskmate import sandbox
from deskmate.models import School, Student


def open_sandbox(client):
    response = client.post('/api/dashboard/sandbox')
    assert response.status_code == 200
    return response.json()


def finished(client, slug, right):
    attempt = run_test(client, slug, right)
    client.post(f'/api/mini/{slug}/attempts/{attempt}/finish')
    return attempt


def test_sandbox_comes_ready(client):
    assert client.get('/api/dashboard').json() == {'start': {'accent': '#c2410c'}}
    assert client.put('/api/dashboard/students/1', json={'group_id': None}).status_code == 401
    board = open_sandbox(client)
    slug = board['school']['slug']
    assert slug.startswith('demo-')
    assert board['school']['accent'] == '#c2410c'
    expires_at = datetime.fromisoformat(board['school']['expires_at'])
    assert timedelta(minutes=59) < expires_at - datetime.now(UTC) <= timedelta(minutes=60)

    # content/sandbox.yaml: 13 students, 12 of them took the test; 94 right of 180 is B1
    assert board['stats'] == {'students': 13, 'groups': 3, 'taken': 12, 'level': 'B1'}
    assert [(g['name'], g['students'], g['level']) for g in board['groups']] == [
        ('Morning A2', 4, 'A2'), ('Evening B1', 4, 'B1'), ('Business B2', 3, 'B2')]
    assert not any(s['you'] for s in board['students'])

    # the button again opens the same sandbox, and its students have the app too
    assert open_sandbox(client)['school']['slug'] == slug
    assert client.get('/api/dashboard').json()['school']['slug'] == slug
    assert client.post(f'/api/mini/{slug}/open').status_code == 200


def test_the_visitor_sees_their_own_result(client):
    client.post('/api/mini/harbor/open')
    finished(client, 'harbor', right=8)
    # the start screen and the sandbox take the colours of the school the visitor tried
    assert client.get('/api/dashboard').json() == {'start': {'accent': '#0f766e'}}
    board = open_sandbox(client)
    assert board['school']['accent'] == '#0f766e'
    [you] = [s for s in board['students'] if s['you']]
    [result] = [r for r in board['results'] if r['student_id'] == you['id']]
    assert (result['right'], result['total'], result['level']) == (8, 15, 'B1')

    # the student link of the sandbox opens as the same student
    slug = board['school']['slug']
    assert client.post(f'/api/mini/{slug}/open').json()['student']['name'] == you['name']
    finished(client, slug, right=15)
    board = client.get('/api/dashboard').json()
    assert [r['level'] for r in board['results'] if r['student_id'] == you['id']] == ['C1', 'B1']
    pdf = client.get(f'/api/dashboard/attempts/{result["id"]}/pdf')
    assert pdf.content.startswith(b'%PDF')


def test_teachers_are_isolated(client):
    client.post('/api/mini/maple/open')
    finished(client, 'maple', right=8)
    first = open_sandbox(client)

    client.cookies.clear()
    second = open_sandbox(client)
    assert second['school']['slug'] != first['school']['slug']
    # the other visitor's result stays with them
    assert second['stats']['students'] == 13
    assert not any(s['you'] for s in second['students'])

    their_attempt = first['results'][0]['id']
    their_student = first['students'][0]['id']
    their_group = first['groups'][0]['id']
    own_student = second['students'][-1]['id']
    assert client.get(f'/api/dashboard/attempts/{their_attempt}/pdf').status_code == 404
    assert client.put(f'/api/dashboard/students/{their_student}', json={'group_id': None}).status_code == 404
    assert client.put(f'/api/dashboard/students/{own_student}', json={'group_id': their_group}).status_code == 404

    own_group = second['groups'][0]
    board = client.put(f'/api/dashboard/students/{own_student}', json={'group_id': own_group['id']}).json()
    assert board['groups'][0]['students'] == own_group['students'] + 1


def test_a_full_server_refuses_a_new_sandbox_but_keeps_the_open_ones(client, monkeypatch):
    first = open_sandbox(client)
    res = client.app.state.res
    config = replace(res.config, sandbox=replace(res.config.sandbox, max_live=1))
    monkeypatch.setattr(client.app.state, 'res', replace(res, config=config))
    assert client.post('/api/dashboard/sandbox').json()['school']['slug'] == first['school']['slug']

    client.cookies.clear()
    response = client.post('/api/dashboard/sandbox')
    assert response.status_code == 503
    assert response.json()['detail'] == {'code': 'busy'}


def upload(client, text, name='quiz.txt'):
    return client.post('/api/dashboard/tests', params={'name': name}, content=text.encode(),
                       headers={'Content-Type': 'text/plain'})


def test_upload_a_test(client):
    slug = open_sandbox(client)['school']['slug']
    quiz = 'Question: 2 + 2 = ?\nAnswer: A. 3\nAnswer: B. 4\nCorrect: B\n'
    tests = upload(client, quiz).json()['tests']
    assert [(t['name'], t['questions'], t['current']) for t in tests] == [('quiz', 1, True), ('Level test', 15, False)]
    # the sandbox's students now take it; the permanent schools keep theirs
    assert client.get(f'/api/mini/{slug}/test').json()['name'] == 'quiz'
    assert client.post(f'/api/mini/{slug}/open').json()['questions'] == 1
    assert client.get('/api/mini/maple/test').json()['name'] == 'Level test'

    assert upload(client, quiz).json()['detail'] == {'code': 'name_taken', 'name': 'quiz'}
    broken = upload(client, 'Question: 2 + 2 = ?\nAnswer: A. 4\nCorrect: A\n', 'broken.txt')
    assert broken.status_code == 422
    assert broken.json()['detail'] == {'code': 'format', 'line': 1, 'reason': 'a question needs at least two answers'}


def test_a_sandbox_takes_five_tests_of_the_teacher(client):
    open_sandbox(client)
    quiz = 'Question: 2 + 2 = ?\nAnswer: A. 3\nAnswer: B. 4\nCorrect: B\n'
    for i in range(5):
        board = upload(client, quiz, f'quiz {i}.txt').json()
    assert board['limits']['tests'] == 5
    assert [t['own'] for t in board['tests']] == [True] * 5 + [False]
    response = upload(client, quiz, 'one more.txt')
    assert response.status_code == 409
    assert response.json()['detail'] == {'code': 'too_many_tests', 'max': 5}


def test_sweep_deletes_expired_sandboxes_and_idle_guests(client):
    slug = open_sandbox(client)['school']['slug']
    client.post('/api/mini/maple/open', headers={'Authorization': f'tma {init_data("maple")}'})
    client.cookies.clear()
    client.post('/api/mini/maple/open')                     # an idle guest
    client.cookies.clear()
    client.post('/api/mini/maple/open')
    run_test(client, 'maple', right=3)                      # a guest taking the test

    async def age_and_sweep():
        now = datetime.now(UTC)
        async with client.app.state.res.sessions() as session:
            await session.execute(update(School).where(School.slug == slug).values(expires_at=now))
            await session.execute(update(Student).values(created_at=now - timedelta(days=8)))
            await session.commit()
            await sandbox.sweep(session, 7, now)
            schools = list(await session.scalars(select(School.slug).order_by(School.id)))
            students = await session.scalar(select(func.count()).select_from(Student))
            return schools, students

    # the Telegram student and the guest with a fresh attempt stay
    assert client.portal.call(age_and_sweep) == (['maple', 'harbor'], 2)
    assert client.post(f'/api/mini/{slug}/open').status_code == 404
