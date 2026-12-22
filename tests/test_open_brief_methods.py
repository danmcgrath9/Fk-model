"""The open brief's methods on made-up races whose answer is known."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "greyhound"))
import open_brief as OB          # noqa: E402

pytest.importorskip("jax")
pytest.importorskip("optax")
import open_brief_methods as OM  # noqa: E402


def world(races=2600, dogs=6, seed=0):
    """TAB's book misses one input: the truth is TAB's log chance + 0.8 a."""
    rng = np.random.default_rng(seed)
    day = pd.to_datetime("2024-06-01") + pd.to_timedelta(np.sort(rng.integers(0, 330, races)), unit="D")
    lt, a = rng.normal(0, 0.7, (races, dogs)), rng.normal(size=(races, dogs))
    tab, q = np.exp(lt), np.exp(lt + 0.8 * a)
    tab, q = tab / tab.sum(1, keepdims=True), q / q.sum(1, keepdims=True)
    won = np.array([rng.multinomial(1, r) for r in q])
    n = races * dogs
    t = pd.DataFrame({"race_id": np.repeat(np.arange(races), dogs), "dog": [str(i % 900) for i in range(n)],
                      "date": np.repeat(day.values, dogs), "won": won.ravel(), "q": q.ravel(), "full": True,
                      "tab": tab.ravel(), "p_book": tab.ravel(), "p_open": tab.ravel(), "price": 0.85 / tab.ravel(),
                      "ded": 0.0, "n_later": 0, "x_a": a.ravel().astype("float32"),
                      "x_noise": rng.normal(size=n).astype("float32"), "x_track": rng.choice(["P", "Q"], n)})
    t.loc[rng.random(n) < 0.1, "x_noise"] = np.nan
    return t


def test_the_network_finds_what_tab_misses():
    b = OB.Brief(world(), None, {"inputs": ["x_a", "x_noise"], "cats": ["x_track"]})
    p = OB.walk(lambda *a: OM.net(*a, fits=1, epochs=12), b, say=lambda s: None)
    m = np.isfinite(p)
    s = OB.score(b.t, p, b.t.p_open.values, "2025-01-01", None)
    assert m.sum() > 1000 and s["closed"] > 0.8 and s["ll_gain"] > 0


def runs():
    d = pd.to_datetime(["2025-01-01", "2025-01-08", "2025-01-15", "2025-01-15", "2025-01-22"])
    return pd.DataFrame({"race_id": [1, 2, 3, 4, 5], "date": d, "dog": ["A", "A", "A", "B", "A"],
                         "track": ["P", "Q", "P", "P", "P"], "distance": 400.0, "box": [1, 2, 3, 4, 5],
                         "h_finish": [1, 2, 3, 1, 4], "h_won": [1, 0, 0, 1, 0], "h_margin": [0, 1, 2, 0, 3],
                         "h_time": 23.0, "h_split": 5.0, "h_p_sp": 0.2, "h_p_mkt": 0.2, "field": 8.0})


def test_a_dogs_runs_are_read_newest_first_and_only_from_earlier_days():
    bank = OM.run_tokens(runs())
    box = bank[3].index("box")
    t = pd.DataFrame({"dog": ["A", "A", "B", "Z"], "track_now": ["P"] * 4,
                      "date": pd.to_datetime(["2025-01-15", "2025-02-01", "2025-01-15", "2025-02-01"])})
    s = OM.sequences(t, bank)
    boxes = np.round(s[..., box] * 3 + 4.5)
    assert boxes[0, :2].tolist() == [2, 1] and s[0, 2:, -1].tolist() != [1.0] * 8       # the run that day is not read
    assert boxes[1, :4].tolist() == [5, 3, 2, 1]
    assert np.isnan(s[2]).all() and np.isnan(s[3]).all()                                # B's only run is that day; Z never ran
    assert s[0, 0, -3] == pytest.approx(7 / 365.25) and s[0, 0, -2] == 0 and s[0, 1, -2] == 1


def test_the_network_first_taught_on_every_run_still_finds_it():
    t = world(races=1500)
    r = pd.DataFrame({"race_id": t.race_id + 10 ** 6, "date": t.date - pd.Timedelta(days=365), "dog": t.dog,
                      "track": t.x_track, "distance": 400.0, "box": 1.0, "field": 6.0, "a": t.x_a, "h_finish": 1.0,
                      "h_won": t.won.astype(float), "h_margin": 0.0, "h_time": 23.0, "h_split": 5.0, "h_p_sp": t.q,
                      "h_p_mkt": t.q})
    b = OB.Brief(t, r, {"inputs": ["x_a", "x_noise"], "cats": ["x_track"]})
    p = OB.walk(lambda *a: OM.net(*a, seq=True, pre=True, fits=1, epochs=8), b, say=lambda s: None)
    assert OB.score(b.t, p, b.t.p_open.values, "2025-01-01", None)["closed"] > 0.6


def test_a_wider_net_with_the_winner_in_its_label_and_an_input_left_out():
    t = world(races=1200)
    t["x_lp_ours"] = t.x_noise
    r = pd.DataFrame({"race_id": t.race_id + 10 ** 6, "date": t.date - pd.Timedelta(days=365), "dog": t.dog,
                      "track": t.x_track, "distance": 400.0, "box": 1.0, "field": 6.0, "a": t.x_a, "h_finish": 1.0,
                      "h_won": t.won.astype(float), "h_margin": 0.0, "h_time": 23.0, "h_split": 5.0, "h_p_sp": t.q,
                      "h_p_mkt": t.q})
    b = OB.Brief(t, r, {"inputs": ["x_a", "x_lp_ours"], "cats": ["x_track"]})
    p = OB.walk(lambda *a: OM.net(*a, seq=True, pre=True, fits=1, epochs=6, width=48, seq_width=16, last=4, taught=3,
                                  won=0.2, without=OM.OURS), b, say=lambda s: None)
    assert OB.score(b.t, p, b.t.p_open.values, "2025-01-01", None)["closed"] > 0.4
