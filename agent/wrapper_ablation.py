"""Wrapper-config ablation on the winning route (v22/44): which components help?

Each config of RouteAgent (impact / safe_market / weed_sweep / terminal / retry)
plays the v22 tape against every opponent, short seed set, both seats, parallel.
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
from roundrobin import _init_worker, _load_cached, load_module

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301]

CONFIGS = [
    ("default (impact+safe+weed+term)", dict(impact=True, safe_market=True, weed_sweep=True, terminal=True)),
    ("no-impact",                      dict(impact=False, safe_market=True, weed_sweep=True, terminal=True)),
    ("no-safe-market",                 dict(impact=True, safe_market=False, weed_sweep=True, terminal=True)),
    ("no-weed-sweep",                  dict(impact=True, safe_market=True, weed_sweep=False, terminal=True)),
    ("no-terminal",                    dict(impact=True, safe_market=True, weed_sweep=True, terminal=False)),
    ("retry-on",                       dict(impact=True, safe_market=True, weed_sweep=True, terminal=True, retry_buys=True)),
    ("minimal (impact only)",          dict(impact=True, safe_market=False, weed_sweep=False, terminal=False)),
]


def _build(tape, cfg):
    return RouteAgent(tape, **cfg)


def _worker(task):
    from screen import run_game
    tape, cfg, opp_path, seed, seat = task
    try:
        agent = _build(tape, cfg)
        opp = _load_cached(opp_path).agent
        if seat == 0:
            bank, status = run_game(agent, opp, seed)
        else:
            bank, status = run_game(opp, agent, seed)
        if status[0] == "DONE" and status[1] == "DONE":
            margin = (bank[0] - bank[1]) if seat == 0 else (bank[1] - bank[0])
            us = bank[0] if seat == 0 else bank[1]
            return {"win": margin > 0, "margin": margin, "us": us}
        return {"win": False, "margin": -10**9, "us": 0}
    except Exception as e:  # noqa: BLE001
        return {"win": False, "margin": -10**9, "us": 0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=len(SEEDS))
    ap.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    args = ap.parse_args()
    seeds = SEEDS[: args.seeds]

    opp_dir = pathlib.Path(__file__).parent / "opponents"
    opponents = {}
    for p in sorted(opp_dir.glob("*_main.py")):
        name = p.name.replace("_main.py", "")
        try:
            mod = load_module(p, f"opp_{name}")
            if callable(getattr(mod, "agent", None)):
                opponents[name] = str(p)
        except Exception as e:  # noqa: BLE001
            print(f"FAILED {name}: {e}")

    v22 = load_module(str(opp_dir / "44_main.py"), "v22")._ACTIONS
    print(f"ablation on v22 route | {len(seeds)} seeds x 2 seats x {len(opponents)} opponents | workers {args.workers}\n")

    tasks = []
    for label, cfg in CONFIGS:
        for opp_path in opponents.values():
            for seed in seeds:
                tasks.append((v22, cfg, opp_path, seed, 0))
                tasks.append((v22, cfg, opp_path, seed, 1))

    t0 = time.time()
    with mp.Pool(processes=args.workers, initializer=_init_worker) as pool:
        results = pool.map(_worker, tasks)
    wall = time.time() - t0

    idx = 0
    out = {}
    for label, cfg in CONFIGS:
        rows = []
        for _opp in opponents:
            for _seed in seeds:
                rows.append(results[idx]); idx += 1
                rows.append(results[idx]); idx += 1
        wins = sum(1 for r in rows if r["win"])
        margins = [r["margin"] for r in rows if r["margin"] != -10**9]
        us_banks = [r["us"] for r in rows if r["us"]]
        out[label] = {
            "games": len(rows), "wins": wins, "losses": len(rows) - wins,
            "win_rate": wins / len(rows),
            "mean_margin": sum(margins) / len(margins) if margins else None,
            "mean_us_bank": sum(us_banks) / len(us_banks) if us_banks else None,
        }
        s = out[label]
        print(f"{label:28} {s['wins']:3}-{s['losses']:3} ({s['win_rate']:.1%}) "
              f"margin {s['mean_margin']:+,.0f} bank {s['mean_us_bank']:,.0f}")

    out["_meta"] = {"seeds": len(seeds), "wall_seconds": round(wall)}
    pathlib.Path(__file__).parent.joinpath("routes", "wrapper_ablation.json").write_text(
        json.dumps(out, indent=1))
    print(f"\nsaved wrapper_ablation.json ({wall:.0f}s)")


if __name__ == "__main__":
    mp.freeze_support()
    main()
