"""A/B: v6 (responsive) vs v2/v3/v5 and all key opponents.

--short: 2 seeds x 2 seats (debug round, ~2 min)
default: 10 seeds x 2 seats (full round, ~10 min)
"""
import argparse
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from extended_pool import load_module, ROUND_SEEDS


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--tag", type=str, default="v6",
                    help="candidate tag (candidate_<tag>.py)")
    ap.add_argument("--focus", action="store_true",
                    help="only v2, v5, 44, romanrozen")
    args = ap.parse_args()
    seeds = ROUND_SEEDS[:2] if args.short else ROUND_SEEDS[:10]
    opp = pathlib.Path(__file__).parent / "opponents"
    v6 = str(pathlib.Path(__file__).parent / f"candidate_{args.tag}.py")
    v2 = str(opp / "ours_v2_preempt_dayplan_main.py")
    v3 = str(opp / "ours_v3_fresh_hazard_main.py")
    v5 = str(opp / "ours_v5_oldhazard_main.py")
    if args.focus:
        live = [
            ("v6 vs v2", v6, v2),
            ("v6 vs v5", v6, v5),
            ("v6 vs 44", v6, str(opp / "44_main.py")),
            ("v6 vs romanrozen", v6, str(opp / "romanrozen_main.py")),
        ]
    else:
        live = [
            ("v6 vs v2", v6, v2),
            ("v6 vs v3", v6, v3),
            ("v6 vs v5", v6, v5),
            ("v5 vs v2", v5, v2),
            ("v5 vs v3", v5, v3),
            ("v6 vs 44", v6, str(opp / "44_main.py")),
            ("v6 vs romanrozen", v6, str(opp / "romanrozen_main.py")),
            ("v6 vs boatlee", v6, str(opp / "boatlee_main.py")),
            ("v6 vs rayk", v6, str(opp / "new_raykkretzschmar_new_main.py")),
            ("v6 vs bruce", v6, str(opp / "new_bruceqdu_main.py")),
            ("v6 vs flexonafft", v6, str(opp / "flexonafft_main.py")),
            ("v6 vs rahuljiwane", v6, str(opp / "rahuljiwane_main.py")),
        ]
    for label, a, b in live:
        h2h(label, a, b, seeds)


if __name__ == "__main__":
    mp.freeze_support()
    main()
