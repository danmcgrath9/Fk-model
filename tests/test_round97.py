"""Round 97: what each step down in the edge adds, on its own."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "greyhound"))
import topaz_round97 as R   # noqa: E402


def test_the_steps_add_up_to_the_whole():
    # $4.00 needs 25%: our chances are 3.5, 1.2 and 0.3 points over it, and 1 point under
    pm = np.array([0.285, 0.262, 0.253, 0.24])
    t = pd.DataFrame({"price": 4.0, "ded": 0.0, "won": [1, 0, 0, 0], "date": pd.Timestamp("2025-03-01")}, index=range(4))
    tq = t.assign(p_bsp=[0.28, 0.26, 0.25, 0.25])
    paid = np.full(4, 4.0)
    u = np.where(pm > 0.25, (4 * pm - 1) / 3, 0.0)
    got = {round(mg, 3): (s, o) for mg, s, o in R.rows(t, tq, pm, paid, u, np.ones(4, bool))}
    assert got[0.0][0]["n"] == 3 and got[0.03][0]["n"] == 1 and got[0.01][0]["n"] == 2
    assert got[0.0][1]["n"] == 1 and got[0.01][1]["n"] == 1            # any edge adds the 0.3; 1 point adds the 1.2
    assert sum(o["units"] for _, o in got.values() if o["n"]) + got[0.03][0]["units"] == pytest.approx(got[0.0][0]["units"])
    assert got[0.01][1]["units"] == pytest.approx(u[1] * (4 * 0.26 - 1))
