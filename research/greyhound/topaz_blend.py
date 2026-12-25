"""The new blend on paper in Victoria, SA, WA and Tasmania (22 Dec 2026, founder told: "I'm building it to run on paper in
all four states next to the current models. Nothing live changes unless you say so").

Test 130: half the open model's own fit with two ratings added (gbm_rate), half a network that reads each dog's last
twelve runs in order (net_big), both fitted on the four states pooled, beat the four-state open model on races it had
never seen. This runs it as it would be bet, on its own caches and its own ledger. The live Victorian sheet and the
models already on paper are not touched, and nothing here reaches BetMatic.

  train, train_net   weekly: ours fitted on every resulted race of the four states; the races at TAB's first price built
                     by the backtest's own code (open_brief_build.race_table) with ours' out-of-sample chances (the
                     research walk, then every kept card); both halves fitted to yesterday and saved with what they need
                     to price again
  price(DIR)         after midnight, for the day: every state's card from Topaz beside the pooled history, through the
                     backtest's own base build; each runner's inputs, its ratings, its market history and its last twelve
                     runs kept as blend_DAY.pkl.gz
  proof(DIR, DAY)    a day already run, carded as the night before would have carded it (the later runs and the day's own
                     results taken out), then priced at TAB's first price: it must give the chances the backtest's table
                     gives. The paper record starts only when it does
  watch, settle      the morning: topaz_morning's own watch, prices, ledger and settling, with this model in place of the
                     other two: our chance MARGIN over what TAB's first price after its deduction needs, our fair price
                     under $15, a quarter of Kelly, at most 5 units

    python research/greyhound/topaz_blend.py MODE [DIR]     (BLEND_DAY=YYYY-MM-DD; MODEL_DIR, CARDS_DIR, MORNING_DIR,
                                                             BETWATCH_DIR, BETFAIR_DIR, ISOLYNX_DIR, RACES_DIR)

GRV's values are personal use: the cards and the models live in this repository's Actions cache only, never in a log.
Counts, sums and rates only are printed; an input's name may be.
"""
from __future__ import annotations

import gzip
import json
import os
import pickle
import re
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import open_brief as OB           # noqa: E402
import open_brief_methods as OM   # noqa: E402
import topaz_best                 # noqa: E402
import topaz_iso                  # noqa: E402

STATES = ("VIC", "SA", "WA", "TAS")                # GRV approved these four and no other
NAME = "new blend"
MARKET = "sp"                                      # how a dog's earlier runs are priced: what a live morning can know
MARGIN = 0.009                                     # its own: at 0.9 of a point it bets as often as the open model at 2
WALK = "3ad0f70be1d1e4dc"                          # ours walked on the four states (gh topaz run 50981842517)
SINCE = "2020-01"
RECENT = 35                                        # days of the backtest's table kept with the model, for the proof
AT_OPEN = ("x_lp_ours", "x_lp_tab", "x_gap", "x_tab_book", "x_n_bet")       # known only when TAB opens
IDS = ["day", "race_key", "venue", "race_no", "box", "dog_name", "race_id", "dog", "p_iso"]
RESULT = ("place", "resultTime", "resultMargin", "firstSplitTime", "pir", "startPrice", "weightInKg", "abnormalResult",
          "prizeMoney")


def model_dir() -> Path:
    return Path(os.environ.get("MODEL_DIR", "greyhound/cache/model"))


def cards_dir() -> Path:
    return Path(os.environ.get("CARDS_DIR", "greyhound/cache/cards"))


def minutes(t0: float) -> str:
    return f"{(time.monotonic() - t0) / 60:.0f} minutes in"


# ---- the two halves, scored -----------------------------------------------------------------------------------------

def score(parts: dict, t: pd.DataFrame, S: np.ndarray) -> tuple:
    """(the blend's chances, the first half's, the network's) for races in t, each race's rows together."""
    race = t.race_id.values
    g = OB.share(OM.gbm_score(parts["gbm"], t), race)
    n = OB.share(OM.net_score(parts["net"], t, S, OM.predict_np), race)
    return OB.mix([g, n], race), g, n


