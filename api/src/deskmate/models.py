"""models: the PostgreSQL tables of schools, their students, level tests and flashcard decks."""

from datetime import datetime
from typing import ClassVar

from sqlalchemy import BigInteger, DateTime, ForeignKey, Identity, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# every row below a school goes with it: deleting a sandbox school is one DELETE


class Base(DeclarativeBase):
    type_annotation_map: ClassVar = {str: Text}


class School(Base):
    __tablename__ = 'schools'

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    slug: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    accent: Mapped[str]                      # '#rrggbb'
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))   # None: permanent


class Group(Base):
    __tablename__ = 'groups'
    __table_args__ = (UniqueConstraint('school_id', 'name'),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey('schools.id', ondelete='CASCADE'), index=True)
    name: Mapped[str]


class Student(Base):
    __tablename__ = 'students'
    __table_args__ = (UniqueConstraint('school_id', 'tg_id'),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey('schools.id', ondelete='CASCADE'), index=True)
    group_id: Mapped[int | None] = mapped_column(ForeignKey('groups.id', ondelete='SET NULL'))
    name: Mapped[str]
    tg_id: Mapped[int | None] = mapped_column(BigInteger)    # None: a visitor in a browser
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Test(Base):
    __tablename__ = 'tests'
    __table_args__ = (UniqueConstraint('school_id', 'name'),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey('schools.id', ondelete='CASCADE'), index=True)
    name: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Question(Base):
    __tablename__ = 'questions'
    __table_args__ = (UniqueConstraint('test_id', 'number'),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    test_id: Mapped[int] = mapped_column(ForeignKey('tests.id', ondelete='CASCADE'))
    number: Mapped[int]                      # from 1, the order in the test
    text: Mapped[str]
    options: Mapped[dict[str, str]] = mapped_column(JSONB)   # {'A': 'am', 'B': 'is'}
    correct: Mapped[str]                     # a key of options


class Attempt(Base):
    # one run of a test by a student; finished_at, right and level are set at the end
    __tablename__ = 'attempts'

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey('students.id', ondelete='CASCADE'), index=True)
    test_id: Mapped[int] = mapped_column(ForeignKey('tests.id', ondelete='CASCADE'))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    right: Mapped[int | None]
    level: Mapped[str | None]
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))   # the PDF went to the chat


class Answer(Base):
    __tablename__ = 'answers'

    attempt_id: Mapped[int] = mapped_column(ForeignKey('attempts.id', ondelete='CASCADE'), primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey('questions.id', ondelete='CASCADE'), primary_key=True)
    choice: Mapped[str]                      # a key of the question's options


class Deck(Base):
    __tablename__ = 'decks'
    __table_args__ = (UniqueConstraint('school_id', 'name'),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    school_id: Mapped[int] = mapped_column(ForeignKey('schools.id', ondelete='CASCADE'), index=True)
    name: Mapped[str]
    level: Mapped[str | None]                # a ready deck's CEFR level; None: the teacher's own
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Card(Base):
    __tablename__ = 'cards'
    __table_args__ = (UniqueConstraint('deck_id', 'number'),)

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    deck_id: Mapped[int] = mapped_column(ForeignKey('decks.id', ondelete='CASCADE'))
    number: Mapped[int]                      # from 1, the order in the deck
    term: Mapped[str]
    meaning: Mapped[str]                     # the back: an English definition, or what the teacher wrote
    translation: Mapped[str | None]          # Ukrainian, in the ready decks
    audio: Mapped[str | None]                # an mp3 under /audio/ of the app; None: the browser's voice reads it
