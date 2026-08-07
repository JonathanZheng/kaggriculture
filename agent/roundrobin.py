"""Live round-robin: every decoded route (wrapped with OUR RouteAgent upgrades)
vs every decoded opponent agent, fixed seeds, both seats.

Run matchups in parallel across CPU cores. Support short debug rounds:

    python3 agent/roundrobin.py --short          # 3 seeds (~1 min parallel)
    python3 agent/roundrobin.py --seeds 10       # full round (~5 min parallel)
"""
import argparse
import importlib.util
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from route_lib import RouteAgent

FULL_SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
              90274697, 90273999, 90267571, 90265401]
SHORT_SEEDS = FULL_SEEDS[:3]


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def get_tape(module):
    for attr in ("_ACTIONS", "ACTIONS"):
        v = getattr(module, attr, None)
        if isinstance(v, list) and v and isinstance(v[0], dict):
            return v
    return None


def _build_route(route_kind, route_data):
    if route_kind == "tape":
        return RouteAgent(route_data, impact=True)
    if route_kind == "module":
        mod = load_module(route_data, "rt_" + str(abs(hash(route_data)))[:8])
        return mod.agent
    raise ValueError(route_kind)


def _init_worker():
    """Pre-import the heavy modules once per worker process."""
    global _KE_READY, _MOD_CACHE
    import kaggle_environments  # noqa: F401
    _KE_READY = True
    _MOD_CACHE = {}


def _load_cached(path):
    cached = _MOD_CACHE.get(path)
    if cached is None:
        cached = load_module(path, "opp_" + pathlib.Path(path).stem)
        _MOD_CACHE[path] = cached
    return cached


def _worker(task):
    """One game: (route_kind, route_data, opp_path, seed, seat)."""
    from screen import run_game  # run_game's inner import is now cached per process
    route_kind, route_data, opp_path, seed, seat = task
    try:
        agent = _build_route(route_kind, route_data)
        opp = _load_cached(opp_path).agent
        if seat == 0:
            bank, status = run_game(agent, opp, seed)
        else:
            bank, status = run_game(opp, agent, seed)
        if status[0] == "DONE" and status[1] == "DONE":
            margin = (bank[0] - bank[1]) if seat == 0 else (bank[1] - bank[0])
            us = bank[0] if seat == 0 else bank[1]
            return {"win": margin > 0, "margin": margin, "us": us, "error": None}
        return {"win": False, "margin": -10**9, "us": 0, "error": status}
    except Exception as e:  # noqa: BLE001
        return {"win": False, "margin": -10**9, "us": 0, "error": str(e)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true", help="3 seeds instead of 10")
    ap.add_argument("--seeds", type=int, default=None, help="explicit seed count")
    ap.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    args = ap.parse_args()

    seeds = SHORT_SEEDS if args.short else FULL_SEEDS[: args.seeds or len(FULL_SEEDS)]
    print(f"round: {len(seeds)} seeds x 2 seats | workers: {args.workers}")

    opponents_dir = pathlib.Path(__file__).parent / "opponents"
    opponents = {}
    for p in sorted(opponents_dir.glob("*_main.py")):
        name = p.name.replace("_main.py", "")
        try:
            mod = load_module(p, f"opp_{name}")
            if callable(getattr(mod, "agent", None)):
                tape = get_tape(mod)
                opponents[name] = {"path": str(p), "tape": tape}
                print(f"opponent {name}: agent OK, tape {'OK' if tape else 'MISSING'}")
        except Exception as e:  # noqa: BLE001
            print(f"FAILED {name}: {e}")

    route_file = pathlib.Path(__file__).parent / "routes" / "best_route.json"
    best = json.loads(route_file.read_text())
    routes = {"ours_55281029": ("tape", best["tape"])}
    for name, opp in opponents.items():
        if opp["tape"] is not None:
            routes[f"route_{name}"] = ("tape", opp["tape"])

    print("routes:", list(routes.keys()), "\n")

    tasks = []
    for rname, (rkind, rdata) in routes.items():
        for oname, opp in opponents.items():
            for seed in seeds:
                tasks.append((rkind, rdata, opp["path"], seed, 0))
                tasks.append((rkind, rdata, opp["path"], seed, 1))
    print(f"tasks: {len(tasks)} games\n")

    t0 = time.time()
    with mp.Pool(processes=args.workers, initializer=_init_worker) as pool:
        results = pool.map(_worker, tasks)
    wall = time.time() - t0

    # aggregate per route
    idx = 0
    summary = {}
    for rname in routes:
        rows = []
        for _oname in opponents:
            for _seed in seeds:
                rows.append(results[idx]); idx += 1
                rows.append(results[idx]); idx += 1
        wins = sum(1 for r in rows if r["win"])
        margins = [r["margin"] for r in rows if r["margin"] != -10**9]
        us_banks = [r["us"] for r in rows if r["us"]]
        summary[rname] = {
            "games": len(rows), "wins": wins, "losses": len(rows) - wins,
            "win_rate": wins / len(rows),
            "mean_margin": sum(margins) / len(margins) if margins else None,
            "mean_us_bank": sum(us_banks) / len(us_banks) if us_banks else None,
            "errors": sum(1 for r in rows if r.get("error")),
        }
        s = summary[rname]
        print(f"{rname:18} {s['wins']:3}-{s['losses']:3} ({s['win_rate']:.1%}) "
              f"mean_margin {s['mean_margin']:+,.0f} mean_our_bank {s['mean_us_bank']:,.0f} "
              f"errors {s['errors']}")

    summary["_meta"] = {"seeds": len(seeds), "wall_seconds": round(wall)}
    out = pathlib.Path(__file__).parent / "routes" / "roundrobin.json"
    out.write_text(json.dumps(summary, indent=1))
    print(f"\nsaved: {out} ({wall:.0f}s)")


if __name__ == "__main__":
    mp.freeze_support()
    main()
