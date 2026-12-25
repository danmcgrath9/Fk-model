import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "greyhound"))
import sheet_orders as O   # noqa: E402

GRID = np.array([2.0, 3.0, 4.0, 6.0, 9.0])          # four bands


def value(s, w, orders):
    """The definition, by hand: w (x - 1) (2 s c - c^2) summed over the bands."""
    mid = np.sqrt(GRID[:-1] * GRID[1:])
    c = np.zeros(4)
    for a, b, st in orders:
        c[a:b + 1] += st
    return float((w * (mid - 1) * (2 * s * c - c * c)).sum())


def test_bands_are_the_live_sheets():
    lo, hi = O.cents(np.array([1.15, 1.313, 1.5]))
    assert list(lo) == [1.15, 1.32] and list(hi) == [1.31, 1.49]


def test_one_order_when_the_stake_is_flat_and_two_when_it_steps():
    w = np.array([.1, .4, .4, .1])
    flat, step = np.array([0, 1., 1., 0]), np.array([0, 1., 2., 2.])
    f, g = O.fit(np.array([flat, step]), np.array([w, w]), GRID)
    assert [x[1] for x in f] == [[(1, 2, 1.0)]]                       # exact with one, so no second is offered
    assert [(a, b) for a, b, _ in g[1][1]] == [(1, 3), (2, 3)] and np.allclose([x[2] for x in g[1][1]], [1, 1])
    assert np.isclose(g[1][0], value(step, w, g[1][1])) and np.isclose(g[0][0], value(step, w, g[0][1]))
    assert g[1][0] > g[0][0]


def test_the_fit_is_the_best_of_every_shape():
    rng = np.random.default_rng(4)
    for _ in range(20):
        s, w = np.round(rng.uniform(0, 2, 4) * (rng.random(4) > .3), 2), rng.dirichlet(np.ones(4))
        got = O.fit(s[None], w[None], GRID)[0]
        if not got:
            assert not s.any()
            continue
        best = max(value(s, w, [(a, b, c)]) for a in range(4) for b in range(a, 4) for c in np.linspace(0, 2, 81))
        assert got[0][0] >= best - 1e-9 and np.isclose(got[0][0], value(s, w, got[0][1]))
        assert len(got) == 1 or np.isclose(got[1][0], value(s, w, got[1][1]))


def test_a_dog_that_cannot_land_on_its_bands_has_no_order():
    assert O.fit(np.array([[0, 0, 0, 1.]]), np.array([[.5, .5, 0, 0]]), GRID) == [[]]


def test_landing_sums_to_one_and_follows_the_miss():
    pred = np.full(4000, 4.0)
    first = 4.0 * np.exp(np.random.default_rng(1).normal(0, .3, 4000))
    m = O.misses(pred, first)
    w = O.landing(np.array([4.0]), m, np.geomspace(1.05, 60, 40))[0]
    assert np.isclose(w.sum(), 1, atol=1e-6)
    w = O.landing(np.array([4.0]), m, GRID)[0]
    assert np.isclose(w[1], np.mean((first >= 2.995) & (first < 3.995)), atol=.01)


def test_a_race_keeps_its_most_valuable_orders_firsts_before_seconds():
    w = np.array([.1, .4, .4, .1])
    s = np.array([[0, 1., 3., 3.], [0, .2, .2, 0], [0, 2., 2., 0], [0, 1., 1., 0]])
    fits = O.fit(s, np.tile(w, (4, 1)), GRID)
    race = np.array([7, 7, 7, 8])
    got = O.allot(fits, race, 3)
    assert [x[0] for x in got] == [0, 2, 0, 3]                        # race 7: dogs 0 and 2, then dog 0's extra; race 8
    assert len(O.allot(fits, race, 1)) == 2 and O.allot(fits, race, 1)[0][0] == 0
    one = O.allot(fits, race, 1)[0]
    assert np.isclose(one[3], fits[0][0][1][0][2])                    # one order: the stake that is best alone
    assert {x[0] for x in O.allot(fits, race, 9, floor=.5)} == {0, 2, 3}


def test_a_third_order_is_nested_adds_value_and_goes_last():
    s, w = np.array([[1., 2., 3., 2.]]), np.array([[.2, .3, .3, .2]])
    two = O.fit(s, w, GRID)
    f = O.deeper(two, s, w, GRID, 3)[0]
    assert len(f) == 3 and f[2][0] > f[1][0] and np.isclose(f[2][0], value(s[0], w[0], f[2][1]))
    c = np.zeros(4)
    for a, b, st in f[2][1]:
        assert st > 0
        c[a:b + 1] += st
    assert np.allclose(c, s[0])                                       # three steps say this ladder exactly
    r = [(a, b) for a, b, _ in f[2][1]]
    assert all(x[0] <= y[0] and x[1] >= y[1] for x, y in zip(r, r[1:]))
    got = O.allot([f, two[0]], np.array([1, 1]), 9)
    assert [x[0] for x in got] == [0, 1, 0, 1, 0] and O.deeper([[]], s, w, GRID) == [[]]


def test_the_small_sheet_holds_its_limits_and_rounds_to_tenths():
    rng = np.random.default_rng(7)
    grid = np.geomspace(1.15, 41.0, 28)
    s = np.round(np.clip(np.cumsum(rng.uniform(-.2, .4, (40, 27)), axis=1), 0, 2.67), 3)
    pred, race = np.exp(rng.uniform(np.log(2), np.log(14), 40)), np.repeat(np.arange(5), 8)
    got = O.small(s, pred, race, grid)
    n = np.bincount([race[r] for r, *_ in got])
    assert n.max() <= 8 and max(np.bincount([r for r, *_ in got])) <= 4
    assert all(u >= .1 - 1e-9 and np.isclose(u * 10, round(u * 10)) for *_, u in got)
    for k in range(5):                                                # every dog's first order before any second
        dogs = [r for r, *_ in got if race[r] == k]
        assert dogs[:len(set(dogs))] == list(dict.fromkeys(dogs))
    assert O.small(s, np.full(40, np.nan), race, grid) == []
    assert O.MISS.shape == (4, 21) and (np.diff(O.MISS, axis=1) > 0).all()


def test_the_small_sheet_never_passes_the_most_on_one_dog():
    rng, grid = np.random.default_rng(3), np.geomspace(1.15, 41.0, 28)
    s = np.round(np.clip(np.cumsum(rng.uniform(-.2, .6, (60, 27)), axis=1), 0, 5), 3)
    pred, race = np.exp(rng.uniform(np.log(1.8), np.log(20), 60)), np.arange(60) // 6
    free, held = O.small(s, pred, race, grid), O.small(s, pred, race, grid, top=4.0)
    most = lambda o: max(sum(x[3] for x in o if x[0] == r) for r in {x[0] for x in o})      # noqa: E731
    assert most(free) > 4.5 and np.isclose(most(held), 4)                   # the last orders in give way
    assert {x[:3] for x in held} <= {x[:3] for x in free}
