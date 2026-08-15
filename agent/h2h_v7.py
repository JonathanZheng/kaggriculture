"""Head to head: v7 policy agent against our shipped v6, v2 and v5.

Run: python3 agent/h2h_v7.py
"""
import importlib.util
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401]
OPPONENTS = {
    "v6": "opponents/ours_v6m20_main.py",
    "v2": "opponents/ours_v2_preempt_dayplan_main.py",
    "v5": "opponents/ours_v5_oldhazard_main.py",
}


def _load(rel):
    path = pathlib.Path(__file__).parent / rel
    spec = importlib.util.spec_from_file_location("opp_" + path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.agent


def _game(task):
    """Agents are built inside the worker: module objects do not pickle."""
    from screen import run_game

    from agent.v7.policy import PolicyAgent
    rel, seed, seat = task
    ours = PolicyAgent()
    them = _load(rel)
    if seat == 0:
        bank, status = run_game(ours, them, seed)
        us, other = bank[0], bank[1]
    else:
        bank, status = run_game(them, ours, seed)
        us, other = bank[1], bank[0]
    ok = status[0] == "DONE" and status[1] == "DONE"
    return {"opp": rel, "seed": seed, "seat": seat, "us": us, "them": other,
            "win": us > other, "ok": ok}


def main():
    tasks = [(rel, seed, seat)
             for rel in OPPONENTS.values()
             for seed in SEEDS
             for seat in (0, 1)]
    with mp.Pool(min(8, mp.cpu_count())) as pool:
        results = pool.map(_game, tasks)
    for name, rel in OPPONENTS.items():
        rows = [r for r in results if r["opp"] == rel]
        wins = sum(1 for r in rows if r["win"])
        margin = sum(r["us"] - r["them"] for r in rows) / max(1, len(rows))
        errors = sum(1 for r in rows if not r["ok"])
        print(f"vs {name}: {wins}-{len(rows) - wins}  mean margin {margin:+,.0f}  "
              f"errors {errors}")


if __name__ == "__main__":
    main()
