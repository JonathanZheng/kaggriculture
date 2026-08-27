"""Learn opponent-family sell profiles from the ladder replay corpus.

For each family (herd + sell-fingerprint cluster): the premium items' typical
first-sell step, the dump steps (top single-step batches), and the daily
pattern. Used by the v12 market-manipulation layer to predict the opponent's
imminent dumps from public state.

Usage: python3 agent/learn_family_profiles.py [--json out]
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPLAY = Path(__file__).parent.parent / "replay"
PREMIUM = ("STRAWBERRY", "MILK", "WOOL", "MELON", "FERTILIZER", "WHEAT")


def herd_of(replay, seat):
    obs = replay["steps"][-1][seat].get("observation", {}) or {}
    farms = obs.get("farms", []) or []
    if seat >= len(farms):
        return 0, 0
    cows = sheep = 0
    for row in farms[seat].get("tiles", []) or []:
        for tile in row if isinstance(row, list) else [row]:
            if isinstance(tile, dict):
                a = tile.get("animal")
                cows += int(a == "COW")
                sheep += int(a == "SHEEP")
    return cows, sheep


def sells(replay, seat):
    out = []
    for t, state in enumerate(replay.get("steps", [])):
        if not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        action = entry.get("action", {}) or {}
        step_sells = Counter()
        for o in action.get("market", []) or []:
            if o and len(o) >= 3 and o[0] == "SELL":
                try:
                    step_sells[o[1]] += int(o[2])
                except (TypeError, ValueError):
                    pass
        if step_sells:
            out.append((t, step_sells))
    return out


def profile_for(replay, seat):
    """Per-item: first sell step, top-5 dump (step, qty), total qty."""
    s = sells(replay, seat)
    first = {}
    dumps = defaultdict(list)
    totals = Counter()
    for t, step in s:
        for item, qty in step.items():
            first.setdefault(item, t)
            dumps[item].append((qty, t))
            totals[item] += qty
    prof = {}
    for item in PREMIUM:
        if item not in totals:
            continue
        top = sorted(dumps[item], reverse=True)[:5]
        prof[item] = {
            "first": first[item],
            "total": totals[item],
            "top": [[q, t] for q, t in top],
        }
    return prof


def main():
    clusters = defaultdict(list)
    for p in sorted(REPLAY.glob("*.json")):
        if not p.stem.isdigit():
            continue
        try:
            r = json.loads(p.read_text())
        except Exception:
            continue
        if len(r.get("steps", [])) < 719:
            continue
        names = (r.get("info") or {}).get("TeamNames", [])
        if len(names) < 2:
            continue
        # every non-ours seat contributes an opponent profile
        for seat in (0, 1):
            if not names[seat] or "Jonathan Zheng" in names[seat]:
                continue
            cows, sheep = herd_of(r, seat)
            prof = profile_for(r, seat)
            if not prof:
                continue
            fert = prof.get("FERTILIZER", {}).get("total", 0)
            straw = prof.get("STRAWBERRY", {}).get("total", 0)
            milk = prof.get("MILK", {}).get("total", 0)
            wool = prof.get("WOOL", {}).get("total", 0)
            # family key: herd class + fert/straw profile
            if cows >= 13 and sheep <= 2:
                fam = "cow-max"
            elif sheep >= 10:
                fam = "sheep-ranch"
            elif cows >= 10 and straw >= 350 and milk >= 300:
                fam = "C11S4-premium"
            elif fert >= 2700:
                fam = "new-3Q"
            elif fert >= 1600 and wool >= 240:
                fam = "kawashigi"
            elif straw >= 250 and fert >= 250 and milk >= 300:
                fam = "C8S4-elzandi"
            elif fert >= 200 and milk >= 250:
                fam = "E279"
            elif fert < 300 and milk < 300:
                fam = "wheat/other"
            else:
                fam = "other"
            clusters[fam].append((p.stem, names[seat], prof))

    out = {}
    for fam, rows in sorted(clusters.items()):
        if len(rows) < 2:
            continue
        # aggregate: median first-step, median top-batch step+size, mean total
        agg = {}
        for item in PREMIUM:
            firsts = [r[2][item]["first"] for r in rows if item in r[2]]
            if not firsts:
                continue
            firsts.sort()
            tops = sorted(
                (r[2][item]["top"] for r in rows if item in r[2]),
                key=lambda tp: -tp[0][0],
            )
            top = tops[0][0] if tops else [0, 0]
            totals = [r[2][item]["total"] for r in rows if item in r[2]]
            totals.sort()
            agg[item] = {
                "first_median": firsts[len(firsts) // 2],
                "first_range": (firsts[0], firsts[-1]),
                "total_median": totals[len(totals) // 2],
                "top_batch": top,
            }
        out[fam] = {"n": len(rows), "examples": rows[0][1], "items": agg}
        print(f"== {fam} (n={len(rows)}, e.g. {rows[0][1][:18]})")
        for item, a in agg.items():
            print(f"   {item:<12} first {a['first_median']:>4} (r {a['first_range']}) "
                  f"top {a['top_batch'][0]:>4}@{a['top_batch'][1]:>4} total {a['total_median']:>6}")
    if "--json" in sys.argv:
        Path("agent/routes/family_profiles.json").parent.mkdir(exist_ok=True)
        Path("agent/routes/family_profiles.json").write_text(
            json.dumps(out, indent=1))
        print("wrote agent/routes/family_profiles.json")


if __name__ == "__main__":
    main()