def with_open(t: pd.DataFrame, p_ours: np.ndarray, p_tab: np.ndarray, tab_book, n_bet) -> pd.DataFrame:
    """The inputs known only when TAB opens, as round 41's ran_field makes them."""
    t = t.copy()
    t["tab"] = p_tab
    lo, lt = np.log(np.clip(p_ours, 1e-12, None)), np.log(np.clip(p_tab, 1e-12, None))
    for c, v in zip(AT_OPEN, (lo, lt, lo - lt, tab_book, n_bet)):
        t[c] = np.asarray(v, "float32")
    return t


def load_parts() -> dict | None:
    f = model_dir() / "blend.pkl"
    return pickle.loads(f.read_bytes()) if f.exists() else None


# ---- the weekly train -----------------------------------------------------------------------------------------------

def out_of_sample(walk_dir: Path) -> int:
    """Ours' out-of-sample chances as one walk named "live": the research walk, then every kept card (a card's own
    chance was made before its race). Returns how many runners the cards add."""
    kept = model_dir() / "ours_walk.csv.gz"
    w = pd.read_csv(kept if kept.exists() else walk_dir / f"walk_{WALK}.csv.gz", dtype={"race_id": "int64", "dog": str})
    w = w[["race_id", "dog", "p_a", "p_b"]]
    w.to_csv(kept, index=False, float_format="%.9g")
    cards = [pd.read_pickle(f)["card"][["race_id", "dog", "p_iso"]] for f in sorted(cards_dir().glob("blend_*.pkl.gz"))]
    if cards:
        c = pd.concat(cards, ignore_index=True).rename(columns={"p_iso": "p_a"}).astype({"race_id": "int64", "dog": str})
        w = pd.concat([w, c.assign(p_b=c.p_a)], ignore_index=True).drop_duplicates(["race_id", "dog"])
    walk_dir.mkdir(parents=True, exist_ok=True)
    w.to_csv(walk_dir / "walk_live.csv.gz", index=False, float_format="%.9g")
    (walk_dir / "walk_live.json").write_text(json.dumps([["live", f"the research walk {WALK} and {len(cards)} kept cards"]]))
    return sum(len(c) for c in cards)


def half_year(day) -> int:
    day = pd.Timestamp(day)
    return day.year * 2 + int(day.month > 6)


def base_keeping_lead(d: str) -> tuple:
    """The backtest's base build, keeping its last early-leader model (the current half-year's). Fitted again for each
    card it moved the blend by a tenth of a point: a fit samples its inputs by their place, and the comment words are
    placed by how often they have been written, which a day's data can change."""
    import topaz_round50 as R50
    import topaz_walk as W
    real, last = W.lead_forward, {}

    def keep(X, *a):
        last["bst"], last["cols"] = W.fit_fixed(X, *a), list(X.columns)
        return last["bst"]
    W.lead_forward = lambda df, num, rel: real(df, num, rel, fit=keep)
    try:
        out = R50.base(d)
    finally:
        W.lead_forward = real
    last["bst"].save_model(str(model_dir() / "lead.txt"))
    (model_dir() / "lead.txt.json").write_text(json.dumps({"cols": last["cols"]}))
    return out


