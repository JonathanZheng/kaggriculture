"""Cross-tape learning: compare the 6 kawashigi tapes to separate the fixed
skeleton from the state-driven maintenance rules.

For each tape: per-day hire/animals/lands/seed-buys/sells/wheat-buys and the
plant/weed/empty/unwatered state, plus the crop mix and sell start days.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

GAMES = [
    ("93263506", "source"),
    ("93186740", "Emile"),
    ("93167912", "uri"),
    ("93149711", "Mohamed"),
    ("93141393", "Jeki"),
    ("93133795", "Utkarsh"),
]


def load_tape(ep):
    raw = json.load(open(f"replay/{ep}.json"))
    names = raw["info"]["TeamNames"]
    kseat = names.index("\u30ab\u30ef\u30b7\u30ae")
    steps = raw["steps"]
    return [steps[i + 1][kseat]["action"] for i in range(len(steps) - 1)]


def summarize(ep, label):
    tape = load_tape(ep)
    raw = json.load(open(f"replay/{ep}.json"))
    names = raw["info"]["TeamNames"]
    kseat = names.index("\u30ab\u30ef\u30b7\u30ae")
    steps = raw["steps"]
    bank = raw["rewards"][kseat]

    totals = Counter()
    per_day = defaultdict(Counter)
    sells_start = {}
    plant_mix = Counter()
    buy_days = defaultdict(list)
    state = defaultdict(lambda: Counter())

    for i, act in enumerate(tape):
        day = i // 24
        d = per_day[day]
        for ua in [act.get("farmer")] + list(act.get("hands", [])):
            if ua:
                totals[ua[0]] += 1
                d[ua[0]] += 1
        for o in act.get("market", []):
            if o:
                key = "MKT:" + o[0]
                totals[key] += 1
                d[key] += 1
                if o[0] == "SELL" and o[1] not in sells_start:
                    sells_start[o[1]] = day
                if o[0] in ("BUY_ANIMAL", "BUY_LAND"):
                    buy_days[o[0]].append((day, o[1] if len(o) > 1 else ""))
                if o[0] == "PLANT" and len(o) > 1:
                    pass
        for ua in [act.get("farmer")] + list(act.get("hands", [])):
            if ua and ua[0] == "PLANT" and len(ua) > 1:
                plant_mix[ua[1]] += 1
        # state from the aligned obs
        obs = steps[i][kseat]["observation"]
        tiles = obs["farms"][kseat]["tiles"]
        n_p = n_w = n_e = 0
        for row in tiles:
            for t in row:
                if t is None:
                    n_e += 1
                elif isinstance(t, dict):
                    if t.get("kind") == "PLANT":
                        n_p += 1
                    elif t.get("kind") == "WEED":
                        n_w += 1
        state[day]["p"] += n_p
        state[day]["w"] += n_w
        state[day]["e"] += n_e

    print(f"\n=== {label:8s} ({ep}) bank {bank:,.0f} ===")
    print(" totals:", dict(totals.most_common(24)))
    print(" sells_start:", dict(sorted(sells_start.items())))
    print(" plant_mix:", dict(plant_mix))
    print(" animal/land buys:", {k: v for k, v in buy_days.items()})
    print(" hires/day:", [per_day[d]["MKT:HIRE"] for d in range(30)])
    print(" daily (d0-29): pl W P S BS BP | money")
    for d in range(30):
        dd = per_day[d]
        st = state[d]
        n = 24
        print(f"  d{d:2d} pl{st['p']//n:3d} wd{st['w']//n:3d} mt{st['e']//n:3d} "
              f"| W{dd['WATER']:3d} P{dd['PLANT']:3d} S{dd['MKT:SELL']:3d} "
              f"BS{dd['MKT:BUY_SEED']:3d} BP{dd['MKT:BUY_PRODUCT']:3d} "
              f"F{dd['FERTILIZE']:3d} D{dd['DIG']:3d}")


if __name__ == "__main__":
    for ep, label in GAMES:
        summarize(ep, label)
