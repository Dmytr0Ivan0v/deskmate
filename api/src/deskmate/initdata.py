"""initdata: Telegram Mini App initData + the bot token -> the Telegram user, or None if it is forged or old.

https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl


@dataclass(frozen=True)
class TelegramUser:
    id: int
    name: str
    lang: str | None             # language_code of the Telegram app, 'uk', 'en'


def sign(fields: dict[str, str], token: str) -> str:
    # every field but hash, sorted, one 'key=value' a line
    check = '\n'.join(f'{key}={value}' for key, value in sorted(fields.items()))
    secret = hmac.new(b'WebAppData', token.encode(), hashlib.sha256).digest()
    return hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()


def verify(init_data: str, token: str, max_age: int) -> TelegramUser | None:
    try:
        fields = dict(parse_qsl(init_data, strict_parsing=True))
    except ValueError:
        return None
    received = fields.pop('hash', '')
    if not hmac.compare_digest(sign(fields, token), received):
        return None
    if time.time() - int(fields.get('auth_date', '0')) > max_age:
        return None
    if 'user' not in fields:
        return None
    user = json.loads(fields['user'])
    name = ' '.join(part for part in (user.get('first_name'), user.get('last_name')) if part)
    return TelegramUser(id=user['id'], name=name or 'Student', lang=user.get('language_code'))
