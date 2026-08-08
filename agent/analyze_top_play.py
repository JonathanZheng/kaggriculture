"""Analyze top-team live gameplays for reactive/adaptive logic.

Questions answered per (team, episode):
1. Is the agent a pure tape? (byte-identical action schedules across seeds)
2. Are SELL timings fixed-schedule or price-adaptive?
3. Do SELLs correlate with local price peaks / opponent dumps (opponent coupling)?
4. Does the agent use BUY_PRODUCT reactively (feed insurance etc.)?
5. Does the agent respond to its OWN state (delayed sells, emergency sells)?

Run: python3 agent/analyze_top_play.py
"""
import json
import math
import os
import sys
from pathlib import Path

DATA = Path("kaggriculture-data/episodes/pulled")
PREMIUM = ("STRAWBERRY", "MELON", "MILK", "WOOL", "WHEAT", "CARROT", "TOMATO", "EGG", "FERTILIZER")


def load_episode(eid):
    path = DATA / eid if str(eid).endswith(".json") else DATA / f"{eid}.json"
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def events_for(replay, seat):
    """Extract per-step market order events and prices for one seat."""
    sells, buys = [], []
    prices_seen = {}
    steps = replay.get("steps", [])
    for t, state in enumerate(steps):
        if t >= len(steps) or not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        obs = entry.get("observation", {}) or {}
        market = obs.get("market", {}) or {}
        prices = market.get("prices", {}) or {}
        prices_seen[t] = dict(prices)
        action = entry.get("action", {}) or {}
        for order in action.get("market", []) or []:
            if len(order) < 3:
                continue
            kind, item, qty = order[0], order[1], order[2]
            try:
                qty = int(qty)
            except (TypeError, ValueError):
                continue
            if kind == "SELL":
                sells.append({"step": t, "item": item, "qty": qty,
                              "price": prices.get(item)})
            elif kind == "BUY_PRODUCT":
                buys.append({"step": t, "item": item, "qty": qty})
    return sells, buys, prices_seen


def tape_fingerprint(replay, seat):
    """Hash of farmer actions + market order types — same across seeds => tape."""
    steps = replay.get("steps", [])
    farm_part, market_part = [], []
    for t in range(0, len(steps), 8):
        state = steps[t]
        if t >= len(steps) or not state or seat >= len(state):
            break
        entry = state[seat]
        if not isinstance(entry, dict):
            break
        action = entry.get("action", {}) or {}
        farmer = action.get("farmer", [])
        farm_part.append((farmer[0] if farmer else "PASS"))
        market = tuple((o[0], o[1]) for o in (action.get("market") or []) if len(o) >= 2)
        market_part.append(market)
    return hash((tuple(farm_part), tuple(market_part)))


def sell_regularity(sells_by_item):
    """Fixed-schedule detector: inter-sell interval std / mean per item."""
    out = {}
    for item, steps in sells_by_item.items():
        if len(steps) < 3:
            out[item] = None
            continue
        gaps = [b - a for a, b in zip(steps, steps[1:])]
        mean = sum(gaps) / len(gaps)
        var = sum((g - mean) ** 2 for g in gaps) / len(gaps)
        out[item] = {"mean_gap": round(mean, 1), "cv": round(math.sqrt(var) / mean, 2) if mean else None}
    return out


def price_position(steps, item, window=12):
    """For a sell at step s: (price_s - min)/(max - min) over [s-window, s+window]."""
    pos = []
    for s, p in steps.items():
        if p.get(item) is None:
            continue
        lo, hi = max(0, s - window), min(719, s + window)
        vals = [steps.get(t, {}).get(item) for t in range(lo, hi + 1)]
        vals = [v for v in vals if v is not None]
        if len(vals) < 3:
            continue
        mn, mx = min(vals), max(vals)
        if mx - mn == 0:
            continue
        pos.append((p[item] - mn) / (mx - mn))
    return pos


def opponent_sells(replay, seat):
    other = 1 - seat
    out = []
    steps = replay.get("steps", [])
    for t, state in enumerate(steps):
        if t >= len(steps) or not state or other >= len(state):
            continue
        entry = state[other]
        if not isinstance(entry, dict):
            continue
        action = entry.get("action", {}) or {}
        for order in action.get("market", []) or []:
            if len(order) >= 3 and order[0] == "SELL":
                out.append({"step": t, "item": order[1],
                            "qty": int(order[2]) if str(order[2]).isdigit() else 0})
    return out


