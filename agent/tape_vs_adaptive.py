"""Tape-vs-adaptive discriminator: cross-game schedule consistency per team.

A pure tape replays the SAME (step,item,qty) sell schedule every game.
An adaptive agent's schedule varies with market conditions.

Metrics per (team, item), across that team's games:
- sell_units: total units sold per game (variance across games => adaptive)
- step_jaccard: Jaccard similarity of sell-step sets (1.0 = identical schedule)
- qty_corr: correlation between sell qty and trailing price level (adaptive signal)
- buy_wheat: total BUY_PRODUCT WHEAT units per game + price at buy time

Also dumps, for the responsive wing (heavy wheat buyers), the buy-price
distribution vs the wheat price distribution overall.
"""
import json
import math
from pathlib import Path

DATA = Path("kaggriculture-data/episodes/pulled")


def load_episode(eid):
    path = DATA / eid if str(eid).endswith(".json") else DATA / f"{eid}.json"
    if not path.exists():
        return None
    return json.load(open(path))


def events_for(replay, seat):
    sells, buys = [], []
    steps = replay.get("steps", [])
    for t, state in enumerate(steps):
        if not state or seat >= len(state):
            continue
        entry = state[seat]
        if not isinstance(entry, dict):
            continue
        obs = entry.get("observation", {}) or {}
        prices = ((obs.get("market") or {}).get("prices") or {})
        action = entry.get("action", {}) or {}
        for order in action.get("market", []) or []:
            if len(order) < 3:
                continue
            kind, item = order[0], order[1]
            try:
                qty = int(order[2])
            except (TypeError, ValueError):
                continue
            if kind == "SELL":
                sells.append({"step": t, "item": item, "qty": qty,
                              "price": prices.get(item)})
            elif kind == "BUY_PRODUCT":
                buys.append({"step": t, "item": item, "qty": qty,
                             "price": prices.get(item)})
    return sells, buys


def main():
    episodes = sorted(p.name for p in DATA.glob("*.json"))
    per_team = {}
    for name in episodes:
        replay = load_episode(name)
        if not replay:
            continue
        teams = (replay.get("info", {}) or {}).get("TeamNames", [None, None])
        for seat in (0, 1):
            sells, buys = events_for(replay, seat)
            team = teams[seat] if seat < len(teams) else None
            if not team:
                continue
            entry = per_team.setdefault(team, {"games": []})
            entry["games"].append({
                "episode": name, "sells": sells, "buys": buys,
            })

    print(f"{'team':<24} {'n':>2} {'units_sell_cv':>13} {'step_jaccard':>12} {'qty-px corr':>11} {'wheat_buys':>10}")
    for team, entry in sorted(per_team.items(), key=lambda kv: -len(kv[1]["games"])):
        games = entry["games"]
        if len(games) < 2:
            continue
        per_item = {}
        for g in games:
            by_item = {}
            for s in g["sells"]:
                by_item.setdefault(s["item"], []).append(s)
        # build properly
        items = {}
        for g in games:
            for s in g["sells"]:
                items.setdefault(s["item"], []).append(g)
        # per item: units per game + step sets
        unit_cvs, jaccards, qty_corrs = [], [], []
        for item in items:
            unit_lists = []
            step_sets = []
            qty_px = []
            for g in games:
                rows = [s for s in g["sells"] if s["item"] == item]
                units = sum(s["qty"] for s in rows)
                unit_lists.append(units)
                step_sets.append(set(s["step"] for s in rows))
                for s in rows:
                    if s["price"] is not None:
                        qty_px.append((s["qty"], s["price"]))
            if len(unit_lists) >= 2 and sum(unit_lists) > 0:
                mean = sum(unit_lists) / len(unit_lists)
                var = sum((u - mean) ** 2 for u in unit_lists) / len(unit_lists)
                unit_cvs.append(math.sqrt(var) / mean if mean else 0)
            pairs = [(a, b) for i, a in enumerate(step_sets)
                     for b in step_sets[i + 1:]]
            if pairs:
                j = [len(a & b) / len(a | b) if a | b else 1.0 for a, b in pairs]
                jaccards.append(sum(j) / len(j))
            if len(qty_px) >= 10:
                mx = sum(q for q, _ in qty_px) / len(qty_px)
                my = sum(p for _, p in qty_px) / len(qty_px)
                cov = sum((q - mx) * (p - my) for q, p in qty_px)
                vx = sum((q - mx) ** 2 for q, _ in qty_px)
                vy = sum((p - my) ** 2 for _, p in qty_px)
                if vx > 0 and vy > 0:
                    qty_corrs.append(cov / math.sqrt(vx * vy))
        # wheat buys per game
        wheat_per_game = []
        for g in games:
            wheat_per_game.append(sum(b["qty"] for b in g["buys"] if b["item"] == "WHEAT"))
        mean_w = sum(wheat_per_game) / len(wheat_per_game) if wheat_per_game else 0
        cv = (unit_cvs and round(sum(unit_cvs) / len(unit_cvs), 2)) or None
        jac = (jaccards and round(sum(jaccards) / len(jaccards), 3)) or None
        corr = (qty_corrs and round(sum(qty_corrs) / len(qty_corrs), 2)) or None
        print(f"{team:<24} {len(games):>2} {str(cv):>13} {str(jac):>12} {str(corr):>11} {mean_w:>10.0f}")


if __name__ == "__main__":
    main()