def train(d: str, label: str) -> int:
    import open_brief_build as OBB
    import open_brief_harness as HX
    import topaz_round50 as R50
    import topaz_theories as T
    import topaz_v1 as V1
    import topaz_walk as W
    from greyhound.preview import SYDNEY
    t0 = time.monotonic()
    os.environ.pop("WALK_LEAD_MODEL", None)
    mdir, walk_dir = model_dir(), Path(os.environ["WALK_CACHE_DIR"])
    mdir.mkdir(parents=True, exist_ok=True)
    print(f"# {label}: the new blend, trained\n")
    df, num, rel, note = base_keeping_lead(d)
    print(f"{note}\n\n{df.race_id.nunique():,} races to {df.date.max():%Y-%m-%d}; {minutes(t0)}", flush=True)
    runs = OBB.runs_table(df, num)
    X = T.features(df, num, rel)
    today = pd.Timestamp.now(tz=SYDNEY).normalize().tz_localize(None)
    rec = 0.5 ** ((((today - df.date).dt.days) / 365.25).values / 3.0)
    ours = W.fit_fixed(X, df.p_mkt.values.astype(float), df.race_id, rec * W.label_weight(df), W.ROUNDS_A)
    ours.save_model(str(mdir / "ours.txt"))
    late = (df.date >= df.date.max() - pd.Timedelta(days=RECENT)).values
    mine = df.loc[late, ["race_id", "dog"]].astype({"dog": str})
    mine["p_ours"] = V1.race_softmax(ours.predict(X[late], raw_score=True), df.race_id.values[late])
    cols = list(X.columns)
    del X
    print(f"ours: {W.ROUNDS_A:,} rounds on {df.race_id.nunique():,} races, {len(cols)} inputs; {minutes(t0)}", flush=True)

    print(f"ours out of sample: {out_of_sample(walk_dir):,} runners from kept cards after the research walk")
    os.environ["WALK_CACHE_USE"] = os.environ["WALK_ISO_USE"] = "live"
    real, R50.base = R50.base, lambda folder: (df, num, rel, note)          # built once, read again by the table
    try:
        t, nums, cats = OBB.race_table(d, t0)[:3]
    finally:
        R50.base = real
    t = t.sort_values(["date", "race_id"], kind="mergesort").reset_index(drop=True)
    b = OB.Brief(t, runs, {"inputs": ["x_" + c for c in nums], "cats": ["x_" + c for c in cats]})
    view, month = OB.Brief_view(b, runs), t.date.max().to_period("M") + 1   # chosen on the last three months, as a refit
    with OM.market_as(MARKET):
        rated, names = HX.with_ratings(t, view)
        gbm = OM.gbm_fit(rated, HX.Wider(view, names), month)
    print(f"the open model's way with the ratings: {gbm['rounds']:,} rounds, {len(gbm['cols'])} inputs; {minutes(t0)}, "
          f"{peak():.1f}GB at most")
    parts = {"gbm": gbm, "market": MARKET, "margin": MARGIN, "settings": HX.KEEP["settings"], "ours_cols": cols,
             "inputs": b.meta["inputs"], "cats": b.meta["cats"], "rating_names": names,
             "races": int(t.race_id[t.full.values.astype(bool)].nunique()), "last_day": f"{df.date.max():%Y-%m-%d}",
             "lead_half": half_year(df.date.max())}
    pd.to_pickle({"parts": parts, "t": rated, "runs": runs, "mine": mine, "month": month}, walk_dir / "half.pkl")
    return 0


def train_net(label: str) -> int:
    """The network half, in a process of its own as the backtest fits it: after the first half's build the machine had
    no memory left for it (gh topaz blend run 51061212940 was shut down there)."""
    from greyhound.preview import SYDNEY
    t0, half = time.monotonic(), Path(os.environ["WALK_CACHE_DIR"]) / "half.pkl"
    h = pd.read_pickle(half)
    half.unlink()
    parts, t, runs, mine, month = (h.pop(k) for k in ("parts", "t", "runs", "mine", "month"))
    print(f"\n# {label}: the network half\n")
    view = OB.Brief_view(OB.Brief(t, runs, {k: parts[k] for k in ("inputs", "cats")}), runs)
    with OM.market_as(parts["market"]):
        bank = OM.run_tokens(runs)
        S = OM.sequences(t.assign(track_now=t.x_track.values), bank, OM.NET_BIG["last"])
        net = OM.net_fit(t, view, month, bank, S, **OM.NET_BIG)
    net["params"] = [plain_arrays(p) for p in net["params"]]
    parts.update(net=net, trained=pd.Timestamp.now(tz=SYDNEY).isoformat(timespec="minutes"))
    save_recent(parts, t, S, mine)
    (model_dir() / "blend.pkl").write_bytes(pickle.dumps(parts))            # last: a model on file is a whole one
    print(f"\nboth halves fitted on {parts['races']:,} races with a BSP, runs to {parts['last_day']}; saved "
          f"({(model_dir() / 'blend.pkl').stat().st_size / 1e6:.0f}MB); {minutes(t0)}, {peak():.1f}GB at most")
    return 0


def peak() -> float:
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6


