"""webhooks: Telegram updates of each school's bot -> the Dispatcher; and the command that points the bots here.

    python -m deskmate.webhooks set      the webhook of every bot at PUBLIC_URL, with the secret
    python -m deskmate.webhooks info     where Telegram sends updates and its last delivery error
    python -m deskmate.webhooks delete
"""

import asyncio
import hmac
import os
import sys
from typing import Annotated

from aiogram.types import MenuButtonWebApp, Update, WebAppInfo
from fastapi import APIRouter, Header, HTTPException, Request, Response

from deskmate import bots, events
from deskmate.config import load_config

router = APIRouter()


def webhook_url(public_url: str, bot_id: int) -> str:
    return f'{public_url}/api/telegram/{bot_id}'


def kind_of(update: Update) -> str:
    # a command by its name; any other text stays private
    text = update.message.text if update.message else None
    if text and text.startswith('/'):
        return text.split()[0].split('@')[0][:32]
    return update.event_type


@router.post('/api/telegram/{bot_id}')
async def receive(
    bot_id: int, request: Request,
    secret: Annotated[str | None, Header(alias='X-Telegram-Bot-Api-Secret-Token')] = None,
) -> Response:
    res = request.app.state.res
    # the secret first: without it nobody learns which bot ids are served here
    if secret is None or not hmac.compare_digest(secret, res.webhook_secret):
        raise HTTPException(403, 'secret')
    slug = next((slug for slug, bot in res.bots.items() if bot.id == bot_id), None)
    if slug is None:
        raise HTTPException(404, 'bot')
    bot = res.bots[slug]
    update = Update.model_validate(await request.json(), context={'bot': bot})
    await events.emit(res.redis, slug, f'telegram update -> {kind_of(update)}')
    await bots.dispatcher.feed_update(bot, update, slug=slug, sessions=res.sessions, public_url=res.public_url)
    return Response(status_code=200)


async def main(command: str) -> None:
    public_url = os.environ['PUBLIC_URL']
    for slug, bot in bots.open_bots(load_config()).items():
        async with bot:
            if command == 'set':
                await bot.set_webhook(
                    webhook_url(public_url, bot.id), secret_token=os.environ['TELEGRAM_WEBHOOK_SECRET'],
                    allowed_updates=bots.dispatcher.resolve_used_update_types(), drop_pending_updates=True)
                # the button next to the message field opens the app too
                await bot.set_chat_menu_button(menu_button=MenuButtonWebApp(
                    text='App', web_app=WebAppInfo(url=bots.mini_url(public_url, slug))))
            elif command == 'delete':
                await bot.delete_webhook(drop_pending_updates=True)
            info = await bot.get_webhook_info()
            print(f'{slug}: {info.url or "no webhook"}, pending {info.pending_update_count}, '
                  f'last error: {info.last_error_message or "none"}')


if __name__ == '__main__':
    command = sys.argv[1] if len(sys.argv) > 1 else ''
    if command not in ('set', 'info', 'delete'):
        sys.exit(__doc__)
    asyncio.run(main(command))
