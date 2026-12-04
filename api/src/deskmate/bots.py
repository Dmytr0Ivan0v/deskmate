"""bots: every school's Telegram bot -> one Dispatcher; a message makes the sender a student and gets the Mini App button."""

import os

from aiogram import Bot, Dispatcher, F, Router
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker

from deskmate import students
from deskmate.config import Config
from deskmate.models import School

TEXTS = {
    'en': {
        'hello': "Hi, {name}! I'm the bot of {school}.\nTake the level test or practise words in the app.",
        'open': 'Open the app',
    },
    'uk': {
        'hello': 'Вітаю, {name}! Я бот школи {school}.\nПройдіть тест рівня або повторіть слова в застосунку.',
        'open': 'Відкрити застосунок',
    },
}

router = Router()
# the bots of all schools share it; the school comes with each update, see webhooks.py
dispatcher = Dispatcher()
dispatcher.include_router(router)


def open_bots(config: Config) -> dict[str, Bot]:
    return {s.slug: Bot(os.environ[s.bot_token_env]) for s in config.schools}


def lang_of(code: str | None) -> str:
    return 'uk' if code == 'uk' else 'en'


def mini_url(public_url: str, slug: str) -> str:
    # no lang: inside Telegram the app takes the user's language
    return f'{public_url}/mini/?school={slug}'


@router.message(F.chat.type == 'private')
async def greet(message: Message, slug: str, sessions: async_sessionmaker, public_url: str) -> None:
    user = message.from_user
    async with sessions() as session:
        school = await session.scalar(select(School).where(School.slug == slug))
        await students.from_telegram(session, school.id, user.id, user.full_name)
        await session.commit()
    t = TEXTS[lang_of(user.language_code)]
    button = InlineKeyboardButton(text=t['open'], web_app=WebAppInfo(url=mini_url(public_url, slug)))
    await message.answer(
        t['hello'].format(name=user.first_name, school=school.name),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[button]]),
    )
