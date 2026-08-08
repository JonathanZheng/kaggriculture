"""Calibration harness for v6 margin selection.

1. Margin sweep vs v2 + v5 (10 seeds x 2 seats each).
2. Pool calibration for the chosen margin: all notebook opponents +
   ours_v1/v2/v3/v5 + live-meta tapes + cf meta tapes.

Run: python3 agent/calibrate_v6.py --sweep
     python3 agent/calibrate_v6.py --pool --tag v6m20
"""
import argparse
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from extended_pool import (ROUND_SEEDS, load_module,
                           live_descriptors, meta_live_descriptors,
                           cf_descriptors, run_pool)

OPP = pathlib.Path(__file__).parent / "opponents"


def _game(task):
    from screen import run_game
    a_path, b_path, seed, seat = task
    a = load_module(a_path, "a_" + pathlib.Path(a_path).stem).agent
    b = load_module(b_path, "b_" + pathlib.Path(b_path).stem).agent
    try:
        if seat == 0:
            bank, status = run_game(a, b, seed)
            us, them = bank[0], bank[1]
        else:
            bank, status = run_game(b, a, seed)
            us, them = bank[1], bank[0]
        if status[0] == "DONE" and status[1] == "DONE":
            return {"win": us > them, "tie": us == them, "margin": us - them}
        return {"win": False, "tie": False, "margin": -10 ** 9, "error": status}
    except Exception as e:  # noqa: BLE001
        return {"win": False, "tie": False, "margin": -10 ** 9, "error": str(e)}


def h2h(label, a_path, b_path, seeds, workers=7):
    tasks = [(a_path, b_path, seed, seat) for seed in seeds for seat in (0, 1)]
    with mp.Pool(processes=workers) as pool:
        rows = pool.map(_game, tasks)
    wins = sum(1 for r in rows if r["win"])
    ties = sum(1 for r in rows if r["tie"])
    margins = [r["margin"] for r in rows if r["margin"] != -10 ** 9]
    errors = sum(1 for r in rows if r.get("error"))
    mean = sum(margins) / len(margins) if margins else 0
    print(f"{label:56s} {wins:2}-{len(rows)-wins-ties:2}-{ties:2} "
          f"({wins/len(rows):.0%}) margin {mean:+,.0f} errors {errors}")


def sweep():
    seeds = ROUND_SEEDS[:10]
    v2 = str(OPP / "ours_v2_preempt_dayplan_main.py")
    v5 = str(OPP / "ours_v5_oldhazard_main.py")
    root = pathlib.Path(__file__).parent
    h2h("control: v5 vs v2", v5, v2, seeds)
    for margin in (0.15, 0.20, 0.25, 0.30, 0.40):
        tag = f"v6m{int(margin * 100)}"
        cand = str(root / f"candidate_{tag}.py")
        if not pathlib.Path(cand).exists():
            continue
        h2h(f"{tag} vs v2", cand, v2, seeds)
        h2h(f"{tag} vs v5", cand, v5, seeds)


def pool(tag, seeds=10, workers=7):
    root = pathlib.Path(__file__).parent
    ours = {"type": "module", "path": str(root / f"candidate_{tag}.py")}
    # curated live opponents: notebook agents + our regression set (exclude v6 candidates)
    live = []
    for d in live_descriptors():
        name = d["name"].replace("live:", "")
        if name.startswith("ours_v6"):
            continue
        live.append(d)
    opponents = live + meta_live_descriptors() + cf_descriptors()
    print(f"opponents: {len(live)} live notebook+ours, "
          f"{sum(1 for d in opponents if d['mode'] == 'live-meta')} live-meta, "
          f"{sum(1 for d in opponents if d['mode'] == 'cf')} cf")
    t0 = time.time()
    summary, _ = run_pool(ours, opponents, seeds_per_live=seeds, workers=workers)
    wall = time.time() - t0
    tot_wins = tot_games = 0
    for s in summary:
        tot_wins += s["wins"]
        tot_games += s["games"]
        print(f"{s['name']:32s} {s['wins']:3}-{s['losses']:3} "
              f"({s['win_rate']:.0%}) margin {s['mean_margin']:+,.0f} "
              f"our_bank {s['mean_our_bank']:,.0f} errors {s['errors']}")
    print(f"\nTOTAL {tot_wins}/{tot_games} ({tot_wins / tot_games:.1%}) | {wall:.0f}s wall")
    out = root / "routes" / f"pool_{tag}.json"
    out.write_text(json.dumps({"ours": ours, "summary": summary,
                               "wall_seconds": round(wall)}, indent=1))
    print(f"saved: {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--pool", action="store_true")
    ap.add_argument("--tag", type=str, default="v6m20")
    ap.add_argument("--seeds", type=int, default=10)
    args = ap.parse_args()
    if args.sweep:
        sweep()
    if args.pool:
        pool(args.tag, seeds=args.seeds)


if __name__ == "__main__":
    mp.freeze_support()
    main()
