"""Full matrix: v7 vs v8 against every opponent agent we have, both seats.

For each opponent: v7's margin and v8's margin over the opponent, averaged
across seeds. If v8 is genuinely stronger, it should beat v7 against the
whole field, not just pass.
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
    "44": "44_main.py",
    "boatlee": "boatlee_main.py",
    "flexonafft": "flexonafft_main.py",
    "new_bruceqdu": "new_bruceqdu_main.py",
    "new_raykkretzschmar": "new_raykkretzschmar_new_main.py",
    "ours_v1": "ours_v1_floor_main.py",
    "ours_v2": "ours_v2_preempt_dayplan_main.py",
    "ours_v3": "ours_v3_fresh_hazard_main.py",
    "ours_v5": "ours_v5_oldhazard_main.py",
    "ours_v6": "ours_v6m20_main.py",
    "ours_v7": "ours_v7_main.py",
    "rahuljiwane": "rahuljiwane_main.py",
    "romanrozen": "romanrozen_main.py",
}


def _load(name):
    path = pathlib.Path(__file__).parent / "opponents" / OPPONENTS[name]
    spec = importlib.util.spec_from_file_location("opp_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.agent


def _game(task):
    from screen import run_game

    from candidate_top_tape import TopTapeAgent as V7
    from candidate_top_tape import _TAPE as V7_TAPE
    from candidate_v8 import TopTapeAgent as V8
    from candidate_v8 import _TAPE as V8_TAPE

    opp_name, seed, seat = task
    opp = _load(opp_name)
    v7 = V7(V7_TAPE)
    v8 = V8(V8_TAPE)
    out = {}
    for tag, mine in (("v7", v7), ("v8", v8)):
        if seat == 0:
            bank, status = run_game(mine, opp, seed)
        else:
            bank, status = run_game(opp, mine, seed)
        if seat == 0:
            us, them = bank[0], bank[1]
        else:
            us, them = bank[1], bank[0]
        ok = status[0] == "DONE" and status[1] == "DONE"
        out[tag] = {"us": us, "them": them, "ok": ok}
    return {"opp": opp_name, "seed": seed, "seat": seat, **out}


def main():
    tasks = [(name, seed, seat)
             for name in OPPONENTS
             for seed in SEEDS
             for seat in (0, 1)]
    with mp.Pool(min(10, mp.cpu_count())) as pool:
        results = pool.map(_game, tasks)

    print(f"{'opponent':20s} {'v7 margin':>10s} {'v8 margin':>10s}  winner")
    v7_wins = v8_wins = 0
    for name in OPPONENTS:
        rows = [r for r in results if r["opp"] == name]
        m7 = sum(r["v7"]["us"] - r["v7"]["them"] for r in rows) / len(rows)
        m8 = sum(r["v8"]["us"] - r["v8"]["them"] for r in rows) / len(rows)
        err7 = sum(1 for r in rows if not r["v7"]["ok"])
        err8 = sum(1 for r in rows if not r["v8"]["ok"])
        if m8 > m7:
            v8_wins += 1
        else:
            v7_wins += 1
        print(f"{name:20s} {m7:>10,.0f} {m8:>10,.0f}  "
              f"{'v8' if m8 > m7 else 'v7'} (err {err7}/{err8})")
    print(f"\nv8 better on {v8_wins}/{v8_wins + v7_wins} opponents")


if __name__ == "__main__":
    main()
