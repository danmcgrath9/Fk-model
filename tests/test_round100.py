import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "greyhound"))
import open_brief as OB            # noqa: E402
import topaz_round98 as R98        # noqa: E402
import topaz_round99 as R99        # noqa: E402
import topaz_round100 as R         # noqa: E402


def kept(n=160, seed=1):
    """A made-up ladder: our chance falls a little short of what the price would need as it lengthens."""
    r = np.random.default_rng(seed)
    q = r.uniform(.05, .5, n)
    P = np.repeat((q * r.lognormal(0, .1, n))[:, None], len(R.GRID), 1)
    first = np.round(1 / q * r.lognormal(0, .25, n), 2).clip(1.3, 30)
    day = np.datetime64("2025-10-01") + r.integers(0, 240, n)
    return {"P": P, "pred": 1 / q, "ours": np.log(q), "race": np.arange(n) // 8, "date": day.astype("datetime64[D]"), "price": first,
            "ded": np.zeros(n), "q": q, "won": (r.random(n) < q).astype(float), "full": np.ones(n), "n_later": np.zeros(n),
            "path": np.repeat(first[:, None], R98.SECONDS + 1, 1).astype(np.float32), "open": P[:, 0]}


def test_the_live_stakes_are_the_live_sheets_own():
    z = kept()
    ok, got, P = R.rule(z)
    mine = R.banded(OB.KELLY * (got * P - 1) / (got - 1) / OB.UNIT, ok)
    assert np.allclose(mine, R98.stakes(z["P"], z["ded"], cap=5 * OB.UNIT))


def test_a_shape_is_scaled_to_the_same_money_with_the_cap_on():
    z = kept()
    ok, got, P = R.rule(z)
    e = np.where(ok, got * P - 1, 0)
    want = R.expected(R.banded(OB.KELLY * e / (got - 1) / OB.UNIT, ok), z)
    s = R.to_stake((np.sqrt(1 + e) - 1) / (got - 1), ok, z, want)
    assert want > 10 and R.expected(s, z) == pytest.approx(want, rel=1e-3) and s.max() <= R.TOP + 1e-9


def test_the_pull_finds_a_known_one():
    r = np.random.default_rng(0)
    p, t = r.uniform(.1, .6, 4000), r.uniform(1.5, 9, 4000)
    assert np.allclose(R.pull(p, t, .9 * p ** .8 * t ** -.2, np.ones(4000, bool)), [np.log(.9), .8, .2], atol=1e-6)


def test_growth_is_hand_checked_and_the_report_runs(tmp_path, monkeypatch, capsys):
    import pandas as pd
    z = kept(2)
    z.update(q=np.array([.5, .2]), won=np.array([1., 0.]))
    o = pd.DataFrame(dict(row=[0, 0], u=[1., 1.], lo=[2., 2.], hi=[9., 9.], place=[0, 1], race=[0, 0]))
    a = R.outcome(o, (np.array([True, True]), np.array([3., 3.])), z)
    f = 2 * OB.UNIT
    assert a["growth"] == pytest.approx(100 * (.5 * np.log(1 + 2 * f) + .5 * np.log(1 - f))) and a["most"] == 2 and a["real"] == pytest.approx(4)
    np.savez_compressed(tmp_path / R98.KEPT, **kept())
    monkeypatch.setenv("WALK_CACHE_DIR", str(tmp_path)); monkeypatch.setattr(R, "PARTS", list("1234567"))
    assert R.main("x", "t") == 0
    said = capsys.readouterr().out
    assert said.count("| live: a quarter of Kelly |") == 17 and "nan" not in said


def test_a_book_that_limits_the_win_cuts_only_the_bets_that_would_win_more():
    o = R.pd.DataFrame({"row": [0, 0, 1, 2], "u": [2.0, 1.0, 2.0, 4.0]})
    bet = (np.array([True, True, True, False]), np.array([15.0, 15.0, 6.0, 20.0]))
    c = R.limited(o, bet, {"date": np.zeros(3)}, 21.0)
    assert np.allclose(c.u, [1.0, 0.5, 2.0, 4.0]) and list(o.u) == [2.0, 1.0, 2.0, 4.0]          # 3 units at $15 would win 42; $6 wins 10; the last was not taken
