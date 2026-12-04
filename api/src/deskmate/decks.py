"""decks: flashcards -> the ready decks every school starts with, and a teacher's own deck from lines of text.

A teacher's deck, one card per line, blank lines ignored:

    apple - яблуко
    borrow - to take something you will give back
"""

import re
from dataclasses import dataclass
from pathlib import Path

import yaml
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from deskmate.levels import LEVELS
from deskmate.models import Card, Deck
from deskmate.tests import FormatError

# a hyphen or a dash with spaces around it; 'well-known' keeps its hyphen
SEPARATOR = re.compile(r'\s+[-–—]\s+')
MAX_LENGTH = 120


@dataclass(frozen=True)
class NewCard:
    term: str
    meaning: str
    translation: str | None = None
    audio: str | None = None     # an mp3 under /audio/


@dataclass(frozen=True)
class ReadyDeck:
    level: str
    name: str
    cards: tuple[NewCard, ...]


def ready_decks(path: Path) -> tuple[ReadyDeck, ...]:
    with path.open(encoding='utf-8') as f:
        raw = yaml.safe_load(f)
    decks = []
    for d in raw['decks']:
        if d['level'] not in LEVELS:
            raise ValueError(f'{path}: {d["name"]}: level {d["level"]!r} is not one of {LEVELS}')
        for c in d['cards']:
            if not {'meaning', 'translation', 'audio'} <= c.keys():
                raise ValueError(f'{path}: {c["term"]}: the card has no back or audio yet, run make decks')
        decks.append(ReadyDeck(d['level'], d['name'], tuple(NewCard(**c) for c in d['cards'])))
    return tuple(decks)


def parse_cards(text: str) -> list[NewCard]:
    cards = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        parts = SEPARATOR.split(line, maxsplit=1)
        if len(parts) != 2 or not all(parts):
            raise FormatError(number, "expected 'word - meaning'")
        if max(len(p) for p in parts) > MAX_LENGTH:
            raise FormatError(number, f'longer than {MAX_LENGTH} characters')
        cards.append(NewCard(parts[0], parts[1]))
    if not cards:
        raise FormatError(1, 'no cards')
    return cards


async def add_deck(
    session: AsyncSession, school_id: int, name: str, cards: list[NewCard] | tuple[NewCard, ...],
    level: str | None = None,
) -> Deck:
    deck = Deck(school_id=school_id, name=name, level=level)
    session.add(deck)
    await session.flush()
    session.add_all(
        Card(deck_id=deck.id, number=number, term=c.term, meaning=c.meaning, translation=c.translation, audio=c.audio)
        for number, c in enumerate(cards, start=1)
    )
    return deck


async def give_ready_decks(session: AsyncSession, school_id: int, decks: tuple[ReadyDeck, ...]) -> None:
    for d in decks:
        await add_deck(session, school_id, d.name, d.cards, d.level)


async def decks_of(session: AsyncSession, school_id: int) -> list[tuple[Deck, int]]:
    # the ready decks by level, then the teacher's own, oldest first; with the number of cards
    rows = await session.execute(
        select(Deck, func.count(Card.id)).join(Card, Card.deck_id == Deck.id)
        .where(Deck.school_id == school_id).group_by(Deck.id)
        .order_by(Deck.level.asc().nulls_last(), Deck.id)
    )
    return [(deck, count) for deck, count in rows.all()]


async def cards_of(session: AsyncSession, deck_id: int) -> list[Card]:
    return list(await session.scalars(select(Card).where(Card.deck_id == deck_id).order_by(Card.number)))
