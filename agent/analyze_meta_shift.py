"""Meta-shift analysis: strategy signatures of the current field.

Signatures per (team, game): basin (animals/crops from public tiles), sell
mix (units + order counts), wheat buys, hires, bank. Compares:
  - NEW top-20 (2026-08-13 pulls, 40 games)
  - RECENT loss opponents (our in-play games, ep >= 92100000)
  - OLD meta (Aug-8 pulls: kakuteki/MohitRao/BHackers/DandanLi/...)

Run: python3 agent/analyze_meta_shift.py
"""
import json
from collections import Counter, defaultdict
from pathlib import Path

REPLAYS = Path("replay")
OURS = "Jonathan Zheng Jiahao"

CROP_TILES = {"WHEAT", "MELON", "STRAWBERRY", "CARROT", "TOMATO", "EGG"}


def signature(replay, seat):
    steps = replay.get("steps", [])
    sells = Counter()
    sell_orders = Counter()
    buys = Counter()
    hires = 0
    basin = Counter()
    for t, state in enumerate(steps):
        if not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        obs = entry.get("observation", {}) or {}
        action = entry.get("action", {}) or {}
        for order in action.get("market", []) or []:
            if not order:
                continue
            kind = order[0]
            if kind == "HIRE":
                hires += 1
                continue
            if len(order) < 2:
                continue
            item = order[1]
            if kind == "SELL":
                try:
                    sells[item] += int(order[2])
                except (TypeError, ValueError):
                    pass
                sell_orders[item] += 1
            elif kind == "BUY_PRODUCT":
                try:
                    buys[item] += int(order[2])
                except (TypeError, ValueError):
                    pass
            elif kind == "HIRE":
                hires += 1
        if t == len(steps) - 1:
            farms = obs.get("farms", []) or []
            if seat < len(farms):
                for row in farms[seat].get("tiles", []) or []:
                    for tile in row if isinstance(row, list) else [row]:
                        if not isinstance(tile, dict):
                            continue
                        for field in ("crop", "animal", "kind"):
                            v = str(tile.get(field, "")).upper()
                            if v:
                                basin[v] += 1
                                break
    return {
        "sell_units": dict(sells),
        "sell_orders": dict(sell_orders),
        "buys": dict(buys),
        "hires": hires,
        "basin": dict(basin),
        "bank": (steps[-1][seat].get("reward") if steps else 0),
    }


def load(name, seat):
    p = REPLAYS / f"{name}.json"
    if not p.exists():
        return None
    return json.load(open(p))


def fmt_sig(s):
    units = {k: v for k, v in sorted(s["sell_units"].items(), key=lambda kv: -kv[1])}
    basin = {k: v for k, v in sorted(s["basin"].items(), key=lambda kv: -kv[1])[:6]}
    buys = sum(s["buys"].values())
    top = "/".join(f"{k}:{v}" for k, v in list(units.items())[:5])
    btop = "/".join(f"{k}:{v}" for k, v in list(basin.items()))
    return (f"bank {s['bank']:>7,.0f} | sells {top} | basin {btop} "
            f"| hires {s['hires']} | wheat_buys {s['buys'].get('WHEAT', 0):,}")


def our_recent_games():
    """(episode, opponent_seat_info) for our in-play games (ep >= 92100000)."""
    out = []
    for p in sorted(REPLAYS.glob("*.json")):
        if p.name in ("new_top_manifest.json",):
            continue
        try:
            with open(p, "rb") as f:
                head = f.read(1_000_000)
        except Exception:  # noqa: BLE001
            continue
        if OURS.encode() not in head:
            continue
        eid = int(p.stem)
        if eid < 92100000:
            continue
        r = json.load(open(p))
        names = (r.get("info") or {}).get("TeamNames", [])
        if OURS not in names or len(r.get("steps", [])) < 719:
            continue
        seat = names.index(OURS)
        rewards = [s.get("reward") for s in r["steps"][-1]]
        out.append({
            "episode": p.stem, "opponent": names[1 - seat], "opp_seat": 1 - seat,
            "replay": r, "margin": rewards[seat] - rewards[1 - seat],
            "win": rewards[seat] > rewards[1 - seat],
        })
    return out


def new_top_games():
    man = json.load(open(REPLAYS / "new_top_manifest.json"))
    out = []
    for m in man:
        r = load(str(m["episode_id"]), 0)
        if not r:
            continue
        names = (r.get("info") or {}).get("TeamNames", [])
        seat = names.index(m["teams"][0]) if m["teams"] and m["teams"][0] in names else 0
        out.append({"team": m["name"], "replay": r, "seat": seat,
                    "episode": str(m["episode_id"])})
    return out


def old_meta_games():
    """Aug-8 fresh tapes: the teams' own seats from cached pulls (9086-9087)."""
    out = []
    for p in sorted(REPLAYS.glob("9086*.json")) + sorted(REPLAYS.glob("9087*.json")):
        r = json.load(open(p))
        names = (r.get("info") or {}).get("TeamNames", [])
        if not names:
            continue
        # pick the seat of whichever team is a known old-meta team
        known = [n for n in names if n not in (OURS,)]
        if not known:
            continue
        out.append({"team": known[0], "replay": r,
                    "seat": names.index(known[0]), "episode": p.stem})
    return out


def main():
    print("=" * 100)
    print("NEW TOP-20 (2026-08-13) — signatures")
    print("=" * 100)
    seen = set()
    for g in new_top_games():
        key = (g["team"], g["episode"])
        if key in seen:
            continue
        seen.add(key)
        s = signature(g["replay"], g["seat"])
        print(f"{g['team']:<22} {g['episode']} {fmt_sig(s)}")

    print()
    print("=" * 100)
    print("RECENT LOSS OPPONENTS (our in-play games, ep>=92100000) — sorted by margin")
    print("=" * 100)
    losses = sorted((g for g in our_recent_games() if not g["win"]),
                    key=lambda g: g["margin"])
    by_opp = {}
    for g in losses:
        by_opp.setdefault(g["opponent"], []).append(g)
    for opp, gs in sorted(by_opp.items(), key=lambda kv: min(g["margin"] for g in kv[1])):
        s = signature(gs[0]["replay"], gs[0]["opp_seat"])
        margins = ",".join(f"{g['margin']:+,.0f}" for g in gs)
        print(f"{opp:<28} n={len(gs)} ({margins}) {fmt_sig(s)}")

    print()
    print("=" * 100)
    print("OLD META (Aug-8 pulls, 9086-9087 episodes) — reference signatures")
    print("=" * 100)
    seen = set()
    for g in old_meta_games():
        key = (g["team"], g["episode"])
        if key in seen:
            continue
        seen.add(key)
        s = signature(g["replay"], g["seat"])
        print(f"{g['team']:<22} {g['episode']} {fmt_sig(s)}")


if __name__ == "__main__":
    main()
