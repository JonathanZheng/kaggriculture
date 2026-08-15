"""Hybrid (tape + relief layer) vs the shipped v6, head to head.

Agents must be wrapped in lambdas: kaggle-environments requires functions
or lambdas, plain callable instances ERROR and play as PASS.
"""
import importlib.util
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from candidate_top_tape import TopTapeAgent, _TAPE

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401]


def _load(rel):
    path = pathlib.Path(__file__).parent / rel
    spec = importlib.util.spec_from_file_location("opp_" + path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.agent


def _game(task):
    from screen import run_game

    rel, seed, seat = task
    hybrid = TopTapeAgent(_TAPE)
    them = _load(rel)
    if seat == 0:
        bank, status = run_game(hybrid, them, seed)
        us, other = bank[0], bank[1]
    else:
        bank, status = run_game(them, hybrid, seed)
        us, other = bank[1], bank[0]
    ok = status[0] == "DONE" and status[1] == "DONE"
    return {"opp": rel, "seed": seed, "seat": seat, "us": us, "them": other,
            "win": us > other, "ok": ok}


def main():
    tasks = [(rel, seed, seat)
             for rel in ["opponents/ours_v6m20_main.py"]
             for seed in SEEDS
             for seat in (0, 1)]
    with mp.Pool(min(8, mp.cpu_count())) as pool:
        results = pool.map(_game, tasks)
    wins = sum(1 for r in results if r["win"])
    margin = sum(r["us"] - r["them"] for r in results) / max(1, len(results))
    errors = sum(1 for r in results if not r["ok"])
    print(f"hybrid vs v6: {wins}-{len(results) - wins}  "
          f"mean margin {margin:+,.0f}  errors {errors}")


if __name__ == "__main__":
    main()