def plain_arrays(p):
    """A network's parts as numpy arrays (jax's own cannot be read without jax)."""
    if isinstance(p, dict):
        return {k: plain_arrays(v) for k, v in p.items()}
    return [plain_arrays(v) for v in p] if isinstance(p, list) else np.asarray(p, "float32")


def save_recent(parts: dict, t: pd.DataFrame, S: np.ndarray, mine: pd.DataFrame) -> None:
    """The backtest's table for the last RECENT days, scored by the parts just fitted with ours' new chance in place of
    the walk's: what the proof reads the card path against."""
    m = (t.date >= t.date.max() - pd.Timedelta(days=RECENT)).values
    r = t[m].reset_index(drop=True).merge(mine, on=["race_id", "dog"], how="left")
    r["p_ours"] = r.p_ours / r.groupby("race_id").p_ours.transform("sum")
    r = with_open(r, r.p_ours.values, r.tab.values, r.x_tab_book.values, r.x_n_bet.values)
    r["p_new"], r["p_gbm"], r["p_net"] = score(parts, r, S[m])
    pd.to_pickle({"t": r, "S": S[m]}, model_dir() / "recent.pkl.gz")


# ---- the card, the night before -------------------------------------------------------------------------------------

def fetch(day: str) -> tuple:
    """(each state's run rows for the day, Victoria's race records), from Topaz, by the nightly card's own code."""
    import topaz_price_upcoming as U
    from greyhound.topaz import TopazClient
    client = TopazClient(max_per_minute=float(os.environ.get("TOPAZ_PER_MINUTE", "72") or 72))
    rows, races, gone, old = {}, [], [], os.environ.get("PRICE_STATE")
    try:
        for st in STATES:
            os.environ["PRICE_STATE"] = st
            got, rec, names = U.fetch_day(client, day)
            first_prize(got, rec)
            print(f"{st}: {len(rec)} races, {len(got)} runners; {names['other_states']} other states' races and "
                  f"{names['copies']} second copies left off; {names['reserves_in']} reserves in a scratched dog's box, "
                  f"{len(names['scratched'])} dogs already scratched")
            gone += names["scratched"]
            rows[st] = got
            races = rec if st == "VIC" else races
    finally:
        os.environ.pop("PRICE_STATE", None) if old is None else os.environ.update(PRICE_STATE=old)
    topaz_iso.keep_scratched(cards_dir(), day, gone)
    return rows, races


def first_prize(rows: list, records: list) -> None:
    """The race's first prize on its runners before the race. The runs carry prize money only once it is won (the input
    is the most any runner won, so the first prize); the race record has it from the start as prizeMoney1."""
    prize = {str(r.get("raceId")): float(r["prizeMoney1"]) for r in records
             if isinstance(r, dict) and re.fullmatch(r"\d+(\.\d+)?", str(r.get("prizeMoney1")))}
    for r in rows:
        if r.get("prizeMoney") in (None, ""):
            r["prizeMoney"] = prize.get(str(r.get("raceId")))


def stage(cache: Path, day: str, rows: dict, races: list, past: bool = False) -> Path:
    """A folder with the pooled history and the day's rows. past: a day already run, so the history stops the day before."""
    import topaz_price_upcoming as U
    tmp = Path(tempfile.mkdtemp(prefix="blend_"))
    for f in U.history_files(cache, SINCE):
        month = re.search(r"_(\d{4}-\d{2})\.json\.gz$", f.name)
        if past and month and month.group(1) > day[:7]:
            continue
        if past and month and month.group(1) == day[:7]:
            write(tmp / f.name, [r for r in read(f) if str(r.get("meetingDate") or r.get("date") or "")[:10] < day])
        else:
            (tmp / f.name).symlink_to(f.resolve())
    for st, r in rows.items():
        if r:
            write(tmp / f"runs_{st}_upcoming.json.gz", r)
    if races:                                       # GRV's tips are Victoria's alone, in the history as on the card
        write(tmp / "races_VIC_upcoming.json.gz", races)
    return tmp


