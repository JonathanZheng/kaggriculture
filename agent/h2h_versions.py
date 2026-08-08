"""More seeds for v2-vs-v3 head-to-head confidence + instrument one mirror
game to see where the fresh vs old hazard tables diverge."""
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from extended_pool import load_module, ROUND_SEEDS

EXTRA_SEEDS = [101, 202, 303, 404, 505, 606, 707, 808, 909, 111, 222, 333, 444,
               555, 666, 777, 888, 999, 1234, 4321]


def _game(task):
    from screen import run_game
    a_path, b_path, seed, seat = task
    a = load_module(a_path, "a_" + pathlib.Path(a_path).stem).agent
    b = load_module(b_path, "b_" + pathlib.Path(b_path).stem).agent
    if seat == 0:
        bank, status = run_game(a, b, seed)
        us, them = bank[0], bank[1]
    else:
        bank, status = run_game(b, a, seed)
        us, them = bank[1], bank[0]
    if status[0] == "DONE" and status[1] == "DONE":
        return {"win": us > them, "tie": us == them, "margin": us - them}
    return {"win": False, "tie": False, "margin": -10 ** 9, "error": status}


def h2h(label, a_path, b_path, seeds, workers=7):
    tasks = [(a_path, b_path, seed, seat) for seed in seeds for seat in (0, 1)]
    with mp.Pool(processes=workers) as pool:
        rows = pool.map(_game, tasks)
    wins = sum(1 for r in rows if r["win"])
    ties = sum(1 for r in rows if r["tie"])
    margins = [r["margin"] for r in rows if r["margin"] != -10 ** 9]
    print(f"{label:36s} {wins}-{len(rows)-wins-ties}-{ties} "
          f"({wins/len(rows):.1%}) mean_margin {sum(margins)/len(margins):+,.0f}")
    return rows


if __name__ == "__main__":
    mp.freeze_support()
    opp = pathlib.Path(__file__).parent / "opponents"
    v1 = str(opp / "ours_v1_floor_main.py")
    v2 = str(opp / "ours_v2_preempt_dayplan_main.py")
    v3 = str(opp / "ours_v3_fresh_hazard_main.py")
    v4 = str(opp / "ours_v4_merged_hazard_main.py")
    seeds = ROUND_SEEDS[:10] + EXTRA_SEEDS
    print(f"head-to-head over {len(seeds)} seeds x 2 seats = {len(seeds)*2} games")
    h2h("v4 vs v2 (merged vs old)", v4, v2, seeds)
    h2h("v4 vs v3 (merged vs fresh)", v4, v3, seeds)
    h2h("v3 vs v2 (fresh vs old)", v3, v2, seeds)
