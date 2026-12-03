import pytest

from deskmate.config import load_config
from deskmate.levels import level_for


@pytest.mark.parametrize(('right', 'level'), [
    (0, 'A1'), (3, 'A1'), (4, 'A2'), (6, 'A2'), (7, 'B1'), (9, 'B1'), (10, 'B2'), (12, 'B2'), (13, 'C1'), (15, 'C1'),
])
def test_fifteen_questions(right, level):
    assert level_for(right, 15, load_config().levels) == level


def test_longer_test_scales():
    # a teacher's 40-question test: the same shares, other counts
    levels = load_config().levels
    assert level_for(17, 40, levels) == 'A2'
    assert level_for(18, 40, levels) == 'B1'
