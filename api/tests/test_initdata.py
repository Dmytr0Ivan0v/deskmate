import json
import time
from urllib.parse import parse_qsl, urlencode

from conftest import TOKENS, init_data

from deskmate.initdata import verify

DAY = 86400


def test_signed_by_the_bot():
    user = verify(init_data('maple'), TOKENS['maple'], DAY)
    assert (user.id, user.name, user.lang) == (42, 'Olena', 'uk')


def test_other_bot_token():
    assert verify(init_data('maple'), TOKENS['harbor'], DAY) is None


def test_changed_user():
    # someone else's id under the original hash
    fields = dict(parse_qsl(init_data('maple')))
    fields['user'] = json.dumps({**json.loads(fields['user']), 'id': 43})
    assert verify(urlencode(fields), TOKENS['maple'], DAY) is None


def test_old():
    assert verify(init_data('maple', age=DAY + 60), TOKENS['maple'], DAY) is None


def test_garbage():
    assert verify('', TOKENS['maple'], DAY) is None
    assert verify(f'auth_date={int(time.time())}', TOKENS['maple'], DAY) is None
