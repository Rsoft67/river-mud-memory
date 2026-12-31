import numpy as np
from mud import classes, entropy, invented_mud, link, load

YEAR = tuple(range(1, 13))


def series(lead, seed=0, years=30):
    """x drives y the day after when lead is not zero."""
    r = np.random.default_rng(seed)
    x = r.normal(size=(years, 366))
    y = r.normal(size=(years, 366))
    y[:, 1:] += lead * x[:, :-1]
    return x, y


def test_classes_have_equal_size():
    assert set(np.bincount(classes(np.random.default_rng(0).normal(size=100), 5))) == {20}


def test_entropy_of_a_fair_coin():
    assert abs(entropy(np.array([0, 1] * 50)) - 1) < 1e-12


def test_real_link_is_found_in_the_right_direction():
    x, y = series(1.0)
    assert link(x, y, YEAR, tries=20)[0] > 5
    assert abs(link(y, x, YEAR, tries=20)[0]) < 0.5


def test_shared_season_is_not_a_link():
    x, y = series(0.0)
    season = 3 * np.sin(np.arange(366) / 58)
    assert abs(link(x + season, y + season, YEAR, tries=20)[0]) < 0.7


def test_files():
    flow, mud = load('09180500')
    assert (~np.isnan(mud)).sum() == 13733
    assert np.isnan(invented_mud(flow, mud)).sum() == (np.isnan(flow) | np.isnan(mud)).sum()
