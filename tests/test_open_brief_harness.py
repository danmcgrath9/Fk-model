"""The harness approach on greyhounds: the ratings read only earlier days, and find what they are meant to find."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "greyhound"))
import open_brief as OB                  # noqa: E402
import open_brief_harness as HX          # noqa: E402


@pytest.fixture(autouse=True)
def fresh():
    HX.KEEP.clear()
    yield
    HX.KEEP.clear()


def kennel(races=1500, dogs=6, pool=240, seed=0, start="2024-01-01", days=300, span=40):
    """Dogs of fixed strength, graded: strong dogs meet strong dogs, so a price alone misleads and a price against the
    rivals it was given does not."""
    rng = np.random.default_rng(seed)
    strength = np.sort(rng.normal(0, 1.2, pool))
    rows = []
    day = pd.to_datetime(start) + pd.to_timedelta(np.sort(rng.integers(0, days, races)), unit="D")
    for i in range(races):
        lo = rng.integers(0, pool - span + 1)
        d = rng.choice(np.arange(lo, lo + span), dogs, replace=False)
        p = np.exp(strength[d]) / np.exp(strength[d]).sum()
        order = np.argsort(-(np.log(p) + rng.gumbel(size=dogs)))
        fin = np.empty(dogs)
        fin[order] = np.arange(1, dogs + 1)
        for j in range(dogs):
            rows.append((i, day[i], str(d[j]), "P", 400.0, j + 1, fin[j], float(fin[j] == 1), (fin[j] - 1) * 1.5, p[j], strength[d[j]]))
    return pd.DataFrame(rows, columns=["race_id", "date", "dog", "track", "distance", "box", "h_finish", "h_won", "h_margin",
                                       "h_p_mkt", "strength"])


def test_a_race_never_teaches_its_own_day():
    r = kennel(races=300)
    P = HX.prepare(r)
    a = HX.ratings(P, True, **HX.MARKET)
    last = r.date.max()
    z = r.copy()
    z.loc[z.date == last, "h_p_mkt"] = np.random.default_rng(1).random((z.date == last).sum())
    b = HX.ratings(HX.prepare(z), True, **HX.MARKET)
    assert np.allclose(a, b)                                   # the last day's prices change nothing on or before it
    first = P["date"] == P["date"].min()
    assert (a[first] == 0).all()


def test_the_market_rating_reads_a_price_against_its_rivals():
    r = kennel()
    P = HX.prepare(r)
    late = P["date"] >= np.datetime64("2024-08-01")
    truth = r.strength.values[P["row"]]
    mk = HX.ratings(P, True, **HX.MARKET)[:, 1]
    past = r.sort_values(["date", "race_id"], kind="mergesort")
    avg = np.log(past.h_p_mkt).groupby(past.dog).transform(lambda s: s.shift().rolling(5, min_periods=1).mean()).values
    ok = late & np.isfinite(avg)
    c = {n: np.corrcoef(v[ok], truth[ok])[0, 1] for n, v in (("market", mk), ("average price", avg))}
    assert c["market"] > 0.7 and c["market"] > c["average price"] + 0.25, c


def test_tuning_never_scores_worse_than_where_it_started():
    P = HX.prepare(kennel(races=500))
    start = HX.fits(P, HX.ratings(P, True, **HX.MARKET))
    o, cur, s = HX.tuned(P, True, HX.MARKET)
    assert s <= start and s == pytest.approx(HX.fits(P, HX.ratings(P, True, **cur)))


@pytest.mark.parametrize("tab", [False, True])
def test_their_learner_prices_every_runner_and_beats_an_even_field(tab):
    r = kennel(races=1100, days=420, span=240)            # open fields: the strong dogs are worth finding
    t = r.rename(columns={"h_won": "won", "h_p_mkt": "q"})[["race_id", "dog", "date", "won", "q"]].copy()
    t["full"], t["tab"], t["p_book"], t["price"], t["ded"], t["n_later"] = True, 1 / 6, 1 / 6, 5.0, 0.0, 0
    t["p_open"], t["x_a"], t["x_lp_tab"], t["x_track"] = t.tab, 0.0, np.log(1 / 6), "P"
    b = OB.Brief(t, r.drop(columns="strength"), {"inputs": ["x_a", "x_lp_tab"], "cats": ["x_track"]})
    p = OB.walk(lambda *a: HX.hx(*a, tab=tab, seeds=1), b, say=lambda s: None)
    m = np.isfinite(p)
    won = t.won.values == 1
    assert m.sum() > 500 and -np.log(p[m & won]).mean() < np.log(6) - 0.05
