"""Head-to-head: v2 (old hazard) vs v3 (fresh hazard) vs the new opponents
(raykkretzschmar, bruceqdu) + classic notebooks, 10 seeds x 2 seats."""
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
    v2 = str(opp / "ours_v2_preempt_dayplan_main.py")
    v3 = str(opp / "ours_v3_fresh_hazard_main.py")
    floor = str(opp / "ours_v1_floor_main.py")
    rayk = str(opp / "new_raykkretzschmar_new_main.py")
    bruce = str(opp / "new_bruceqdu_main.py")
    n44 = str(opp / "44_main.py")
    boat = str(opp / "boatlee_main.py")
    flex = str(opp / "flexonafft_main.py")
    rahul = str(opp / "rahuljiwane_main.py")
    roma = str(opp / "romanrozen_main.py")

    for label, other in [("v3 vs rayk", rayk), ("v3 vs bruce", bruce),
                         ("v3 vs 44", n44), ("v3 vs boatlee", boat),
                         ("v3 vs flexonafft", flex), ("v3 vs rahuljiwane", rahul),
                         ("v3 vs romanrozen", roma),
                         ("v3 vs floor", floor)]:
        h2h(label, v3, other)
    print()
    for label, other in [("v2 vs rayk", rayk), ("v2 vs bruce", bruce),
                         ("v2 vs 44", n44), ("v2 vs boatlee", boat),
                         ("v2 vs flexonafft", flex), ("v2 vs rahuljiwane", rahul),
                         ("v2 vs romanrozen", roma)]:
        h2h(label, v2, other)
