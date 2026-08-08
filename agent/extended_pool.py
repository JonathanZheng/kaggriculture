"""Extended evaluation pool: notebook opponents (live) + current-meta tapes
(counterfactual, on their recorded seeds) + a runner for OUR agent.

The pool is the shared benchmark for every improvement (baselines, C/D hazard
preemption, E tuning, F day-plan): always run as a FILE (mp.Pool spawn).

Opponent modes:
- live: decoded notebook agent modules from opponents/*_main.py. Played on
  round seeds, both seats (they react).
- cf: ReplayAgent of a meta tape played on its RECORDED seed (strict-future
  protocol — opponent does not react). Our agent plays both seats.

Our-agent spec:
- {"type": "main"}            -> shipped agent/main.py's agent()
- {"type": "route", "tape": T, "config": {...}} -> RouteAgent(T, **config)
"""
import argparse
import importlib.util
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from meta_pool import load_all
from route_lib import ReplayAgent, RouteAgent

AGENT_DIR = pathlib.Path(__file__).parent
PULLED_DIR = pathlib.Path("kaggriculture-data/episodes/pulled")
ROUND_SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
               90274697, 90273999, 90267571, 90265401]


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _recorded_seed(episode_id):
    f = PULLED_DIR / f"{episode_id}.json"
    if not f.exists():
        raise FileNotFoundError(f"no pulled replay for {episode_id} "
                                "(rerun pull_top_replays.py)")
    return json.loads(f.read_text()).get("info", {}).get("seed")


def live_descriptors():
    out = []
    for p in sorted((AGENT_DIR / "opponents").glob("*_main.py")):
        name = p.name.replace("_main.py", "")
        mod = load_module(p, f"opp_{name}")
        if not callable(getattr(mod, "agent", None)):
            print(f"WARN: {name} has no agent() callable — skipping")
            continue
        out.append({"name": f"live:{name}", "mode": "live", "seed": None, "path": str(p)})
    return out


def cf_descriptors():
    out = []
    for e in load_all():
        seed = _recorded_seed(e["episode_id"])
        out.append({
            "name": f"cf:{e['name']}_{e['episode_id']}",
            "mode": "cf", "seed": seed,
            "tape": e["tape"],
            "rating": e["rating"],
        })
    return out


def meta_live_descriptors(screen_path=None, min_bank=60_000):
    """Robust current-meta tapes as LIVE opponents (RouteAgent + repairs, on
    round seeds). Dedupes identical tapes so the copy-meta doesn't overweight."""
    screen_file = screen_path or (AGENT_DIR / "routes" / "meta_screen.json")
    if not screen_file.exists():
        print("WARN: meta_screen.json missing — run screen_meta.py first")
        return []
    screen = {r["name"]: r for r in json.loads(screen_file.read_text())}
    by_tape = {}
    for e in load_all():
        row = screen.get(e["name"])
        if row is None or not row["robust"]:
            continue
        key = json.dumps(e["tape"])
        if key not in by_tape:
            by_tape[key] = e
    out = []
    for e in by_tape.values():
        out.append({
            "name": f"meta:{e['name']}_{e['episode_id']}",
            "mode": "live-meta", "seed": None, "tape": e["tape"],
            "rating": e["rating"],
        })
    return out


def all_descriptors(include_cf=True, include_meta_live=True):
    return (live_descriptors()
            + (meta_live_descriptors() if include_meta_live else [])
            + (cf_descriptors() if include_cf else []))


def _build_ours(spec):
    t = spec["type"]
    if t == "main":
        mod = load_module(AGENT_DIR / "main.py", "ours_main")
        return mod.agent
    if t == "module":
        mod = load_module(spec["path"], "ours_" + pathlib.Path(spec["path"]).stem)
        return mod.agent
    if t == "route":
        config = dict(spec.get("config", {}))
        if config.get("preempt") and config.get("hazard") is None:
            config["hazard"] = json.loads((AGENT_DIR / "routes" / "gold_hazard.json").read_text())
        return RouteAgent(spec["tape"], impact=spec.get("impact", True), **config)
    raise ValueError(t)


def _build_opp(desc):
    if desc["mode"] in ("live", "live-meta"):
        if desc["mode"] == "live":
            return load_module(desc["path"], "opp_" + pathlib.Path(desc["path"]).stem).agent
        return RouteAgent(desc["tape"], impact=True)
    if desc["mode"] == "cf":
        return ReplayAgent(desc["tape"])
    raise ValueError(desc["mode"])


