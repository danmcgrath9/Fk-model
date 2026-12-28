import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "greyhound"))
import open_brief as OB            # noqa: E402
import stake_check as C            # noqa: E402


def table(n=3000):
    r = np.random.default_rng(3)
    q = r.uniform(.08, .5, n)
    return pd.DataFrame(dict(date=np.datetime64("2025-03-01") + np.sort(r.integers(0, 500, n)).astype("timedelta64[D]"), race_id=np.arange(n), state=r.choice(["VIC", "SA", "WA", "TAS"], n),
                             price=1 / q * r.lognormal(.05, .2, n), ded=0.0, p_open=q * r.lognormal(0, .08, n), q=q, won=(r.random(n) < q).astype(int), full=1))


def test_the_live_shape_is_the_live_stake():
    t = table(); m, paid, e = C.edges(t)
    b, p2, u = OB.bets(t, t.p_open.values)
    mine = np.clip(C.shapes((0, 1))[C.LIVE](paid, e) * OB.KELLY / OB.UNIT, 0, OB.CAP / OB.UNIT)
    assert (m == b).all() and np.allclose(mine[m], u[m]) and np.allclose(paid, p2)


def test_the_scale_and_the_line():
    k = np.array([1., 2., 30.])
    assert np.clip(k * C.scale(k, 8), 0, C.TOP).sum() == pytest.approx(8)
    paid, e = np.array([2., 3., 5., 9.]), np.array([.1, .2, .3, .5])
    assert np.allclose(C.line_of(paid, e, (1 + (-.02 + 1.2 * e)) / paid), (-.02, 1.2))


def test_it_runs_on_the_search_table_alone(tmp_path, monkeypatch, capsys):
    d = tmp_path / "search"; d.mkdir()
    t = table(); t.to_pickle(d / "races.pkl.gz"); (d / "meta.json").write_text(json.dumps({"inputs": [], "cats": []}))
    monkeypatch.setattr(OB, "OUT", tmp_path)
    assert C.main() == 0
    said = capsys.readouterr().out
    assert said.count("| live: a quarter of Kelly |") == 7 and "nan" not in said
    t.assign(date=pd.Timestamp("2026-09-02")).to_pickle(d / "races.pkl.gz")
    with pytest.raises(RuntimeError):
        C.main()
