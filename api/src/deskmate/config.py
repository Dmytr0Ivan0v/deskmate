"""config: config.yaml -> Config."""

import os
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

# api/config.yaml; DESKMATE_CONFIG overrides it
DEFAULT_PATH = Path(__file__).resolve().parents[2] / 'config.yaml'


@dataclass(frozen=True)
class School:
    slug: str                    # in URLs and bot routes
    name: str
    accent: str                  # '#rrggbb'


@dataclass(frozen=True)
class Config:
    schools: tuple[School, ...]


def load_config(path: Path | None = None) -> Config:
    path = path or Path(os.environ.get('DESKMATE_CONFIG', DEFAULT_PATH))
    with path.open(encoding='utf-8') as f:
        raw = yaml.safe_load(f)
    schools = tuple(School(**s) for s in raw['schools'])
    slugs = [s.slug for s in schools]
    if len(set(slugs)) != len(slugs):
        raise ValueError(f'{path}: school slugs repeat: {slugs}')
    for s in schools:
        if not re.fullmatch(r'#[0-9a-f]{6}', s.accent):
            raise ValueError(f'{path}: {s.slug}: accent {s.accent!r} is not #rrggbb')
    return Config(schools=schools)
