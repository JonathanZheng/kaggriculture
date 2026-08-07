"""Final validation of the shipped agent/main.py vs all decoded opponents.
10 seeds x both seats, parallel."""
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from roundrobin import _init_worker, _load_cached, _worker

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401]

if __name__ == "__main__":
    main_path = str(pathlib.Path(__file__).parent / "main.py")
    opp_dir = pathlib.Path(__file__).parent / "opponents"
    opps = sorted(str(p) for p in opp_dir.glob("*_main.py"))

    tasks = [("module", main_path, opp, seed, seat)
             for opp in opps for seed in SEEDS for seat in (0, 1)]
    print(f"validating main.py vs {len(opps)} opponents, {len(tasks)} games")

    t0 = time.time()
    with mp.Pool(processes=max(1, mp.cpu_count() - 1), initializer=_init_worker) as pool:
        results = pool.map(_worker, tasks)
    wall = time.time() - t0

    idx = 0
    totals = {"games": 0, "wins": 0, "margins": [], "errors": 0}
    for opp in opps:
        name = pathlib.Path(opp).stem
        rows = []
        for _s in SEEDS:
            rows.append(results[idx]); idx += 1
            rows.append(results[idx]); idx += 1
        wins = sum(1 for r in rows if r["win"])
        margins = [r["margin"] for r in rows if r["margin"] != -10**9]
        errs = sum(1 for r in rows if r.get("error"))
        print(f"vs {name:14} {wins:2}-{len(rows)-wins:2} "
              f"mean_margin {sum(margins)/len(margins):+,.0f} errors {errs}")
        totals["games"] += len(rows); totals["wins"] += wins
        totals["margins"] += margins; totals["errors"] += errs

    print(f"\nTOTAL: {totals['wins']}/{totals['games']} "
          f"({totals['wins']/totals['games']:.1%}) "
          f"mean_margin {sum(totals['margins'])/len(totals['margins']):+,.0f} "
          f"errors {totals['errors']} | {wall:.0f}s")
