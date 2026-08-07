"""Build the premium-SELL hazard table from current-meta traces (C).

Aggregates SELL events per step across the top teams' tapes in
routes/meta_routes/ into a boatlee-style prior:

    {step: [[item, probability, median_qty, support], ...]}

probability = fraction of tapes with a premium SELL of `item` at `step`;
median_qty across those tapes; support = tape count. Only items with
support >= 2 and probability >= min_prob are kept.

Run: python3 agent/build_hazard.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from meta_pool import load_all

PREMIUM = ("STRAWBERRY", "MELON", "MILK", "WOOL")
OUT = pathlib.Path(__file__).parent / "routes" / "gold_hazard.json"
MIN_PROB = 0.3
MIN_SUPPORT = 2


def main():
    tapes = load_all()
    n = len(tapes)
    print(f"aggregating premium SELLs from {n} meta tapes")
    per_step = {}
    for entry in tapes:
        for step, action in enumerate(entry["tape"]):
            for order in action.get("market") or []:
                if len(order) >= 3 and order[0] == "SELL" and order[1] in PREMIUM:
                    per_step.setdefault(step, []).append((order[1], max(0, int(order[2]))))
    hazard = {}
    for step in range(719):
        rows = []
        events = per_step.get(step) or []
        for item in PREMIUM:
            qty_list = [q for it, q in events if it == item]
            support = len(qty_list)
            prob = support / n
            if support < MIN_SUPPORT or prob < MIN_PROB:
                continue
            rows.append([item, round(prob, 3), int(sorted(qty_list)[len(qty_list) // 2]),
                         support])
        if rows:
            hazard[str(step)] = rows
    OUT.write_text(json.dumps(hazard))
    cells = sum(len(v) for v in hazard.values())
    items = {r[0] for v in hazard.values() for r in v}
    steps = sorted(int(k) for k in hazard)
    print(f"saved {OUT}: {len(hazard)} steps with hazards, {cells} cells, "
          f"items {sorted(items)}, step range {steps[0]}-{steps[-1]}")
    for k in sorted(hazard, key=int):
        print(f"  step {k:>3}: " + ", ".join(f"{r[0]} p={r[1]} q={r[2]} n={r[3]}"
                                             for r in hazard[k]))


if __name__ == "__main__":
    main()
