"""Robustness screen for current-meta tapes (run as a FILE — mp.Pool spawn).

Classifies each route in routes/meta_routes/ as ROBUST or fragile by playing the
live RouteAgent (repairs on) vs `pass` on fixed seeds. Fragile tapes collapse
open-loop (~5k banks); only robust tapes are representative live opponents.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from meta_pool import load_all, robustness_screen

OUT = pathlib.Path(__file__).parent / "routes" / "meta_screen.json"


def main():
    seeds = (90288225, 90289073, 90286817)
    entries = load_all()
    print(f"screening {len(entries)} tapes vs pass on seeds {seeds} ...")
    result = robustness_screen(entries, seeds, threshold=60_000)
    OUT.write_text(json.dumps(result, indent=2))
    for r in result:
        flag = "ROBUST" if r["robust"] else "fragile"
        rating = r["rating"] if r["rating"] is not None else 0
        print(f"{flag:8s} {r['name']:12s} ep{r['episode_id']} rating={rating:.0f} "
              f"mean_vs_pass={r['mean_bank_vs_pass']:8.0f} banks={r['banks']}")
    n = sum(1 for r in result if r["robust"])
    print(f"\n{n}/{len(result)} robust -> live pool; fragile tapes stay counterfactual-only")
    print(f"saved -> {OUT}")


if __name__ == "__main__":
    main()
