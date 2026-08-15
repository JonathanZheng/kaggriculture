"""Analyze all OUR ladder games in the replay cache.

For every replay containing 'Jonathan Zheng Jiahao': game result, margin,
opponent, engine version. Aggregates per opponent and ranks the worst losses.

Run: python3 agent/analyze_our_games.py
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

REPLAYS = Path("replay")
OURS = "Jonathan Zheng Jiahao"


def games():
    out = []
    for p in sorted(REPLAYS.glob("*.json")):
        if p.name in ("new_top_manifest.json",):
            continue
        # pre-filter: TeamNames lives in the info block near the file head
        try:
            with open(p, "rb") as f:
                head = f.read(1_000_000)
        except Exception:  # noqa: BLE001
            continue
        if OURS.encode() not in head:
            continue
        try:
            r = json.load(open(p))
        except Exception:  # noqa: BLE001
            continue
        names = (r.get("info") or {}).get("TeamNames", [])
        if OURS not in names:
            continue
        steps = r.get("steps", [])
        if len(steps) < 719:
            continue
        rewards = [s.get("reward") for s in steps[-1]]
        seat = names.index(OURS)
        opp = names[1 - seat]
        ours_bank = rewards[seat]
        opp_bank = rewards[1 - seat]
        out.append({
            "episode": p.stem, "opponent": opp, "seat": seat,
            "ours_bank": ours_bank, "opp_bank": opp_bank,
            "margin": ours_bank - opp_bank,
            "win": ours_bank > opp_bank,
            "ver": r.get("module_version"),
        })
    return out


def main():
    g = games()
    print(f"{len(g)} our games in cache\n")
    by_opp = defaultdict(list)
    for x in g:
        by_opp[x["opponent"]].append(x)
    print(f"{'opponent':<28} {'W':>3} {'L':>3} {'T':>3} {'win%':>5} {'margin':>9} "
          f"{'our_bank':>9} {'opp_bank':>9}")
    rows = []
    for opp, xs in by_opp.items():
        w = sum(1 for x in xs if x["win"])
        t = sum(1 for x in xs if x["margin"] == 0)
        m = sum(x["margin"] for x in xs) / len(xs)
        ob = sum(x["ours_bank"] for x in xs) / len(xs)
        opb = sum(x["opp_bank"] for x in xs) / len(xs)
        rows.append((opp, len(xs), w, t, m, ob, opb))
    for opp, n, w, t, m, ob, opb in sorted(rows, key=lambda r: r[4]):
        print(f"{opp:<28} {w:>3} {n-w-t:>3} {t:>3} {w/n:>5.0%} {m:>9,.0f} {ob:>9,.0f} {opb:>9,.0f}")
    losses = sorted((x for x in g if not x["win"]), key=lambda x: x["margin"])
    print(f"\nWORST 15 LOSSES:")
    for x in losses[:15]:
        print(f"  ep {x['episode']} vs {x['opponent']:<28} {x['ours_bank']:>8,.0f}-{x['opp_bank']:>8,.0f} "
              f"({x['margin']:+,.0f}) seat{x['seat']} ver {x['ver']}")
    print(f"\noverall: {sum(1 for x in g if x['win'])}/{len(g)} "
          f"({sum(1 for x in g if x['win'])/len(g):.0%}) "
          f"mean margin {sum(x['margin'] for x in g)/len(g):+,.0f}")
    # engine versions
    print("versions:", dict(Counter(x["ver"] for x in g)))


if __name__ == "__main__":
    main()
