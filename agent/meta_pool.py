"""Current-meta evaluation pool: routes from the current leaderboard's top teams.

Two opponent modes:
- live: RouteAgent-wrapped tape (repairs on) — representative live play; only
  tapes that pass the robustness screen (survive vs `pass`) are used, because
  fragile tapes collapse to ~5k banks and are not representative.
- counterfactual: ReplayAgent on the recorded seed — the strict-future protocol
  (opponents do not react), usable for all tapes.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from route_lib import ReplayAgent, RouteAgent

ROUTES_DIR = pathlib.Path(__file__).parent / "routes" / "meta_routes"


def load_all():
    manifest = json.loads((ROUTES_DIR / "manifest.json").read_text())
    out = []
    for entry in manifest:
        tape = json.loads(pathlib.Path(entry["path"]).read_text())
        out.append({**entry, "tape": tape, "key": f"{entry['name']}_{entry['episode_id']}"})
    return out


def live_agent(entry, **kw):
    return RouteAgent(entry["tape"], impact=True, **kw)


def counterfactual_agent(entry):
    return ReplayAgent(entry["tape"])


def _robust_one(task):
    from screen import run_game
    entry, seed = task
    agent = live_agent(entry)
    try:
        bank, status = run_game(agent, "pass", seed)
        if status[0] == "DONE":
            return {"key": entry["key"], "bank": bank[0]}
    except Exception:  # noqa: BLE001
        pass
    return {"key": entry["key"], "bank": 0}


def robustness_screen(entries, seeds, threshold=60_000, workers=None):
    """Bank of RouteAgent(tape, repairs on) vs `pass` on the given seeds."""
    import multiprocessing as mp

    tasks = [(e, s) for e in entries for s in seeds]
    with mp.Pool(processes=workers or max(1, mp.cpu_count() - 1)) as pool:
        rows = pool.map(_robust_one, tasks)
    per = {}
    for r in rows:
        per.setdefault(r["key"], []).append(r["bank"])
    result = []
    for key, banks in per.items():
        mean = sum(banks) / len(banks)
        entry = next(e for e in entries if e["key"] == key)
        result.append({
            "name": entry["name"], "episode_id": entry["episode_id"],
            "rating": entry["rating"], "mean_bank_vs_pass": mean,
            "robust": mean >= threshold, "banks": banks,
        })
    result.sort(key=lambda r: -r["mean_bank_vs_pass"])
    return result


def live_opponents(entries, min_robust_bank=60_000, seeds=(90288225, 90289073, 90286817)):
    """Robust tapes as live opponents."""
    screen = robustness_screen(entries, seeds, threshold=min_robust_bank)
    robust_names = {r["name"] for r in screen if r["robust"]}
    return [e for e in entries if e["name"] in robust_names], screen
