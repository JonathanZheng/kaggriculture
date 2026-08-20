"""v11 battery: candidate vs regression (v9/v10) + meta opponents, PARALLEL.

Games run across CPU cores via multiprocessing (pattern from roundrobin.py).
Agents are loaded inside workers (module objects don't pickle), with a
per-process module cache.

Run (must be a file, not stdin):
    python3 agent/h2h_v11.py --short                 # 3 seeds (~1 min parallel)
    python3 agent/h2h_v11.py --seeds 10              # full battery (~5-8 min parallel)
    python3 agent/h2h_v11.py --focus boatlee         # one opponent
    python3 agent/h2h_v11.py --candidate agent/main.py --workers 7

Ship gates (docs/2026-08-20-v11-testing-plan.md):
  1. candidate must beat v10 and not regress vs v9
  2. candidate must beat boatlee_v20 (multi-route)  [v10 is 0-6 there]
"""
import argparse
import importlib.util
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))

FULL_SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
              90274697, 90273999, 90267571, 90265401]
NBDIR = pathlib.Path(__file__).parent / "opponents" / "notebooks"


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _init_worker():
    global _MOD_CACHE
    import kaggle_environments  # noqa: F401
    _MOD_CACHE = {}


def _load_cached(path):
    cached = _MOD_CACHE.get(str(path))
    if cached is None:
        cached = load_module(path, "mod_" + pathlib.Path(str(path)).stem)
        _MOD_CACHE[str(path)] = cached
    return cached


def _run_game(agent, opp, seed, seat):
    from kaggle_environments import make
    env = make("kaggriculture",
               configuration={"episodeSteps": 720, "seed": seed}, debug=False)
    if seat == 0:
        env.run([lambda o: agent(o), lambda o: opp(o)])
    else:
        env.run([lambda o: opp(o), lambda o: agent(o)])
    final = env.steps[-1]
    banks = [s.reward or 0 for s in final]
    status = [getattr(s, "status", None) for s in final]
    return banks, status


def _worker(task):
    """task = (candidate_path, opp_path, seed, seat)."""
    cand_path, opp_path, seed, seat = task
    try:
        cand = _load_cached(cand_path).agent
        opp = _load_cached(opp_path).agent
        banks, status = _run_game(cand, opp, seed, seat)
        if status == ["DONE", "DONE"]:
            margin = (banks[0] - banks[1]) if seat == 0 else (banks[1] - banks[0])
            us = banks[0] if seat == 0 else banks[1]
            return {"win": margin > 0, "margin": margin, "us": us, "error": None}
        return {"win": False, "margin": -10 ** 9, "us": 0,
                "error": f"status {status}"}
    except Exception as e:  # noqa: BLE001
        return {"win": False, "margin": -10 ** 9, "us": 0, "error": str(e)}


def build_roster():
    nbd = NBDIR / "2026-08-20"
    roster = {
        # regression (mandatory ship gate)
        "v9(regression)": pathlib.Path(__file__).parent / "v9_e279_lib.py",
        "v10(regression)": pathlib.Path(__file__).parent / "candidate_v10.py",
        # meta gate
        "boatlee_v20(multi-route)": nbd / "boatlee_v20_main.py",
        # meta panel
        "kaito_v25": nbd / "kaito_v25__main.py",
        "kaito_v27": nbd / "kaito_v27__main.py",
        "lugovoy_v16(8C4S)": NBDIR / "lugovoy_v16_agent.py",
        "prvsiyan_soil": nbd / "prvsiyan_soil__main.py",
        "prvsiyan_moon(C166)": nbd / "prvsiyan_moon__main.py",
        "steven_x544": nbd / "steven_x544__main.py",
        "pilkwang_policy": nbd / "pilkwang_policy_main.py",
        "andrew_teacher(C166)": nbd / "andrew_bt__teacher_agent.py",
        "e279(mirror)": NBDIR / "e279_moe_agent.py",
    }
    return roster


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true", help="3 seeds instead of 10")
    ap.add_argument("--seeds", type=int, default=None)
    ap.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    ap.add_argument("--focus", default=None, help="substring filter on opponent")
    ap.add_argument("--candidate", default="agent/main.py")
    args = ap.parse_args()

    seeds = FULL_SEEDS[: args.seeds or (3 if args.short else len(FULL_SEEDS))]
    roster = build_roster()
    if args.focus:
        roster = {k: v for k, v in roster.items() if args.focus in k}
    cand_path = pathlib.Path(args.candidate).resolve()
    print(f"candidate: {cand_path} | {len(seeds)} seeds x 2 seats | "
          f"workers: {args.workers} | opponents: {list(roster)}", flush=True)

    tasks = []
    for name, opp_path in roster.items():
        for seed in seeds:
            tasks.append((str(cand_path), str(opp_path), seed, 0))
            tasks.append((str(cand_path), str(opp_path), seed, 1))
    print(f"tasks: {len(tasks)} games", flush=True)

    t0 = time.time()
    with mp.Pool(processes=args.workers, initializer=_init_worker) as pool:
        results = pool.map(_worker, tasks)
    wall = time.time() - t0

    idx = 0
    summary = {}
    for name in roster:
        rows = results[idx: idx + 2 * len(seeds)]
        idx += 2 * len(seeds)
        wins = sum(1 for r in rows if r["win"])
        losses = sum(1 for r in rows if not r["win"] and r["margin"] != 0)
        ties = len(rows) - wins - losses
        margins = [r["margin"] for r in rows if r["margin"] != -10 ** 9]
        us_banks = [r["us"] for r in rows if r["us"]]
        errs = sum(1 for r in rows if r.get("error"))
        summary[name] = {
            "games": len(rows), "wins": wins, "losses": losses, "ties": ties,
            "mean_margin": round(sum(margins) / len(margins)) if margins else None,
            "mean_us_bank": round(sum(us_banks) / len(us_banks)) if us_banks else None,
            "errors": errs,
        }
        s = summary[name]
        print(f"{name:<26} {s['wins']:3}-{s['losses']:3}-{s['ties']:2} "
              f"mean {s['mean_margin']:+,.0f} our_bank {s['mean_us_bank']:,.0f} "
              f"errors {s['errors']}", flush=True)

    summary["_meta"] = {"seeds": len(seeds), "wall_seconds": round(wall),
                        "candidate": str(cand_path)}
    out = pathlib.Path(__file__).parent / "routes" / "h2h_v11.json"
    out.write_text(json.dumps(summary, indent=1))
    print(f"\nsaved: {out} ({wall:.0f}s)", flush=True)


if __name__ == "__main__":
    mp.freeze_support()
    main()