def _play(task):
    from screen import run_game
    ours_spec, desc, seed, seat, ours_kwargs = task
    try:
        ours = _build_ours(ours_spec)
        opp = _build_opp(desc)
        if seat == 0:
            bank, status = run_game(ours, opp, seed)
            us, them = bank[0], bank[1]
        else:
            bank, status = run_game(opp, ours, seed)
            us, them = bank[1], bank[0]
        if status[0] == "DONE" and status[1] == "DONE":
            return {"name": desc["name"], "seed": seed, "seat": seat,
                    "win": us > them, "margin": us - them, "us": us, "error": None}
        return {"name": desc["name"], "seed": seed, "seat": seat,
                "win": False, "margin": -10 ** 9, "us": 0, "error": status}
    except Exception as e:  # noqa: BLE001
        return {"name": desc["name"], "seed": seed, "seat": seat,
                "win": False, "margin": -10 ** 9, "us": 0, "error": str(e)}


def run_pool(ours_spec, opponents, seeds_per_live=10, workers=None, ours_kwargs=None):
    """Play ours vs every opponent. live: seeds_per_live round seeds x 2 seats;
    cf: recorded seed x 2 seats."""
    tasks = []
    for desc in opponents:
        if desc["mode"] in ("live", "live-meta"):
            for seed in ROUND_SEEDS[:seeds_per_live]:
                tasks.append((ours_spec, desc, seed, 0, ours_kwargs))
                tasks.append((ours_spec, desc, seed, 1, ours_kwargs))
        else:
            tasks.append((ours_spec, desc, desc["seed"], 0, ours_kwargs))
            tasks.append((ours_spec, desc, desc["seed"], 1, ours_kwargs))
    with mp.Pool(processes=workers or max(1, mp.cpu_count() - 1)) as pool:
        results = pool.map(_play, tasks)
    per = {}
    for r in results:
        per.setdefault(r["name"], []).append(r)
    summary = []
    for name, rows in per.items():
        wins = sum(1 for r in rows if r["win"])
        margins = [r["margin"] for r in rows if r["margin"] != -10 ** 9]
        us_banks = [r["us"] for r in rows if r["us"]]
        errors = sum(1 for r in rows if r.get("error"))
        mode = "live" if name.startswith(("live:", "meta:")) else "cf"
        summary.append({
            "name": name, "mode": mode, "games": len(rows), "wins": wins,
            "losses": len(rows) - wins, "win_rate": wins / len(rows),
            "mean_margin": sum(margins) / len(margins) if margins else None,
            "mean_our_bank": sum(us_banks) / len(us_banks) if us_banks else None,
            "errors": errors,
        })
    summary.sort(key=lambda r: (r["mode"] != "live", r["name"]))
    return summary, results

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10, help="round seeds per live opponent")
    ap.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    ap.add_argument("--no-cf", action="store_true", help="skip counterfactual meta tapes")
    ap.add_argument("--config", type=str, default=None,
                    help="JSON RouteAgent config override (e.g. {'retry_buys': true})")
    args = ap.parse_args()

    ours_spec = {"type": "main"}
    if args.config:
        tape = json.loads((AGENT_DIR / "routes" / "v22_route.json").read_text())
        config = json.loads(args.config)
        if "impact" in config:
            ours_spec["impact"] = bool(config.pop("impact"))
        ours_spec = {"type": "route", "tape": tape, "config": config,
                     "impact": ours_spec.get("impact", True)}
    ours_spec.setdefault("config", {})

    opponents = all_descriptors(include_cf=not args.no_cf)
    live_n = sum(1 for d in opponents if d["mode"] in ("live", "live-meta"))
    cf_n = len(opponents) - live_n
    print(f"pool: {live_n} live (notebook + meta) + {cf_n} cf (meta tapes) opponents | "
          f"workers {args.workers}")
    print("ours spec:", json.dumps(ours_spec)[:120])

    t0 = time.time()
    summary, _ = run_pool(ours_spec, opponents, seeds_per_live=args.seeds,
                          workers=args.workers)
    wall = time.time() - t0

    tot_wins = tot_games = 0
    for s in summary:
        tot_wins += s["wins"]; tot_games += s["games"]
        print(f"{s['name']:28s} {s['wins']:3}-{s['losses']:3} "
              f"({s['win_rate']:.1%}) margin {s['mean_margin']:+,.0f} "
              f"our_bank {s['mean_our_bank']:,.0f} errors {s['errors']}")
    print(f"\nTOTAL {tot_wins}/{tot_games} ({tot_wins / tot_games:.1%}) | "
          f"{wall:.0f}s wall")

    out = AGENT_DIR / "routes" / "extended_pool.json"
    out.write_text(json.dumps({"ours": ours_spec, "summary": summary,
                               "wall_seconds": round(wall)}, indent=1))
    print(f"saved: {out}")


if __name__ == "__main__":
    mp.freeze_support()
    main()
