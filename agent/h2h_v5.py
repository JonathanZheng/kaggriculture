"""Full A/B: v5 (1.32.6 lib + old hazard) vs v2/v3 and all opponents."""
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from extended_pool import load_module, ROUND_SEEDS

SEEDS = ROUND_SEEDS[:10]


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


def h2h(label, a_path, b_path, workers=7):
    tasks = [(a_path, b_path, seed, seat) for seed in SEEDS for seat in (0, 1)]
    with mp.Pool(processes=workers) as pool:
        rows = pool.map(_game, tasks)
    wins = sum(1 for r in rows if r["win"])
    ties = sum(1 for r in rows if r["tie"])
    margins = [r["margin"] for r in rows if r["margin"] != -10 ** 9]
    errors = sum(1 for r in rows if r.get("error"))
    print(f"{label:52s} {wins:2}-{len(rows)-wins-ties:2}-{ties:2} "
          f"({wins/len(rows):.0%}) margin {sum(margins)/len(margins):+,.0f} "
          f"errors {errors}")


if __name__ == "__main__":
    mp.freeze_support()
    opp = pathlib.Path(__file__).parent / "opponents"
    v5 = str(opp / "ours_v5_oldhazard_main.py")
    v2 = str(opp / "ours_v2_preempt_dayplan_main.py")
    v3 = str(opp / "ours_v3_fresh_hazard_main.py")
    rayk = str(opp / "new_raykkretzschmar_new_main.py")
    bruce = str(opp / "new_bruceqdu_main.py")

    h2h("v5 vs v2", v5, v2)
    h2h("v5 vs v3", v5, v3)
    h2h("v5 vs rayk", v5, rayk)
    h2h("v5 vs bruce", v5, bruce)
    h2h("v5 vs 44", v5, str(opp / "44_main.py"))
    h2h("v5 vs romanrozen", v5, str(opp / "romanrozen_main.py"))
