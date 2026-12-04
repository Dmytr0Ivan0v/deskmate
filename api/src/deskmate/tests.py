"""tests: a level test in the .txt upload format -> ParsedTest -> rows of a school.

The format, one item per line, blank lines ignored:

    Name: Level test            optional, first
    Question: My sister ___ a teacher.
    Answer: A. am               two to four options, A-D
    Answer: B. is
    Correct: B

Lines after Question: and before the first Answer: continue the question.
"""

import re
from dataclasses import dataclass, field

from sqlalchemy.ext.asyncio import AsyncSession

from deskmate.models import Question, Test

ANSWER = re.compile(r'Answer:\s*([A-D])\.\s*(.+)')
CORRECT = re.compile(r'Correct:\s*([A-D])')


class FormatError(ValueError):
    def __init__(self, line: int, reason: str):
        super().__init__(f'line {line}: {reason}')
        self.line = line
        self.reason = reason


@dataclass(frozen=True)
class ParsedQuestion:
    text: str
    options: dict[str, str]      # {'A': 'am', 'B': 'is'}
    correct: str


@dataclass(frozen=True)
class ParsedTest:
    name: str | None             # None when the file has no Name: line
    questions: tuple[ParsedQuestion, ...]


@dataclass
class Draft:
    line: int                    # of its Question:, for errors
    text: str
    options: dict[str, str] = field(default_factory=dict)
    correct: str | None = None

    def done(self) -> ParsedQuestion:
        if not self.text:
            raise FormatError(self.line, 'the question has no text')
        if len(self.options) < 2:
            raise FormatError(self.line, 'a question needs at least two answers')
        if self.correct is None:
            raise FormatError(self.line, 'the question has no Correct: line')
        if self.correct not in self.options:
            raise FormatError(self.line, f'Correct: {self.correct} is not among the answers')
        return ParsedQuestion(self.text, self.options, self.correct)


def parse_test(text: str) -> ParsedTest:
    name = None
    questions: list[ParsedQuestion] = []
    draft: Draft | None = None
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith('Name:'):
            if name is not None or draft is not None:
                raise FormatError(number, 'Name: goes once, before the questions')
            name = line.removeprefix('Name:').strip()
            if not name:
                raise FormatError(number, 'Name: is empty')
        elif line.startswith('Question:'):
            if draft is not None:
                questions.append(draft.done())
            draft = Draft(number, line.removeprefix('Question:').strip())
        elif line.startswith('Answer:'):
            if draft is None:
                raise FormatError(number, 'Answer: before any Question:')
            if draft.correct is not None:
                raise FormatError(number, 'Answer: after Correct:')
            match = ANSWER.fullmatch(line)
            if not match:
                raise FormatError(number, "expected 'Answer: A. text'")
            key, option = match.groups()
            if key in draft.options:
                raise FormatError(number, f'answer {key} repeats')
            draft.options[key] = option
        elif line.startswith('Correct:'):
            if draft is None:
                raise FormatError(number, 'Correct: before any Question:')
            match = CORRECT.fullmatch(line)
            if not match:
                raise FormatError(number, "expected 'Correct: A'")
            draft.correct = match.group(1)
        else:
            if draft is None or draft.options:
                raise FormatError(number, f'unexpected line: {line[:40]}')
            draft.text = f'{draft.text}\n{line}' if draft.text else line
    if draft is None:
        raise FormatError(1, 'no questions')
    questions.append(draft.done())
    return ParsedTest(name, tuple(questions))


async def add_test(session: AsyncSession, school_id: int, name: str, questions: tuple[ParsedQuestion, ...]) -> Test:
    test = Test(school_id=school_id, name=name)
    session.add(test)
    await session.flush()
    session.add_all(
        Question(test_id=test.id, number=number, text=q.text, options=q.options, correct=q.correct)
        for number, q in enumerate(questions, start=1)
    )
    return test
