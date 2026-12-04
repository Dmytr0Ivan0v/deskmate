import pytest

from deskmate.config import load_config
from deskmate.tests import FormatError, parse_test


def test_level_test_parses():
    test = parse_test(load_config().level_test.read_text(encoding='utf-8'))
    assert test.name == 'Level test'
    assert len(test.questions) == 15
    assert test.questions[0].options == {'A': 'am', 'B': 'is', 'C': 'are', 'D': 'be'}
    assert test.questions[0].correct == 'B'


def test_question_on_several_lines():
    test = parse_test('Question: 1/2\nI have ___ time.\nAnswer: A. little\nAnswer: B. few\nCorrect: A\n')
    assert test.name is None
    assert test.questions[0].text == '1/2\nI have ___ time.'


@pytest.mark.parametrize(('text', 'line', 'reason'), [
    ('', 1, 'no questions'),
    ('Answer: A. am\n', 1, 'before any Question'),
    ('Question: Hi\nAnswer: A. am\nCorrect: A\n', 1, 'at least two'),
    ('Question: Hi\nAnswer: A. am\nAnswer: B. is\n', 1, 'no Correct'),
    ('Question: Hi\nAnswer: A. am\nAnswer: B. is\nCorrect: C\n', 1, 'not among'),
    ('Question: Hi\nAnswer: A. am\nAnswer: A. is\n', 3, 'repeats'),
    ('Question: Hi\nAnswer: E. am\n', 2, 'Answer: A. text'),
    ('Question: Hi\nAnswer: A. am\nstray text\n', 3, 'unexpected line'),
    ('Question: Hi\nAnswer: A. am\nAnswer: B. is\nCorrect: A\nName: Late\n', 5, 'Name: goes once'),
])
def test_errors_point_to_the_line(text, line, reason):
    with pytest.raises(FormatError, match=reason) as error:
        parse_test(text)
    assert error.value.line == line
