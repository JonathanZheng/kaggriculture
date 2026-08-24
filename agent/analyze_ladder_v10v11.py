"""Analyse v10/v11 ladder losses with the current meta (Aug-24 pull).

For each submission (v10, v11): classify all pulled games by opponent family,
report W/L + margins, then for losses: per-item revenue attribution, the
fertilizer race, and the premium first-sell timing shift.

Usage: python3 agent/analyze_ladder_v10v11.py
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPLAY = Path(__file__).parent.parent / "replay"
OURS = "Jonathan Zheng"
PREMIUM = {"MELON", "MILK", "STRAWBERRY", "WOOL"}

FAMILIES = {
    "new-3Q(2932fert)": ((2932, 856, 279, 274, 120, 72), 350),
    "E279(ours)": ((1906, 1138, 320, 254, 150, 120), 120),
    "kawashigi-C6S8": ((1735, 1465, 189, 255, 271, 120), 120),
    "C8S4-elzandi": ((300, 479, 320, 300, 154, 126), 90),
    "C9S4-farmville": ((235, 455, 241, 286, 132, 114), 90),
    "wool-ranch": ((0, 0, 0, 0, 300, 0), 400),
    "adaptive": ((0, 0, 0, 0, 0, 0), 800),
}


def classify(sells):
    vec = tuple(sells.get(i, 0) for i in ("FERTILIZER", "WHEAT", "MILK",
                                          "STRAWBERRY", "WOOL", "MELON"))
    best, best_d = "?", 10 ** 9
    for name, (proto, tol) in FAMILIES.items():
        if name == "adaptive":
            continue
        d = sum(abs(a - b) for a, b in zip(vec, proto))
        if d < best_d:
            best, best_d = name, d
    if best_d < 1200:
        return best
    # adaptive = sells spread across basins, no single family dominant
    top = max(vec)
    spread = sum(1 for v in vec if v > 0.25 * top)
    return f"adaptive({best_d})" if spread >= 5 else f"other({best_d})"


def signature(replay, seat):
    steps = replay.get("steps", [])
    sells = Counter()
    buys = Counter()
    hires = 0
    farm = Counter()
    first_sell = {}
    for t, state in enumerate(steps):
        if not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        action = entry.get("action", {}) or {}
        for o in action.get("market", []) or []:
            if not o:
                continue
            kind = o[0]
            if kind == "HIRE":
                hires += 1
                continue
            if len(o) < 2:
                continue
            if kind == "SELL":
                try:
                    sells[o[1]] += int(o[2])
                    first_sell.setdefault(o[1], t)
                except (TypeError, ValueError):
                    pass
            elif kind == "BUY_PRODUCT":
                try:
                    buys[o[1]] += int(o[2])
                except (TypeError, ValueError):
                    pass
        for key in ("farmer", "hands"):
            for a in action.get(key, []) or []:
                if isinstance(a, list) and a:
                    farm[a[0]] += 1
    obs = steps[-1][seat].get("observation", {}) or {}
    cows = sheep = 0
    farms = obs.get("farms", []) or []
    if seat < len(farms):
        for row in farms[seat].get("tiles", []) or []:
            for tile in row if isinstance(row, list) else [row]:
                if isinstance(tile, dict):
                    a = tile.get("animal")
                    cows += int(a == "COW")
                    sheep += int(a == "SHEEP")
    return {"sells": dict(sells), "buys": dict(buys), "hires": hires,
            "farm": dict(farm), "cows": cows, "sheep": sheep,
            "first_sell": first_sell,
            "bank": (steps[-1][seat].get("reward") if steps else 0)}


def attribution(replay, seat):
    steps = replay["steps"]
    rev = Counter()
    prices = {}
    for t, state in enumerate(steps):
        if not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        obs = entry.get("observation", {}) or {}
        prices = dict((obs.get("market") or {}).get("prices") or {})
        for o in (entry.get("action", {}) or {}).get("market", []) or []:
            if len(o) >= 3 and o[0] == "SELL":
                try:
                    rev[o[1]] += int(o[2]) * float(prices.get(o[1], 0) or 0)
                except (TypeError, ValueError):
                    pass
    return dict(rev)


def fert_filled(replay, seat):
    """Filled fertilizer = COLLECT_FERTILIZER actions (1 unit each)."""
    steps = replay.get("steps", [])
    n = 0
    for state in steps:
        if not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        action = entry.get("action", {}) or {}
        for key in ("farmer", "hands"):
            for a in action.get(key, []) or []:
                if isinstance(a, list) and a and a[0] == "COLLECT_FERTILIZER":
                    n += 1
    return n


def main():
    v11 = set(open("/tmp/v11_eps.txt").read().split())
    v10 = set(open("/tmp/v10_eps.txt").read().split())
    games = []
    files = [p for p in REPLAY.glob("*.json") if p.stem.isdigit()]
    for p in sorted(files, key=lambda p: -int(p.stem)):
        if p.stem not in v11 and p.stem not in v10:
            continue
        try:
            r = json.loads(p.read_text())
        except Exception:
            continue
        if len(r.get("steps", [])) < 719:
            continue
        names = (r.get("info") or {}).get("TeamNames", [])
        if len(names) < 2 or not any(OURS in n for n in names):
            continue
        seat = next(i for i, n in enumerate(names) if OURS in n)
        games.append((p.stem, r, seat, "v11" if p.stem in v11 else "v10"))

    for tag in ("v10", "v11"):
        subset = [g for g in games if g[3] == tag]
        wins = losses = 0
        margins = []
        fams = Counter()
        print(f"\n===== {tag} ({len(subset)} games) =====")
        for ep, r, seat, _ in subset:
            us, op = signature(r, seat), signature(r, 1 - seat)
            m = us["bank"] - op["bank"]
            margins.append(m)
            w = m > 0
            wins += int(w)
            losses += int(not w)
            fam = classify(op["sells"])
            fams[(fam, "W" if w else "L")] += 1
            print(f"ep {ep} {r.get('info',{}).get('TeamNames',['?','?'])[1-seat][:22]:<24} "
                  f"m {m:+,.0f} {'W' if w else 'L'}  opp C{op['cows']}S{op['sheep']} "
                  f"fam={fam}")
        print(f"\n{tag}: {wins}W-{losses}L  mean {sum(margins)/len(margins):+,.0f}")
        for (fam, res), n in sorted(fams.items()):
            print(f"  {fam:<24} {res}: {n}")

        print(f"\n---- {tag} LOSSES deep ----")
        for ep, r, seat, _ in subset:
            us, op = signature(r, seat), signature(r, 1 - seat)
            m = us["bank"] - op["bank"]
            if m > 0:
                continue
            fam = classify(op["sells"])
            rv0, rv1 = attribution(r, seat), attribution(r, 1 - seat)
            revgap = sum(rv0.values()) - sum(rv1.values())
            f0, f1 = fert_filled(r, seat), fert_filled(r, 1 - seat)
            shifts = {
                k: op["first_sell"].get(k, 9999) - us["first_sell"].get(k, 9999)
                for k in PREMIUM
                if op["first_sell"].get(k, 9999) < 9999 and us["first_sell"].get(k, 9999) < 9999
            }
            us_units = "/".join(f"{k}:{v}" for k, v in sorted(us["sells"].items(), key=lambda kv: -kv[1])[:5])
            op_units = "/".join(f"{k}:{v}" for k, v in sorted(op["sells"].items(), key=lambda kv: -kv[1])[:5])
            print(f"ep {ep} [{fam}] m {m:+,.0f} revGap {revgap:+,.0f} "
                  f"fertF {f0}vs{f1} C{us['cows']}S{us['sheep']} vs C{op['cows']}S{op['sheep']}")
            print(f"   sell-first-step shifts (opp-ours, + = opp later): {shifts}")
            print(f"   us  : {us_units}")
            print(f"   opp : {op_units}")
            top0 = sorted(rv0.items(), key=lambda kv: -kv[1])[:5]
            top1 = sorted(rv1.items(), key=lambda kv: -kv[1])[:5]
            print("   rev us: " + "  ".join(f"{k} {v:,.0f}" for k, v in top0))
            print("   rev op: " + "  ".join(f"{k} {v:,.0f}" for k, v in top1))


if __name__ == "__main__":
    main()