def read(f: Path) -> list:
    with gzip.open(f, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def write(f: Path, rows: list) -> None:
    with gzip.open(f, "wt", encoding="utf-8") as fh:
        json.dump(rows, fh)


def night_before(cache: Path, day: str, records=None) -> tuple:
    """A past day's rows as the night before had them: no scratching, no result, no weight, no starting price; the first
    prize from records (each state's race records, state -> list), or from Victoria's saved ones."""
    rows, races = {}, []
    for st in STATES:
        f = cache / f"runs_{st}_{day[:7]}.json.gz"
        got = [r for r in (read(f) if f.exists() else []) if str(r.get("meetingDate") or "")[:10] == day and not r.get("scratched")]
        rows[st] = [{**r, **{k: None for k in RESULT if k in r}} for r in got]
    f = cache / f"races_VIC_{day[:7]}.json.gz"
    if f.exists():
        races = [r for r in read(f) if str(r.get("meetingDate") or r.get("raceDate") or r.get("date") or "")[:10] == day]
    for st in STATES:
        first_prize(rows[st], (records or {}).get(st) or (races if st == "VIC" else []))
    return rows, races


def race_records(day: str) -> dict:
    from greyhound.topaz import TopazClient
    client = TopazClient(max_per_minute=float(os.environ.get("TOPAZ_PER_MINUTE", "72") or 72))
    return {st: client.races(st, day, day) or [] for st in STATES}


def base_with_card(d: Path, day: str, lead_half: int | None = None) -> tuple:
    """The backtest's base build over the staged folder, the day's unresulted races kept (and no other day's: a meeting
    abandoned in the past is no part of the backtest). lead_half: the half-year the train's saved early-leader model is
    for; a day in another one fits its own, as the backtest does."""
    import topaz_round50 as R50
    import topaz_v1 as V1
    import topaz_walk as W
    full, v1 = W.build_full, V1.build

    def only_the_day(folder, keep_unresulted=False):
        df = v1(folder, keep_unresulted=True)
        blank = df.finish.isna().groupby(df.race_id.values).transform("all").values
        return df[~(blank & (df.date != pd.Timestamp(day)).values)].reset_index(drop=True)
    old = {k: os.environ.get(k) for k in ("CARD_NO_PRICE", "RACES_DIR", "WALK_TO", "WALK_LEAD_MODEL")}
    os.environ.update(CARD_NO_PRICE="yes", RACES_DIR=str(d))
    for k in ("WALK_TO", "WALK_LEAD_MODEL"):
        os.environ.pop(k, None)
    if lead_half == half_year(day):
        os.environ["WALK_LEAD_MODEL"] = str(model_dir() / "lead.txt")
    W.build_full, V1.build = (lambda folder, **k: full(folder, keep_unresulted=True)), only_the_day
    try:
        return R50.base(str(d))
    finally:
        W.build_full, V1.build = full, v1
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.update({k: v})


def market_history(df: pd.DataFrame, keys: pd.DataFrame, bdir: str) -> pd.DataFrame:
    """TAB's own moves on each dog's earlier runs (round 65), for the card's runners (keys: dog, date), over the races
    the backtest's table is made of."""
    import topaz_round33 as R33
    import topaz_round50 as R50
    import topaz_round65 as R65
    d = df[(df.date >= R50.BW_FROM).values & (df.date < keys.date.max()).values]
    d = d.assign(p_x=1 / d.groupby("race_id").dog.transform("size"))
    x = R33.at_time(d, R33.load(bdir, times=(0,)), 0)
    ok = pd.Series((x.price > 1).values).groupby(x.race_id.values).transform("all").values & x.is_ran.astype(bool).values
    R = x[ok].sort_values("race_id", kind="mergesort").reset_index(drop=True)
    run = R65.run_market(R, R65.tab_and_books(bdir), np.full(len(R), np.nan))
    both = pd.concat([R[["dog", "date"]], keys[["dog", "date"]]], ignore_index=True)
    return R65.dog_history(both, run.reindex(range(len(both)))).iloc[len(R):].reset_index(drop=True)


def make_card(d: Path, day: str, parts: dict) -> dict:
    """The day's runners with every input known before TAB opens, ours' chance and each dog's last runs."""
    import lightgbm as lgb
    import open_brief_build as OBB
    import open_brief_harness as HX
    import topaz_theories as T
    import topaz_v1 as V1
    from topaz_price_upcoming import txt
    df, num, rel, note = base_with_card(d, day, parts.get("lead_half"))
    print(note, flush=True)
    now = (df.date == pd.Timestamp(day)).values
    t = df[now].reset_index(drop=True)
    if t.empty:
        return {"day": day, "card": pd.DataFrame(columns=IDS), "S": np.zeros((0, 0, 0), "float32")}
    X = T.features(t, num, rel)
    ours = lgb.Booster(model_file=str(model_dir() / "ours.txt"))
    card = pd.DataFrame({"day": day, "venue": [txt(a) or txt(b) for a, b in zip(t.get("track_name", t.track), t.track)],
                         "race_no": [txt(v) for v in t.get("race_number", pd.Series("", index=t.index))],
                         "box": [txt(v) for v in t.box], "dog_name": [txt(v) for v in t.dog_name],
                         "race_id": t.race_id.astype("int64").values, "dog": t.dog.astype(str).values, "date": t.date.values,
                         "p_iso": V1.race_softmax(ours.predict(topaz_iso.align(X, parts["ours_cols"]), raw_score=True),
                                                  t.race_id.values)})
    card["race_key"] = [f"{day}|{v}|{r}" for v, r in zip(card.venue, card.race_no)]
    names = [c for c in parts["inputs"] if c not in AT_OPEN and not c.startswith("x_mh_")]
    card = pd.concat([card, OBB.f32(X.reindex(columns=[c[2:] for c in names]), [c[2:] for c in names]).add_prefix("x_"),
                      pd.DataFrame({c: X[c[2:]].astype(str).values for c in parts["cats"]})], axis=1)
    mh = market_history(df, card[["dog", "date"]], os.environ["BETWATCH_DIR"]).add_prefix("x_")
    card = pd.concat([card, mh[[c for c in parts["inputs"] if c.startswith("x_mh_")]].astype("float32")], axis=1)
    runs = OBB.runs_table(df, num)
    with OM.market_as(parts["market"]):
        HX.KEEP.clear()
        rates, _ = HX.rating_inputs(runs, parts["settings"])
        card = card.merge(rates[["race_id", "dog", *parts["rating_names"]]], on=["race_id", "dog"], how="left")
        S = OM.sequences(card.assign(track_now=card.x_track.values), OM.run_tokens(runs), parts["net"]["last"])
    card["_row"] = np.arange(len(card))
    return {"day": day, "card": card.drop(columns="date"), "S": S, "trained": parts["trained"]}


def blanks(card: pd.DataFrame, recent: pd.DataFrame, parts: dict) -> str:
    """The inputs blank on the card far more often than in the backtest's last weeks, by name: a feed that changed."""
    names = [c for c in parts["inputs"] + parts["rating_names"] if c not in AT_OPEN]
    gap = (card[names].isna().mean() - recent[names].isna().mean()).sort_values(ascending=False)
    gap = gap[gap > 0.25]
    return (f"{len(gap)} of {len(names)} inputs are blank far more often than in the backtest"
            + (": " + ", ".join(f"{c[2:]} ({v:+.0%})" for c, v in gap.head(12).items()) if len(gap) else ""))


def price(d: str, label: str, day: str) -> int:
    parts, t0 = load_parts(), time.monotonic()
    print(f"# {label}: the new blend's card for {day}\n")
    if parts is None:
        print("No trained model (blend.pkl in MODEL_DIR): run mode=train first")
        return 1
    rows, races = fetch(day)
    if not any(rows.values()):
        print(f"No races in any of the four states on {day}: no card")
        return 0
    c = make_card(stage(Path(d), day, rows, races), day, parts)
    cards_dir().mkdir(parents=True, exist_ok=True)
    pd.to_pickle(c, cards_dir() / f"blend_{day}.pkl.gz")
    k = c["card"]
    print(f"\ncard kept (Actions cache only): {k.race_id.nunique()} races, {len(k)} runners at {k.venue.nunique()} tracks; "
          f"{(c['S'][..., -1] == 1).any(axis=1).mean() if len(k) else 0:.0%} have an earlier run; model trained "
          f"{parts['trained']}; {minutes(t0)}")
    f = model_dir() / "recent.pkl.gz"
    if len(k) and f.exists():
        print(blanks(k, pd.read_pickle(f)["t"], parts))
    return 0


# ---- when TAB opens -------------------------------------------------------------------------------------------------

def at_open(facts: pd.DataFrame, c: dict, parts: dict) -> pd.DataFrame:
    """The races of the facts (TAB's field at its first price) whose every dog is on the card, reserves taken out as the
    current models take them (topaz_iso): p_best the blend's chance, its bets at its own margin and their quarter Kelly."""
    x = topaz_iso.at_open(facts, c["card"], None, None)
    if x.empty:
        return x
    x = x.sort_values("bw_race", kind="mergesort", key=lambda s: s.astype(str)).reset_index(drop=True)
    x = x[(x.groupby("bw_race").bw_race.transform("size") <= OM.MAX_DOGS).values].reset_index(drop=True)
    x["race_id"] = x.bw_race
    x = with_open(x, x.p_i_open.values, x.p_tab_open.values, x.tab_book.values, x.n_bet.values)
    x["p_best"], x["p_gbm"], x["p_net"] = score(parts, x, c["S"][x._row.values.astype(int)])
    paid = topaz_iso.paid_price(x)                  # after the deduction for the reserves in TAB's market
    x["best_bet"] = topaz_best.bets(x.p_best.values, paid, parts["margin"])
    x["best_kelly"] = topaz_best.kelly(x.p_best.values, paid)
    return x


def morning(label: str, day: str, watch_today: bool) -> int:
    import topaz_morning as M
    parts = load_parts()
    print(f"# {label}: the new blend at TAB's first price, {day}, paper only\n")
    f = cards_dir() / f"blend_{day}.pkl.gz"
    if watch_today and (parts is None or not f.exists()):
        print(f"No {'trained model' if parts is None else f'card for {day}'}: the earlier days are settled, {day} is not watched")
        watch_today = False
    c = pd.read_pickle(f) if watch_today else {"card": pd.DataFrame(columns=IDS)}
    if watch_today:
        print(f"Card: {c['card'].race_id.nunique()} races, {len(c['card'])} runners; model trained {parts['trained']}, "
              f"margin {100 * parts['margin']:.1f} points")

    def pricer(facts, races, now) -> tuple:
        x = at_open(facts, c, parts)
        return x, M.best_detect(x, races, now, day, NAME, parts["margin"]) if len(x) else []
    return M.run_watch(day, c["card"], None, None, watch_today, pricer)


# ---- the proof ------------------------------------------------------------------------------------------------------

def apart(a: np.ndarray, b: np.ndarray) -> str:
    d = np.abs(np.asarray(a, float) - np.asarray(b, float))
    return f"{d.mean() * 100:.3f} points apart on average, {np.quantile(d, 0.99) * 100:.2f} at the 99th percentile, {d.max() * 100:.2f} at most"


def proof(d: str, label: str, day: str) -> int:
    """The card path against the backtest's table on a day already run: same races, same dogs, same chances. When the
    day's own card was kept (it was priced live), that card too: what the feed gave the night before, against the table."""
    import topaz_track as TR
    parts, t0 = load_parts(), time.monotonic()
    print(f"# {label}: the card path against the backtest's table, {day}\n")
    rec = pd.read_pickle(model_dir() / "recent.pkl.gz")
    pat = os.environ.get("BETWATCH_GLOB", "betwatch_AU_G_*.json.gz").replace("*", day[:7])
    with gzip.open(Path(os.environ["BETWATCH_DIR"]) / pat, "rt", encoding="utf-8") as fh:
        facts = TR.open_field([x for x in json.load(fh)["races"] if x.get("date") == day and x.get("location") in STATES])
    rows, races = night_before(Path(d), day, race_records(day))
    ok = compare(rec, day, make_card(stage(Path(d), day, rows, races, past=True), day, parts), facts, parts)
    kept = cards_dir() / f"blend_{day}.pkl.gz"
    if kept.exists():
        print(f"\n## The card priced live for {day}\n")
        compare(rec, day, pd.read_pickle(kept), facts, parts)
    print(f"\n{'THE CARD PATH MATCHES' if ok else 'THE CARD PATH DOES NOT MATCH'}; {minutes(t0)}")
    return 0 if ok else 1


def compare(rec: dict, day: str, c: dict, facts: pd.DataFrame, parts: dict) -> bool:
    """One card priced at TAB's first price by the saved model, against the backtest's rows for the day."""
    r = rec["t"].assign(_s=np.arange(len(rec["t"])))
    r = r[(r.date == pd.Timestamp(day)).values]
    x = at_open(facts, c, parts)
    print(f"\nthe backtest's table: {r.race_id.nunique()} races, {int((r.n_later == 0).groupby(r.race_id.values).all().sum())} "
          f"with nothing scratched after TAB opened; the card: {c['card'].race_id.nunique()} races; priced at TAB's open: "
          f"{x.bw_race.nunique() if len(x) else 0}")
    if x.empty:
        print("NOTHING PRICED")
        return False
    # the card's own race id was replaced by Betwatch's when it was priced; its row number still names the runner
    x["race_id"] = c["card"].race_id.values[x._row.values.astype(int)]
    m = r.merge(x, on=["race_id", "dog"], suffixes=("", "_card"))
    whole = m.groupby("race_id").dog.transform("size").values == m.race_id.map(r.groupby("race_id").size()).values
    m = m[whole & (m.n_later == 0).values]
    print(f"compared: {m.race_id.nunique()} races, {len(m)} runners")
    if m.empty:
        print("NO RACE ON BOTH")
        return False
    print(f"- ours: {apart(m.p_ours, m.p_i_open)}\n- the first half: {apart(m.p_gbm, m.p_gbm_card)}\n- the network: "
          f"{apart(m.p_net, m.p_net_card)}\n- **the blend: {apart(m.p_new, m.p_best)}**")
    bet = topaz_best.bets(m.p_new.values, 1 + (m.price.values - 1) * (1 - m.ded.fillna(0).values), parts["margin"])
    print(f"- bets: {int(bet.sum())} by the table, {int(m.best_bet.sum())} by the card, "
          f"{int((bet & m.best_bet.values.astype(bool)).sum())} the same")
    names = [n for n in parts["inputs"] + parts["rating_names"] if n not in ("x_lp_ours", "x_gap")]
    off = {}
    for n in names:
        a, b = m[n].astype(float).values, m[n + "_card"].astype(float).values
        col = rec["t"][n].astype(float).values
        sd = np.nanstd(col) if np.isfinite(col).any() else 1.0
        off[n] = float(np.mean((np.isnan(a) != np.isnan(b)) | (np.abs(a - b) > 0.01 * (sd or 1.0))))
    off.update({n: float((m[n] != m[n + "_card"]).mean()) for n in parts["cats"]})
    worst = pd.Series(off).sort_values(ascending=False)
    print(f"- inputs: {int((worst == 0).sum())} of {len(worst)} the same on every runner"
          + ("; the rest, by the share of runners they differ on: " + ", ".join(f"{k[2:]} {v:.0%}" for k, v in worst[worst > 0].head(40).items())
             if (worst > 0).any() else ""))
    A, B = rec["S"][m._s.values.astype(int)], c["S"][m._row.values.astype(int)]
    same = np.isclose(A, B, atol=1e-3, equal_nan=True).all(axis=(1, 2))
    print(f"- the last twelve runs: the same on {same.mean():.1%} of runners")
    return float(np.abs(m.p_new - m.p_best).mean()) < 0.001 and m.race_id.nunique() >= 0.8 * r[r.n_later == 0].race_id.nunique()


def main(argv: list) -> int:
    from topaz_morning import MEL
    mode, d = argv[0], argv[1] if len(argv) > 1 else "greyhound/cache/topaz"
    now = pd.Timestamp.now(tz=MEL)
    day = os.environ.get("BLEND_DAY", "").strip()
    if mode == "train":
        return train(d, "topaz blend")
    if mode == "train_net":                         # straight after, in its own process
        return train_net("topaz blend")
    if mode == "price":                             # after midnight the day is today; in the evening, tomorrow
        return price(d, "topaz blend", day or (now if now.hour < 12 else now + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    if mode == "proof":
        return max(proof(d, "topaz blend", x) for x in day.split(","))
    if mode in ("watch", "settle"):
        return morning("topaz blend", day or now.strftime("%Y-%m-%d"), mode == "watch")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
