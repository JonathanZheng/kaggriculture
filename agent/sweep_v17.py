"""v17 battery: candidate vs {v16, v15, v43, HF} across the standard seeds.

Candidate is either a .py file exposing `agent` or a directory whose
main.py loader exposes `agent` (v16-style). Opponent "v16" is the
seven-turn-rescue Shop0909 build (directory loader).

Usage: python3 agent/sweep_v17.py <cand_path> [--opps v16,v15,v43,HF]
"""
import importlib.util
import inspect
import multiprocessing as mp
import pathlib
import sys

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442,
         90283301, 90274697, 90273999, 90267571, 90265401]
RESCUE = "agent/opponents/notebooks/2026-09-09_yhay81_shop0909_rescue"
OPPS = {
    "v16": ("dir", RESCUE),
    "v15": ("file", "agent/main.py"),
    "v43": ("file", "agent/opponents/notebooks/2026-08-24/kaitofukami_v43__main.py"),
    "HF": ("file", "agent/opponents/notebooks/2026-09-02/harvestforge_2900.py"),
    "v49": ("file", "agent/opponents/notebooks/2026-09-09_debmalya_v49/main.py"),
    "v17": ("dir", "agent/v17_ad"),
}
CAND = sys.argv[1] if len(sys.argv) > 1 else "agent/main.py"
want = [o for o in sys.argv[sys.argv.index("--opps") + 1].split(",")
        if o in OPPS] if "--opps" in sys.argv else list(OPPS)
REBALANCE = "--rebalance" in sys.argv


def load_file(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def load_any(path, name):
    p = pathlib.Path(path)
    if p.is_dir():
        sys.path.insert(0, str(p))
        spec = importlib.util.spec_from_file_location(
            name + "_dir", p / "main.py")
        m = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = m
        spec.loader.exec_module(m)
        return m
    return load_file(p, name)


def run_game(args):
    cand_path, opp, seat, seed = args
    kind, opp_path = OPPS[opp]
    try:
        c_mod = load_any(cand_path, f"c_{opp}_{seat}_{seed}")
        o_mod = load_any(opp_path, f"o_{opp}_{seat}_{seed}")
        a, b = c_mod.agent, o_mod.agent
        if len(inspect.signature(a).parameters) == 1:
            a = lambda o, c=None, f=a: f(o)
        if len(inspect.signature(b).parameters) == 1:
            b = lambda o, c=None, f=b: f(o)
        from kaggle_environments import make
        cfg = {"episodeSteps": 720, "seed": seed}
        if REBALANCE:
            cfg["townCenterSellInterval"] = 12
        env = make("kaggriculture", configuration=cfg, debug=False)
        if seat == 0:
            env.run([lambda o, c=None: a(o, c), lambda o, c=None: b(o, c)])
        else:
            env.run([lambda o, c=None: b(o, c), lambda o, c=None: a(o, c)])
        banks = [s.reward or 0 for s in env.steps[-1]]
        m = banks[0] - banks[1] if seat == 0 else banks[1] - banks[0]
        return (opp, seat, seed, m, banks)
    except Exception as e:  # noqa: BLE001
        print("ERR", opp, seat, seed, repr(e), flush=True)
        return (opp, seat, seed, -1_000_000, None)


def main():
    mp.freeze_support()
    rows_all = []
    for opp in want:
        jobs = [(CAND, opp, seat, seed) for seat in (0, 1) for seed in SEEDS]
        with mp.Pool(5) as pool:
            rows = pool.map(run_game, jobs)
        margins = [r[3] for r in rows]
        wins = sum(1 for m in margins if m > 0)
        rows_all += rows
        print(f"{CAND} vs {opp}: {wins}-{len(margins)-wins} "
              f"mean {sum(margins)/len(margins):+,.0f}", flush=True)
    for opp, seat, seed, m, banks in sorted(rows_all):
        print(f"  {opp} seat {seat} seed {seed}: {m:+,.0f}", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
