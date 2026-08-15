"""Full buy/sell deep-dive for a player in one episode: every product's
BUY/SELL orders with day + price, crop plant mix by day, animal placements,
fertilizer usage, and the bank trajectory."""
import json
import sys
from pathlib import Path
from collections import defaultdict, Counter

REPLAYS = Path("replay")
PRODUCTS = ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON", "EGG",
            "MILK", "WOOL", "FERTILIZER"]


def load(ep):
    for f in REPLAYS.glob(f"*{ep}*"):
        return json.load(open(f))
    raise FileNotFoundError(ep)


def main(ep, seat):
    raw = load(ep)
    steps = raw["steps"]
    day = 0
    buys = defaultdict(list)
    sells = defaultdict(list)
    seeds = defaultdict(list)
    planted = Counter()
    placed = Counter()
    fert_use = 0
    water = 0
    banks = []
    inv = defaultdict(list)
    prices = defaultdict(list)

    for i, st in enumerate(steps):
        rec = st[seat] if isinstance(st, list) else st
        obs = rec["observation"]
        o = obs["farms"][seat] if seat < len(obs["farms"]) else obs["private"]
        # shared market
        m = obs["market"]
        for item in PRODUCTS:
            prices[item].append(m["prices"][item])
        day = obs["day"]
        # bank every 48 steps
        banks.append((i, day, o.get("money", o.get("bank", 0))))
        for ua in [rec["action"]["farmer"]] + list(rec["action"].get("hands", [])) + list(rec["action"].get("market", [])):
            if not ua:
                continue
            op = ua[0]
            if op in ("BUY_PRODUCT", "SELL") and len(ua) >= 3:
                item, qty = ua[1], int(ua[2])
                price = m["prices"].get(item, 0)
                (buys if op == "BUY_PRODUCT" else sells)[item].append((day, price, qty))
            elif op == "BUY_SEED" and len(ua) >= 3:
                seeds[ua[1]].append((day, int(ua[2])))
            elif op == "PLANT" and len(ua) >= 2:
                planted[ua[1]] += 1
            elif op == "PLACE" and len(ua) >= 2:
                placed[ua[1]] += 1
            elif op == "FERTILIZE":
                fert_use += 1
            elif op == "WATER":
                water += 1

    print(f"=== ep {ep} seat {seat}  (final bank {banks[-1][2]:,}) ===")
    print(f"PLANTED: {dict(planted)}  PLACED: {dict(placed)}  FERTILIZE: {fert_use}  WATER: {water}")
    print("\nBUYS  (item: [(day, price, qty)...] grouped by (day,price))")
    for item in PRODUCTS:
        g = Counter((d, p, q) for d, p, q in buys[item])
        if g:
            print(f"  {item:12s}", " ".join(f"d{d}p{p}x{q}" for (d, p, q), c in sorted(g.items()) for _ in range(c)) or "-")
    print("\nSELLS (item: [(day, price, qty)...] grouped by (day,price))")
    for item in PRODUCTS:
        g = Counter((d, p, q) for d, p, q in sells[item])
        if g:
            print(f"  {item:12s}", " ".join(f"d{d}p{p}x{q}" for (d, p, q), c in sorted(g.items()) for _ in range(c)) or "-")
    print("\nPRICE TRAJECTORY (per 5-day bucket, last obs of bucket)")
    for item in PRODUCTS:
        pts = []
        for d in range(0, 30, 5):
            idx = (d + 1) * 24 - 1
            if idx < len(prices[item]):
                pts.append(f"d{d+1}:{prices[item][idx]}")
        print(f"  {item:12s}", " ".join(pts))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0)
