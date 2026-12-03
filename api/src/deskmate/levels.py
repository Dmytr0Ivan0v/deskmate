"""levels: right answers -> CEFR level."""

# the levels a test tells apart, from the lowest
LEVELS = ('A1', 'A2', 'B1', 'B2', 'C1')


def check_thresholds(thresholds: dict[str, float]) -> None:
    names = list(thresholds)
    if names != list(LEVELS[1:]):
        raise ValueError(f'levels: expected {list(LEVELS[1:])} in this order, got {names}')
    shares = list(thresholds.values())
    if shares != sorted(shares) or not 0 < shares[0] <= shares[-1] <= 1:
        raise ValueError(f'levels: shares must grow within (0, 1]: {thresholds}')


def level_for(right: int, total: int, thresholds: dict[str, float]) -> str:
    share = right / total
    level = LEVELS[0]
    for name in LEVELS[1:]:
        if share >= thresholds[name]:
            level = name
    return level
