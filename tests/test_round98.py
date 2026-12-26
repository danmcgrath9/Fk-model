"""Test 135: the dogs' orders at TAB's first price and in BetMatic's queue."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "greyhound"))
import open_brief as OB            # noqa: E402
import sheet_orders as O           # noqa: E402
import topaz_prize_sheet as S      # noqa: E402
import topaz_round81 as R81        # noqa: E402
import topaz_round98 as T          # noqa: E402


def one(send, race=(1, 1, 1)):
    return T.orders(send, np.array(race))


def band(price):
    return int(R81.band_of(np.array([price]), T.GRID)[0])


def test_stakes_are_the_live_rules_at_the_band_the_price_falls_in():
    g = np.random.default_rng(2)
    n = 3000
    P = np.sort(g.uniform(.05, .6, (n, len(T.GRID))), axis=1)[:, ::-1]
    price, ded = np.round(np.exp(g.uniform(np.log(1.3), np.log(35), n)), 2), g.choice([0, .12], n)
    t = pd.DataFrame({"price": price, "ded": ded})
    j = R81.band_of(price, T.GRID)
    hit, _, u = S.sheet_bets(t, np.column_stack([P[np.arange(n), j], P[np.arange(n), j + 1]]))
    s = T.stakes(P, ded)
    assert hit.sum() > 100 and np.allclose(s[np.arange(n), j], u)
    o = T.orders(T.bands_as_sent(s), np.arange(n))
    on, at = T.at_first(o, price)
    assert np.allclose(np.bincount(o.row, weights=np.where(on, o.u, 0), minlength=n), u) and (at[on] == price[o.row[on]]).all()


def test_tab_prices_by_the_second():
    r = {"date": "2026-08-01", "runners": [
        {"name": "1. A Dog", "books": {"Tab": {"flucs": [[4.6, "2026-07-31T21:00:00Z"], [4.2, "2026-07-31T21:00:10Z"]]}}},
        {"name": "B Dog", "books": {"Tab": {"flucs": [[3.0, "2026-07-31T21:00:02.5Z"]]}}},
        {"name": "Out", "scratched": "2026-07-31T22:00:00Z", "books": {"Tab": {"flucs": [[9.0, "2026-07-31T21:00:00Z"]]}}}]}
    a, b = T.seconds_of(r, 20)
    assert a[1] == "1. A Dog" and np.isclose(a[2][:10], 4.6).all() and np.isclose(a[2][10:], 4.2).all()
    assert np.isnan(b[2][:3]).all() and np.isclose(b[2][3:], 3.0).all()


def path(*steps):
    v = np.full(T.SECONDS + 1, np.nan, np.float32)
    for at, p in steps:
        v[at:] = p
    return v


def test_the_queue_looks_waits_and_stops():
    hi, lo = band(4.6), band(3.6)
    P = np.stack([path((0, 4.6), (12, 3.6)), path((0, 4.6), (12, 3.6)), path((5, 4.6))])
    o = one([(0, hi, hi, 1.0), (0, lo, lo, .8), (1, lo, lo, .8), (1, hi, hi, 1.0), (2, hi, hi, 1.0)])
    on, at = T.in_queue(o, P, 8, 1)                  # looked at in the 8th, 9th, 10th, 11th and 12th second
    # dog 0's top band is on at $4.60, then its lower band, waiting over its ceiling, goes on as well when $3.60 comes
    assert list(on) == [True, True, True, True, True] and np.allclose(at, [4.6, 3.6, 3.6, 4.6, 4.6])
    assert T.twice(o, (on, at), T.at_first(o, np.array([4.6, 4.6, 4.6])), np.ones(3, bool)) == 2
    on, _ = T.in_queue(o, P, 8, 2)                   # the 8th, 10th, 12th, 14th and 16th: dog 1's top band has gone
    assert list(on) == [True, True, True, False, True]


def test_an_order_over_its_ceiling_looks_for_the_seconds_asked():
    lo = band(3.6)
    P = np.stack([path((0, 4.6), (12, 3.6)), path((0, 3.6))])
    o = one([(0, lo, lo, .8), (1, lo, lo, .8)])                       # the price comes down to dog 0's band 4 seconds after the look
    for n, want in ((0, [False, True]), (3, [False, True]), (4, [True, True]), (60, [True, True])):
        assert list(T.in_queue(o, P, 8, 0, looks=n)[0]) == want


def test_nested_orders_do_not_double():
    hi, lo = band(4.6), band(3.6)
    o = one([(0, lo, hi, .8), (0, hi, hi, .2)], race=(1,))
    P = np.stack([path((0, 4.6), (12, 3.6))])
    bet = T.in_queue(o, P, 8, 1)
    assert list(bet[0]) == [True, True] and T.twice(o, bet, T.at_first(o, np.array([4.6])), np.ones(1, bool)) == 0


def test_the_report_runs_on_made_up_races(capsys):
    g = np.random.default_rng(5)
    races, k = 300, 7
    n = races * k
    race = np.repeat(np.arange(races), k)
    true = g.dirichlet(np.ones(k) * 2, races).ravel()
    pred = 1 / (true * 1.25)
    price = np.clip(np.round(pred * np.exp(g.normal(0, .25, n)), 1), 1.2, 60)
    ours = true * np.exp(g.normal(0, .1, n))
    P = (.7 * ours[:, None] + .3 / T.GRID[None, :] / 1.25).astype(np.float32)
    day = np.repeat(np.datetime64("2025-10-01") + np.arange(races), k)
    z = {"P": P, "pred": pred, "ours": np.log(ours), "race": race, "date": day, "price": price, "ded": np.zeros(n), "q": true,
         "won": (true == np.repeat(true.reshape(-1, k).max(axis=1), k)).astype(float), "full": np.ones(n), "n_later": np.zeros(n),
         "path": np.repeat(price[:, None], T.SECONDS + 1, axis=1).astype(np.float32), "open": ours}
    sh = T.sheets(z)
    assert sh["up to two a dog, 6 a race"].groupby("race").size().max() <= 6
    a = T.score(sh["today: every band, as sent"], T.at_first(sh["today: every band, as sent"], price), z, np.ones(n, bool))
    b = T.score(sh["up to two a dog, every dog"], T.at_first(sh["up to two a dog, every dog"], price), z, np.ones(n, bool))
    assert a["units"] > 0 and b["units"] > .8 * a["units"]
    T.report(z, [(8, 1.1)])
    out = capsys.readouterr().out
    assert out.count("| today: every band, as sent |") == 2 and "nan" not in out


def test_the_retry_table_runs(capsys):
    g = np.random.default_rng(7)
    races, k = 200, 7
    n = races * k
    race = np.repeat(np.arange(races), k)
    q = g.dirichlet(np.ones(k) * 2, races).ravel()
    price = np.round(np.clip(1 / q * g.uniform(.8, 1.5, n), 1.05, 60), 2)
    P = np.clip(q[:, None] * np.linspace(1.3, .9, len(T.GRID))[None, :], 0, .97)
    later = np.arange(T.SECONDS + 1)[None, :] >= 15                    # every price a tenth shorter from the 15th second
    z = {"P": P, "pred": np.clip(price * g.uniform(.8, 1.2, n), 1.05, 60), "race": race, "price": price, "ded": np.zeros(n), "q": q,
         "won": (np.arange(n) % k == 0).astype(float), "full": np.ones(n), "n_later": np.zeros(n), "ours": np.log(q),
         "path": np.where(later, .9 * price[:, None], price[:, None]).astype(np.float32),
         "date": np.repeat(np.datetime64("2025-10-01") + np.arange(races) * 2, k)}
    T.tries(z, [60, 5, 0], [(0, .5)])
    out = [x.split(" | ") for x in capsys.readouterr().out.splitlines() if x.startswith("| 0 s")]
    more = [int(x[9].replace(",", "")) for x in out]
    assert [x[1] for x in out] == ["60", "5", "0"] and more[0] >= more[1] >= more[2] == 0 and more[0] > 0


def test_prices_join_on_the_day_and_the_name(tmp_path):
    import gzip
    import json
    races = [{"date": "2026-08-01", "runners": [
        {"name": "A Dog", "books": {"Tab": {"flucs": [[4.6, "2026-07-31T21:00:00Z"], [4.2, "2026-07-31T21:00:10Z"]]}}}]}]
    with gzip.open(tmp_path / "betwatch_VIC_G_2026-08.json.gz", "wt") as fh:
        json.dump({"races": races}, fh)
    t = pd.DataFrame({"date": pd.to_datetime(["2026-08-01", "2026-08-02"]), "dog_name": ["A DOG", "A DOG"]})
    p = T.paths(t, str(tmp_path))
    assert np.isclose(p[0][[0, 9, 10]], [4.6, 4.6, 4.2]).all() and np.isnan(p[1]).all()


def test_a_higher_cap_only_moves_the_dogs_it_held_back():
    n = len(T.GRID)
    P = np.vstack([np.linspace(.95, .75, n), np.linspace(.5, .3, n)])          # a dog far under its price, and an ordinary one
    five, more = T.stakes(P, np.zeros(2)), T.stakes(P, np.zeros(2), cap=5 * OB.UNIT)
    assert np.isclose(five.max(), OB.CAP / OB.UNIT) and np.isclose(more.max(), 5)
    under = five < OB.CAP / OB.UNIT - 1e-9
    assert np.allclose(five[under], more[under]) and (more >= five).all()


def test_the_caps_table_runs_and_the_fall_counts_from_the_start(capsys):
    assert T.fall(pd.Series([-2.0, 5.0, -1.0, -3.0], index=[1, 2, 3, 4])) == 4 and T.fall(pd.Series([-2.0])) == 2
    g = np.random.default_rng(6)
    races, k = 200, 7
    n = races * k
    race = np.repeat(np.arange(races), k)
    q = g.dirichlet(np.ones(k), races).ravel()
    price = np.round(np.clip(1 / q * g.uniform(.7, 1.6, n), 1.05, 60), 2)
    P = np.clip(q[:, None] * np.linspace(1.3, .9, len(T.GRID))[None, :], 0, .97)
    z = {"P": P, "pred": np.clip(price * g.uniform(.8, 1.2, n), 1.05, 60), "race": race, "price": price, "ded": np.zeros(n), "q": q,
         "won": (np.arange(n) % k == 0).astype(float), "full": np.ones(n), "n_later": np.zeros(n),
         "date": np.repeat(np.datetime64("2025-10-01") + np.arange(races) * 2, k)}
    T.caps(z, [OB.CAP / OB.UNIT, 5])
    rows = [r.split("|") for r in capsys.readouterr().out.splitlines() if r.startswith(("| every", "| small"))]
    assert len(rows) == 4 and rows[0][2].strip() == "2.67u" and rows[1][2].strip() == "5.00u"
    assert float(rows[1][4].replace(",", "")) > float(rows[0][4].replace(",", ""))           # more on, on the same dogs
    assert rows[0][12] == rows[1][12] and int(rows[0][12]) > 0
