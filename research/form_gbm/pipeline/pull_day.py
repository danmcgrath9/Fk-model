"""Pull one race day's meetings again, one fk-daily-pull run per track (key live, force yes), waiting for each.

    python3.13 pull_day.py 2026-12-08 "Stony Creek" ["Other Track" ...]

The 5:14am results routine uses it before meeting_results.py. It replaces the scratch-folder copies (pull25.py, pull30.py)
that were edited by hand for each day and lived only in the scratch folder (9 Dec 2026 routine audit, P10)."""
import datetime as dt
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import price_run  # noqa: E402

WF = "/actions/workflows/fk-daily-pull.yml"


def pull(date: str, track: str) -> str:
    t0 = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=5)
    start = time.time()
    price_run.gh(f"{WF}/dispatches", {"ref": "main", "inputs": {"key": "live", "date": date, "track": track, "force": "yes"}})
    run = None
    while run is None:          # this dispatch's run: the first one created after it, not simply the newest
        time.sleep(10)
        for x in price_run.gh(f"{WF}/runs?per_page=5")["workflow_runs"]:
            if dt.datetime.fromisoformat(x["created_at"].replace("Z", "+00:00")) >= t0:
                run = x["id"]
    while True:
        r = price_run.gh(f"/actions/runs/{run}")
        if r["status"] == "completed":
            break
        time.sleep(15)
    print(track, run, r["conclusion"], f"{time.time() - start:.0f}s", flush=True)
    return r["conclusion"]


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    date, tracks = sys.argv[1], sys.argv[2:]
    dt.date.fromisoformat(date)
    bad = [t for t in tracks if pull(date, t) != "success"]
    if bad:
        print("FAILED:", ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