def coupling(sell_steps, opp_sell_steps, window=3):
    """Fraction of our sells within `window` steps after an opponent sell of same item."""
    opp_by_item = {}
    for o in opp_sell_steps:
        opp_by_item.setdefault(o["item"], []).append(o["step"])
    hits = total = 0
    for s in sell_steps:
        steps_list = opp_by_item.get(s["item"], [])
        total += 1
        if any(0 < s["step"] - os_ <= window for os_ in steps_list):
            hits += 1
    return hits / total if total else None


def analyze_episode(replay, name_by_seat):
    """Per-seat summary for one episode."""
    rows = []
    for seat in (0, 1):
        sells, buys, prices_seen = events_for(replay, seat)
        by_item = {}
        for s in sells:
            by_item.setdefault(s["item"], []).append(s["step"])
        reg = sell_regularity(by_item)
        pos = {}
        for item in by_item:
            p = price_position(prices_seen, item)
            pos[item] = round(sum(p) / len(p), 2) if p else None
        opp = opponent_sells(replay, seat)
        coup = {}
        for item in by_item:
            c = coupling([{"step": s, "item": item} for s in by_item[item]],
                         opp, window=3)
            if c is not None:
                coup[item] = round(c, 2)
        buy_items = {}
        for b in buys:
            buy_items[b["item"]] = buy_items.get(b["item"], 0) + b["qty"]
        fp = tape_fingerprint(replay, seat)
        rows.append({
            "seat": seat,
            "team": name_by_seat.get(seat),
            "sells": len(sells),
            "sell_by_item": {k: len(v) for k, v in by_item.items()},
            "regularity": reg,
            "price_pos": pos,
            "opp_coupling": coup,
            "buys": buy_items,
            "fingerprint": fp,
        })
    return rows


def main():
    episodes = sorted(p.name for p in DATA.glob("*.json"))
    print(f"{len(episodes)} pulled episodes\n")
    table = []
    for name in episodes:
        replay = load_episode(name)
        if not replay:
            continue
        info = replay.get("info", {}) or {}
        teams = info.get("TeamNames", [None, None]) or [None, None]
        name_by_seat = {i: t for i, t in enumerate(teams)}
        rows = analyze_episode(replay, name_by_seat)
        for r in rows:
            table.append({"episode": name, **r})

    # summarize per team
    by_team = {}
    for r in table:
        key = r["team"] or "?"
        by_team.setdefault(key, []).append(r)
    print(f"{'team':<18} {'n':>2} {'sells':>5} {'buys':>5} {'fixed?':>7} {'price_pos':>9} {'coupl':>5}  sell_mix")
    for team, rows in sorted(by_team.items(), key=lambda kv: -len(kv[1])):
        n = len(rows)
        sells = sum(r["sells"] for r in rows) / n
        buys = sum(sum(r["buys"].values()) for r in rows) / n
        fixed = sum(1 for r in rows if all(
            (v or {}).get("cv") is not None and v["cv"] < 0.15
            for k, v in r["regularity"].items() if v and r["sell_by_item"].get(k, 0) >= 3))
        price_pos = []
        for r in rows:
            for v in r["price_pos"].values():
                if v is not None:
                    price_pos.append(v)
        pp = round(sum(price_pos) / len(price_pos), 2) if price_pos else None
        coupl = []
        for r in rows:
            for v in r["opp_coupling"].values():
                if v is not None:
                    coupl.append(v)
        cp = round(sum(coupl) / len(coupl), 2) if coupl else None
        mix = {}
        for r in rows:
            for k, v in r["sell_by_item"].items():
                mix[k] = mix.get(k, 0) + v
        mix_s = "/".join(f"{k[:4]}:{v}" for k, v in sorted(mix.items(), key=lambda kv: -kv[1])[:4])
        print(f"{team:<18} {n:>2} {sells:>5.0f} {buys:>5.0f} {fixed:>2}/{n:<4} {str(pp):>9} {str(cp):>5}  {mix_s}")

    # fingerprint clustering: which teams are byte-identical tapes across games?
    print("\nFingerprint clusters (same schedule pattern = tape family):")
    clusters = {}
    for r in table:
        clusters.setdefault(r["fingerprint"], []).append(f"{r['episode']}(s{r['seat']},{r['team']})")
    for fp, members in sorted(clusters.items(), key=lambda kv: -len(kv[1])):
        if len(members) >= 2:
            print(f"  {len(members):>2} games: {', '.join(members[:4])}{'...' if len(members) > 4 else ''}")

    # sample detail for the top team with most games
    print("\nDETAIL (per-game, most-played team):")
    best_team = max(by_team, key=lambda t: len(by_team[t]))
    for r in by_team[best_team][:6]:
        print(f"  {r['episode']} s{r['seat']} sells={r['sell_by_item']} "
              f"price_pos={r['price_pos']} coup={r['opp_coupling']} buys={r['buys']}")


if __name__ == "__main__":
    main()
