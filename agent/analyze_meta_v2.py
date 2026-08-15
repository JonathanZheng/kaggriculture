"""Deep signature of the current top-of-ladder meta (2026-08-15 pulls).

For every (team, game) in a manifest: labour usage, land, production basin,
action mix, sell mix with estimated revenue, and market-inventory depth per
item at end of game. Revenue is estimated by walking the engine price function
one unit at a time from the market inventory observed at the order's step.

Run: python3 agent/analyze_meta_v2.py [--manifest replay/meta_manifest_2026-08-15.json]
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from kaggle_environments.envs.kaggriculture.kaggriculture import market_price

REPLAYS = Path(__file__).parent.parent / "replay"

VERBS = ("WATER", "HARVEST", "FEED", "CARE", "PLANT", "FERTILIZE",
         "COLLECT_FERTILIZER", "PLACE", "PICKUP", "DIG", "CLEAR", "BUILD", "PASS")


def analyze(replay, seat):
    steps = replay["steps"]
    acts = Counter()
    market_ops = Counter()
    sell_units = Counter()
    sell_orders = Counter()
    sell_rev = Counter()
    sell_first = {}
    sell_last = {}
    buys = Counter()
    hires_by_day = {}
    land_days = []
    money_curve = []
    shed_curve = []

    for t, pair in enumerate(steps):
        entry = pair[seat]
        obs = entry.get("observation") or {}
        act = entry.get("action") or {}
        farm = (obs.get("farms") or [{}] * 2)[seat] if obs.get("farms") else None
        day = obs.get("day", 0)
        if farm:
            hires_by_day[day] = max(hires_by_day.get(day, 0), farm.get("hires_today", 0))
            if t % 24 == 0:
                money_curve.append((day, farm.get("money", 0)))
        priv = obs.get("private") or {}
        shed = priv.get("shed") or {}
        if t % 24 == 0:
            shed_curve.append((day, sum(shed.values())))

        units = [act.get("farmer") or []] + list(act.get("hands") or [])
        for u in units:
            if u:
                acts[u[0]] += 1

        inv = dict((obs.get("market") or {}).get("inventory") or {})
        for order in act.get("market") or []:
            if not order:
                continue
            op = order[0]
            market_ops[op] += 1
            if op == "SELL" and len(order) >= 3:
                item, qty = order[1], int(order[2])
                sell_units[item] += qty
                sell_orders[item] += 1
                sell_first.setdefault(item, t)
                sell_last[item] = t
                # walk the price one unit at a time from the observed inventory
                cur = inv.get(item, 10000)
                for _ in range(qty):
                    sell_rev[item] += market_price(item, cur)
                    cur += 1
                inv[item] = cur
            elif op in ("BUY_PRODUCT", "BUY_SEED", "BUY_ANIMAL") and len(order) >= 3:
                buys[f"{op}:{order[1]}"] += int(order[2])
            elif op == "BUY_LAND":
                land_days.append(steps[t][seat]["observation"].get("day"))

    final = steps[-1][seat]["observation"]
    farm = final["farms"][seat]
    basin = Counter()
    for row in farm["tiles"]:
        for tile in row:
            if isinstance(tile, dict):
                if tile.get("kind") == "PLANT":
                    basin["crop:" + tile["crop"]] += 1
                elif tile.get("kind") in ("PASTURE", "COOP"):
                    basin["animal:" + str(tile.get("animal"))] += 1
                else:
                    basin[tile.get("kind", "?")] += 1
    market_inv = final["market"]["inventory"]
    return {
        "bank": steps[-1][seat].get("reward"),
        "acts": acts, "market_ops": market_ops,
        "sell_units": sell_units, "sell_orders": sell_orders, "sell_rev": sell_rev,
        "sell_first": sell_first, "sell_last": sell_last,
        "buys": buys, "hires_by_day": hires_by_day, "land_days": land_days,
        "basin": basin, "market_inv": market_inv,
        "shops": final["town"]["unlocked_shops"],
        "money_curve": money_curve, "shed_curve": shed_curve,
    }


def fmt(a):
    hires = sorted(a["hires_by_day"].items())
    hire_str = "/".join(str(v) for _, v in hires[:30])
    top_acts = " ".join(f"{k}={v}" for k, v in a["acts"].most_common(9))
    sells = " ".join(f"{k}:{a['sell_units'][k]}u/{a['sell_orders'][k]}o/${a['sell_rev'][k]:,}"
                     for k, _ in a["sell_rev"].most_common())
    basin = " ".join(f"{k}={v}" for k, v in a["basin"].most_common(8))
    buys = " ".join(f"{k}={v}" for k, v in a["buys"].most_common(8))
    return (f"  bank ${a['bank']:,.0f}  land_days={a['land_days']}\n"
            f"  hires/day: {hire_str}\n"
            f"  acts: {top_acts}\n"
            f"  basin: {basin}\n"
            f"  buys: {buys}\n"
            f"  sells: {sells}\n"
            f"  shops: {Counter(a['shops']).most_common()}\n"
            f"  end market inv: " +
            " ".join(f"{k}={v-10000:+d}" for k, v in sorted(a["market_inv"].items())))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=None)
    ap.add_argument("--limit", type=int, default=99)
    args = ap.parse_args()
    man_path = (Path(args.manifest) if args.manifest else
                sorted(REPLAYS.glob("meta_manifest_*.json"))[-1])
    manifest = json.loads(Path(man_path).read_text())
    print(f"manifest: {man_path}  ({len(manifest)} games)\n")

    seen = set()
    agg = defaultdict(Counter)
    for m in manifest[: args.limit]:
        key = (m["name"], m["episode_id"])
        if key in seen:
            continue
        seen.add(key)
        p = REPLAYS / f"{m['episode_id']}.json"
        if not p.exists():
            continue
        replay = json.loads(p.read_text())
        names = replay["info"]["TeamNames"]
        # the manifest team may be listed under its display name
        seat = None
        for i, n in enumerate(names):
            if n == m["name"] or n.replace(" ", "_") == m["name"]:
                seat = i
        if seat is None:
            seat = 0 if m["banks"][0] == max(m["banks"]) else 1
        a = analyze(replay, seat)
        print(f"=== {m['name']} (lb {m['score']}) ep {m['episode_id']} seat {seat} vs {names[1-seat]}")
        print(fmt(a))
        print()
        for k, v in a["sell_rev"].items():
            agg["rev"][k] += v
        for k, v in a["sell_units"].items():
            agg["units"][k] += v
        for k, v in a["acts"].items():
            agg["acts"][k] += v

    n = len(seen)
    print("=" * 90)
    print(f"AGGREGATE over {n} top-team games")
    print("revenue share:")
    total = sum(agg["rev"].values()) or 1
    for k, v in agg["rev"].most_common():
        print(f"  {k:<12} ${v/n:>9,.0f}/game  {100*v/total:5.1f}%   units {agg['units'][k]/n:,.0f}/game")
    print("actions per game:")
    for k, v in agg["acts"].most_common(12):
        print(f"  {k:<20} {v/n:,.0f}")


if __name__ == "__main__":
    main()
