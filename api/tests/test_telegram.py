from aiogram.methods import SendDocument, SendMessage
from conftest import SECRET, init_data
from sqlalchemy import func, select
from test_mini import run_test

from deskmate.models import Student

MAPLE_BOT, HARBOR_BOT = 1001, 1002


def start_update(user_id=42, text='/start'):
    user = {'id': user_id, 'is_bot': False, 'first_name': 'Olena', 'last_name': 'K', 'language_code': 'uk'}
    return {
        'update_id': 1,
        'message': {'message_id': 1, 'date': 1, 'chat': {'id': user_id, 'type': 'private'}, 'from': user, 'text': text},
    }


def calls(client, slug):
    return client.app.state.res.bots[slug].session.calls


def tma(slug, **kwargs):
    return {'Authorization': f'tma {init_data(slug, **kwargs)}'}


def test_webhook_needs_the_secret(client):
    assert client.post(f'/api/telegram/{MAPLE_BOT}', json=start_update()).status_code == 403
    headers = {'X-Telegram-Bot-Api-Secret-Token': 'guess'}
    assert client.post(f'/api/telegram/{MAPLE_BOT}', json=start_update(), headers=headers).status_code == 403
    headers = {'X-Telegram-Bot-Api-Secret-Token': SECRET}
    assert client.post('/api/telegram/999', json=start_update(), headers=headers).status_code == 404


def test_start_makes_a_student_and_offers_the_app(client):
    headers = {'X-Telegram-Bot-Api-Secret-Token': SECRET}
    assert client.post(f'/api/telegram/{HARBOR_BOT}', json=start_update(), headers=headers).status_code == 200

    sent = calls(client, 'harbor')[-1]
    assert isinstance(sent, SendMessage)
    assert 'Harbor Language Studio' in sent.text
    assert sent.reply_markup.inline_keyboard[0][0].web_app.url == 'https://deskmate.test/mini/?school=harbor'
    assert calls(client, 'maple') == []

    # the Mini App finds the same student, by the Telegram id within the school
    opened = client.post('/api/mini/harbor/open', headers=tma('harbor')).json()
    assert opened == {'school': opened['school'], 'student': {'name': 'Olena'}, 'telegram': True, 'questions': 15}


def test_pdf_goes_to_the_chat_once(client):
    client.headers.update(tma('maple'))
    client.post('/api/mini/maple/open')
    attempt = run_test(client, 'maple', right=15)
    client.post(f'/api/mini/maple/attempts/{attempt}/finish')

    assert client.post(f'/api/mini/maple/attempts/{attempt}/send', params={'lang': 'uk'}).json() == {'sent': True}
    document = calls(client, 'maple')[-1]
    assert isinstance(document, SendDocument)
    assert document.chat_id == 42
    assert 'C1' in document.caption
    assert client.post(f'/api/mini/maple/attempts/{attempt}/send').status_code == 409


def test_init_data_of_another_school_is_refused(client):
    # signed by harbor's bot, sent to maple
    assert client.post('/api/mini/maple/open', headers=tma('maple', token='1002:harbor-token')).status_code == 401
    assert client.post('/api/mini/maple/open', headers=tma('maple', age=2 * 86400)).status_code == 401
    assert client.get('/api/mini/maple/test').status_code == 200


def test_browser_student_cannot_send(client):
    client.post('/api/mini/maple/open')
    attempt = run_test(client, 'maple', right=3)
    client.post(f'/api/mini/maple/attempts/{attempt}/finish')
    assert client.post(f'/api/mini/maple/attempts/{attempt}/send').status_code == 409


def test_same_user_two_schools_two_students(client):
    client.post('/api/mini/maple/open', headers=tma('maple'))
    client.post('/api/mini/harbor/open', headers=tma('harbor'))

    async def count():
        async with client.app.state.res.sessions() as session:
            return await session.scalar(select(func.count()).select_from(Student).where(Student.tg_id == 42))

    assert client.portal.call(count) == 2
