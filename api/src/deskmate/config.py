"""config: config.yaml -> Config."""

import os
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from deskmate.levels import check_thresholds

# api/config.yaml; DESKMATE_CONFIG overrides it
DEFAULT_PATH = Path(__file__).resolve().parents[2] / 'config.yaml'


@dataclass(frozen=True)
class School:
    slug: str                    # in URLs and bot routes
    name: str
    accent: str                  # '#rrggbb'
    bot_token_env: str           # the variable holding the bot token


@dataclass(frozen=True)
class Sandbox:
    name: str
    minutes: int                 # from the button to deletion
    sweep_minutes: int
    demo: Path                   # .yaml with the made-up groups and students
    upload_kb: int
    max_questions: int
    max_cards: int
    max_tests: int
    max_decks: int
    max_live: int


@dataclass(frozen=True)
class Config:
    schools: tuple[School, ...]
    level_test: Path             # .txt in the upload format
    decks: Path                  # .yaml with the ready decks
    levels: dict[str, float]     # level -> share of right answers, see levels.py
    browser_days: int
    pdf_fonts: dict[str, Path]   # fpdf2 style ('' or 'B') -> .ttf
    init_data_hours: int
    sandbox: Sandbox


def load_config(path: Path | None = None) -> Config:
    path = path or Path(os.environ.get('DESKMATE_CONFIG', DEFAULT_PATH))
    with path.open(encoding='utf-8') as f:
        raw = yaml.safe_load(f)
    schools = tuple(School(**s) for s in raw['schools'])
    slugs = [s.slug for s in schools]
    if len(set(slugs)) != len(slugs):
        raise ValueError(f'{path}: school slugs repeat: {slugs}')
    sandbox = Sandbox(**raw['sandbox'] | {'demo': (path.parent / raw['sandbox']['demo']).resolve()})
    for s in schools:
        if not re.fullmatch(r'#[0-9a-f]{6}', s.accent):
            raise ValueError(f'{path}: {s.slug}: accent {s.accent!r} is not #rrggbb')
    check_thresholds(raw['levels'])
    return Config(
        schools=schools,
        level_test=(path.parent / raw['level_test']).resolve(),
        decks=(path.parent / raw['decks']).resolve(),
        levels=raw['levels'],
        browser_days=raw['browser']['session_days'],
        pdf_fonts={style: (path.parent / raw['pdf'][key]).resolve() for style, key in (('', 'regular'), ('B', 'bold'))},
        init_data_hours=raw['telegram']['init_data_hours'],
        sandbox=sandbox,
    )
