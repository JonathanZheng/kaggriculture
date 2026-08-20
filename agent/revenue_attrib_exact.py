"""Exact per-item revenue attribution via the engine's shed-fill model.

Order quantities in action logs are NOT filled quantities: a SELL order is
filled only while the shed holds stock (`_commit_unit` sells 1 unit at a time).
This tool reconstructs FILLED sells per player per item by simulating the
per-step shed balance from observations + actions:

  shed_avail = shed_before + adds(harvest/collect/buy) - uses(fertilize/feed)
  filled     = min(order_qty, shed_avail)
  revenue    = filled * step_price   (engine refreshes price per unit; step
               price is the first-unit approximation)

Usage:
    python3 agent/revenue_attrib_exact.py <seed...>   # runs v10 vs multi-route
"""
import importlib.util
import sys
from collections import defaultdict

sys.path.insert(0, "agent")
from kaggle_environments import make

SEEDS = [int(x) for x in sys.argv[1:]] or [90288225, 90289073, 90286817]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tile_at(farm, x, y):
    try:
        return farm["tiles"][y][x]
    except Exception:  # noqa: BLE001
        return None


def harvest_adds(obs, seat, act):
    """Sum of tile yield_units harvested this step (farmer + hands)."""
    farm = (obs.get("farms") or [{}])[seat]
    pos = [tuple(farm.get("farmer") or [0, 0])] + \
          [tuple(h) for h in (farm.get("hands") or [])]
    adds = defaultdict(int)
    acts = []
    if isinstance(act.get("farmer"), list):
        acts.append(("farmer", act["farmer"]))
    for i, h in enumerate(act.get("hands") or []):
        acts.append((f"hand{i}", h))
    # hands that only move do not harvest; the tile is the hand's position
    # AFTER its move. Approximate: tile at current obs position.
    for key, a in acts:
        if isinstance(a, list) and a and a[0] == "HARVEST":
            idx = 0 if key == "farmer" else min(int(key[4:]), len(pos) - 2)
            if idx >= len(pos):
                continue
            p = pos[0] if key == "farmer" else pos[1 + idx]
            tile = tile_at(farm, p[0], p[1])
            if isinstance(tile, dict) and tile.get("yield_units", 0) > 0:
                if tile.get("kind") == "PLANT":
                    adds[tile.get("crop")] += tile["yield_units"]
                elif tile.get("animal"):
                    adds[__import__("kaggle_environments.envs.kaggriculture"
                                    ".kaggriculture", fromlist=["ANIMALS"])
                         .ANIMALS[tile["animal"]]["product"]] += tile["yield_units"]
    return adds


def animal_count(obs, seat):
    farm = (obs.get("farms") or [{}])[seat]
    n = 0
    for row in farm.get("tiles", []) or []:
        for tile in row if isinstance(row, list) else [row]:
            if isinstance(tile, dict) and tile.get("animal"):
                n += 1
    return n


def attribute(env, seat):
    rev = defaultdict(float)
    filled = defaultdict(int)
    for t in range(len(env.steps)):
        state = env.steps[t]
        obs = state[seat].observation or {}
        act = state[seat].action or {}
        shed = dict(((obs.get("private") or {}).get("shed") or {}))
        prices = (obs.get("market") or {}).get("prices") or {}
        money = (obs.get("farms") or [{}])[seat].get("money", 0)

        # adds
        adds = harvest_adds(obs, seat, act)
        collects = sum(1 for a in act.get("hands", []) or []
                       if isinstance(a, list) and a and a[0] == "COLLECT_FERTILIZER")
        adds["FERTILIZER"] += min(collects, animal_count(obs, seat))
        buy_orders = [o for o in act.get("market", []) or []
                      if len(o) >= 3 and o[0] == "BUY_PRODUCT"]
        for o in buy_orders:
            it, q = o[1], int(o[2])
            price = prices.get(it, 0) or 0
            take = min(q, int(money // price) if price > 0 else 0)
            if take > 0 and sum(shed.values()) < 100:
                add = min(take, 100 - sum(shed.values()))
                shed[it] = shed.get(it, 0) + add
                adds[it] += add
                money -= add * price

        # uses
        uses = defaultdict(int)
        for key in ("farmer", "hands"):
            for a in act.get(key, []) or []:
                if isinstance(a, list) and a:
                    if a[0] == "FERTILIZE" and shed.get("FERTILIZER", 0) > 0:
                        uses["FERTILIZER"] += 1
                    elif a[0] == "FEED" and shed.get("WHEAT", 0) > 0:
                        uses["WHEAT"] += 1
        avail = defaultdict(int)
        for it in set(shed) | set(adds):
            avail[it] = shed.get(it, 0) + adds.get(it, 0) - uses.get(it, 0)

        # sells
        for o in act.get("market", []) or []:
            if len(o) >= 3 and o[0] == "SELL":
                it, q = o[1], int(o[2])
                fill = max(0, min(q, avail[it]))
                if fill:
                    rev[it] += fill * float(prices.get(it, 0) or 0)
                    filled[it] += fill
                    avail[it] -= fill
    return dict(rev), dict(filled)


def main():
    v10 = load("agent/main.py", "v10_main").agent
    mr = load("agent/opponents/notebooks/2026-08-20/boatlee_v20_main.py", "mr").agent
    for seed in SEEDS:
        env = make("kaggriculture",
                   configuration={"episodeSteps": 720, "seed": seed}, debug=False)
        env.run([lambda o: v10(o), lambda o: mr(o)])
        banks = [s.reward or 0 for s in env.steps[-1]]
        print(f"\n=== seed {seed}: v10 {banks[0]:,.0f} vs multi-route {banks[1]:,.0f} "
              f"m {banks[0]-banks[1]:+,.0f} ===")
        for seat, tag in ((0, "v10"), (1, "multi-route")):
            rev, filled = attribute(env, seat)
            top = sorted(rev.items(), key=lambda kv: -kv[1])
            print(f"  {tag}: " + "  ".join(
                f"{k} {filled.get(k,0):>4}u {v:>9,.0f}$" for k, v in top[:9]))


if __name__ == "__main__":
    main()
