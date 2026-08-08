"""Deep-dive on the adaptive wing (Seb, sleepyai, Agent 33, Wufang, カワシギ...).

Questions:
1. Are their premium sells priced near local peaks (market-adaptive)?
2. Do they sell AFTER opponent price drops (post-dump reaction)?
3. Do they preempt (sell before an imminent crash)?
4. Do their wheat buys trigger on low wheat prices?
"""
import json
import math
from pathlib import Path

DATA = Path("kaggriculture-data/episodes/pulled")
PREMIUM = ("STRAWBERRY", "MELON", "MILK", "WOOL", "WHEAT", "CARROT", "TOMATO", "EGG", "FERTILIZER")


def load_episode(eid):
    path = DATA / eid if str(eid).endswith(".json") else DATA / f"{eid}.json"
    return json.load(open(path)) if path.exists() else None


def trace(episode, seat):
    """Full per-step: prices, our orders, opp orders, own farm tile summary."""
    steps = episode["steps"]
    out = []
    for t, state in enumerate(steps):
        if not state or seat >= len(state):
            out.append(None)
            continue
        entry = state[seat]
        obs = entry.get("observation", {}) or {}
        prices = dict(((obs.get("market") or {}).get("prices") or {}))
        our = entry.get("action", {}) or {}
        opp_entry = state[1 - seat]
        opp = (opp_entry.get("action", {}) or {}) if isinstance(opp_entry, dict) else {}
        out.append({
            "t": t,
            "prices": prices,
            "our_orders": list(our.get("market") or []),
            "opp_orders": list(opp.get("market") or []),
        })
    return out


def analyze_team(team, episodes, window=12):
    """Aggregate sell-price-position and dump-avoidance metrics."""
    peak_pos, post_dump, pre_crash_avoided, total = [], [], [], 0
    for eid in episodes:
        replay = load_episode(eid)
        if not replay:
            continue
        teams = (replay.get("info", {}) or {}).get("TeamNames", [None, None])
        if team not in teams:
            continue
        seat = teams.index(team)
        tr = trace(replay, seat)
        for s in tr:
            if not s:
                continue
            for order in s["our_orders"]:
                if len(order) < 3 or order[0] != "SELL":
                    continue
                item = order[1]
                try:
                    qty = int(order[2])
                except (TypeError, ValueError):
                    continue
                if qty <= 0 or item not in PREMIUM:
                    continue
                t = s["t"]
                px_now = s["prices"].get(item)
                if px_now is None:
                    continue
                # price position in trailing window
                lo, hi = max(0, t - window), t
                vals = [tr[x]["prices"].get(item) for x in range(lo, hi + 1) if tr[x]]
                vals = [v for v in vals if v is not None]
                if len(vals) >= 5:
                    mn, mx = min(vals), max(vals)
                    if mx > mn:
                        peak_pos.append((px_now - mn) / (mx - mn))
                # future crash check: min price in next 12 steps
                future = [tr[x]["prices"].get(item) for x in range(t + 1, min(719, t + 1 + window)) if tr[x]]
                future = [v for v in future if v is not None]
                if future and px_now > 1:
                    drop = (px_now - min(future)) / px_now
                    pre_crash_avoided.append(drop)
                # opponent dump in prior 3 steps?
                opp_dump = False
                for x in range(max(0, t - 3), t):
                    if tr[x]:
                        for o in tr[x]["opp_orders"]:
                            if len(o) >= 3 and o[0] == "SELL" and o[1] == item:
                                opp_dump = True
                post_dump.append(1.0 if opp_dump else 0.0)
                total += 1
    n = total or 1
    mean_pp = sum(peak_pos) / len(peak_pos) if peak_pos else None
    frac_post = sum(post_dump) / len(post_dump) if post_dump else None
    crashes = [d for d in pre_crash_avoided if d >= 0.2]
    print(f"{team:<20} sells={total:>3} peak_pos={mean_pp if mean_pp is None else round(mean_pp, 2)} "
          f"post_dump={frac_post if frac_post is None else round(frac_post, 2)} "
          f"crashes_avoided(>=20% drop ahead)={len(crashes)}/{len(pre_crash_avoided)} "
          f"max_ahead_drop={round(max(pre_crash_avoided, default=0), 2)}")
    return {"sells": total, "peak_pos": mean_pp, "post_dump": frac_post,
            "avoided": len(crashes), "ahead": len(pre_crash_avoided)}


def buy_price_analysis(team, episodes):
    """Are wheat buys price-triggered? Compare buy-price distribution to sell-price distribution."""
    buy_px, sell_px = [], []
    for eid in episodes:
        replay = load_episode(eid)
        if not replay:
            continue
        teams = (replay.get("info", {}) or {}).get("TeamNames", [None, None])
        if team not in teams:
            continue
        seat = teams.index(team)
        tr = trace(replay, seat)
        for s in tr:
            if not s:
                continue
            for order in s["our_orders"]:
                if len(order) < 3:
                    continue
                kind, item = order[0], order[1]
                px = s["prices"].get(item)
                if px is None:
                    continue
                if kind == "BUY_PRODUCT" and item == "WHEAT":
                    buy_px.append(px)
                elif kind == "SELL" and item == "WHEAT":
                    sell_px.append(px)
    if not buy_px or not sell_px:
        print(f"{team:<20} (no wheat buy+sell data)")
        return
    bm = sum(buy_px) / len(buy_px)
    sm = sum(sell_px) / len(sell_px)
    print(f"{team:<20} wheat buy@mean={bm:.1f} (n={len(buy_px)})  sell@mean={sm:.1f} (n={len(sell_px)}) "
          f"buy_below_sell={sum(1 for b in buy_px if b < sm) / len(buy_px):.0%}")


def main():
    focus = ["Seb (allegedly)", "╰┈➤ˎˊ˗ www.sleepyai.org", "Agent 33", "morality0707",
             "Wufang Hong", "カワシギ", "Ueddy", "Kaileh57", "Jince", "kakuteki",
             "BHackers", "Winter Lamb"]
    episodes = sorted(p.name for p in DATA.glob("*.json"))
    by_team = {}
    for name in episodes:
        replay = load_episode(name)
        if not replay:
            continue
        teams = (replay.get("info", {}) or {}).get("TeamNames", [None, None])
        for t in teams:
            if t in focus:
                by_team.setdefault(t, []).append(name)
    print("== SELL positioning (peak_pos 0.5 = price-blind; >0.6 = sells near local peaks) ==")
    for team in focus:
        eps = by_team.get(team)
        if eps:
            analyze_team(team, eps)
    print("\n== wheat BUY vs SELL prices ==")
    for team in ["Seb (allegedly)", "Ueddy", "Kaileh57", "Jince", "Jonathan Zheng Jiahao"]:
        eps = by_team.get(team)
        if eps:
            buy_price_analysis(team, eps)


if __name__ == "__main__":
    main()
