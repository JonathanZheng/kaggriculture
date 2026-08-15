"""Exact per-player per-item market revenue from a replay, via money deltas.

Money only moves through market orders, so the per-step change in a player's
money is (sell revenue - buy cost - hire cost - land cost). Seed/animal/land
prices are fixed and hires are read from `hires_today`, so everything except
sells and product-buys is known exactly; the remainder is split across the
step's SELL/BUY_PRODUCT orders in proportion to an engine-exact price walk.
Steps that trade a single item (the common case) are attributed exactly.

Run: python3 agent/revenue_attrib.py <episode_id> ...
     python3 agent/revenue_attrib.py --manifest
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from kaggle_environments.envs.kaggriculture.kaggriculture import (
    ANIMALS, CROPS, market_price)

REPLAYS = Path(__file__).parent.parent / "replay"
LAND_COSTS = [1000, 2000, 4000]


def _fib(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def run_game(replay):
    steps = replay["steps"]
    out = [{"sell_rev": Counter(), "sell_units": Counter(),
            "buy_cost": Counter(), "buy_units": Counter(),
            "hire_cost": 0, "land_cost": 0, "seed_cost": 0, "animal_cost": 0,
            "rev_by_day": defaultdict(Counter), "unattributed": 0.0}
           for _ in range(2)]

    for t in range(len(steps) - 1):
        obs = steps[t][0].get("observation") or {}
        nxt = steps[t + 1][0].get("observation") or {}
        if "market" not in obs or "farms" not in nxt:
            continue
        inv = dict(obs["market"]["inventory"])
        day = obs.get("day", 0)
        for seat in (0, 1):
            money0 = obs["farms"][seat].get("money", 0)
            money1 = nxt["farms"][seat].get("money", 0)
            delta = money1 - money0
            act = steps[t][seat].get("action") or {}
            orders = list(act.get("market") or [])[:10]
            if not orders and abs(delta) < 1e-9:
                continue

            known_cost = 0.0
            hires_before = obs["farms"][seat].get("hires_today", 0)
            land_before = len(obs["farms"][seat].get("unlocked_quadrants", []))
            est = Counter()          # price-walk estimate per sell item
            est_buy = Counter()
            walk_inv = dict(inv)
            for o in orders:
                if not isinstance(o, list) or not o:
                    continue
                op = o[0]
                if op == "HIRE":
                    known_cost += _fib(hires_before)
                    hires_before += 1
                elif op == "BUY_LAND":
                    known_cost += LAND_COSTS[min(max(0, land_before - 1), 2)]
                    land_before += 1
                elif op == "BUY_SEED" and len(o) >= 3 and o[1] in CROPS:
                    c = CROPS[o[1]]["seed"] * int(o[2])
                    known_cost += c
                    out[seat]["seed_cost"] += c
                    out[seat]["buy_units"]["seed:" + o[1]] += int(o[2])
                elif op == "BUY_ANIMAL" and len(o) >= 3 and o[1] in ANIMALS:
                    c = ANIMALS[o[1]]["cost"] * int(o[2])
                    known_cost += c
                    out[seat]["animal_cost"] += c
                    out[seat]["buy_units"][o[1]] += int(o[2])
                elif op == "SELL" and len(o) >= 3:
                    item, qty = o[1], int(o[2])
                    cur = walk_inv.get(item, 10000)
                    for _ in range(qty):
                        est[item] += market_price(item, cur)
                        cur += 1
                    walk_inv[item] = cur
                elif op == "BUY_PRODUCT" and len(o) >= 3:
                    item, qty = o[1], int(o[2])
                    cur = walk_inv.get(item, 10000)
                    for _ in range(qty):
                        est_buy[item] += market_price(item, cur - 1)
                        cur -= 1
                    walk_inv[item] = cur

            # Product buys are rarely contested, so the price walk estimates them
            # well; everything left of the money delta is sell revenue.
            buy_cost = sum(est_buy.values())
            gross = delta + known_cost + buy_cost
            est_total = sum(est.values())
            if not est:
                out[seat]["unattributed"] += gross
                for item, v in est_buy.items():
                    out[seat]["buy_cost"][item] += v
                for o in orders:
                    if isinstance(o, list) and o and o[0] == "BUY_PRODUCT" and len(o) >= 3:
                        out[seat]["buy_units"][o[1]] += int(o[2])
                continue
            share = {i: (v / est_total) for i, v in est.items()} if est_total else {}
            for item, frac in share.items():
                r = gross * frac
                out[seat]["sell_rev"][item] += r
                out[seat]["rev_by_day"][day][item] += r
            for o in orders:
                if isinstance(o, list) and o and o[0] == "SELL" and len(o) >= 3:
                    out[seat]["sell_units"][o[1]] += int(o[2])
                elif isinstance(o, list) and o and o[0] == "BUY_PRODUCT" and len(o) >= 3:
                    out[seat]["buy_units"][o[1]] += int(o[2])
            for item, v in est_buy.items():
                out[seat]["buy_cost"][item] += v
    return out


def report(episode_id):
    replay = json.loads((REPLAYS / f"{episode_id}.json").read_text())
    names = replay["info"]["TeamNames"]
    res = run_game(replay)
    print(f"--- ep {episode_id}: {names}")
    for seat in (0, 1):
        r = res[seat]
        bank = replay["steps"][-1][seat].get("reward")
        rev = sum(r["sell_rev"].values())
        print(f"  [{seat}] {names[seat]:<22} bank ${bank:,.0f}  gross sells ${rev:,.0f}  "
              f"wheat-buys ${r['buy_cost'].get('WHEAT',0):,.0f}  "
              f"seeds ${r['seed_cost']:,}  animals ${r['animal_cost']:,}")
        print("      " + "  ".join(
            f"{k}:{r['sell_units'][k]}u ${v:,.0f} (${v/max(1,r['sell_units'][k]):.0f}/u)"
            for k, v in sorted(r["sell_rev"].items(), key=lambda kv: -kv[1])))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episodes", nargs="*")
    ap.add_argument("--manifest", action="store_true")
    args = ap.parse_args()
    eps = args.episodes
    if args.manifest:
        man = json.loads(sorted(REPLAYS.glob("meta_manifest_*.json"))[-1].read_text())
        eps = sorted({str(m["episode_id"]) for m in man})
    agg, aggu, banks = Counter(), Counter(), []
    n = 0
    for e in eps:
        try:
            res = report(e)
            replay_banks = json.loads((REPLAYS / f"{e}.json").read_text())["steps"][-1]
        except Exception as exc:  # noqa: BLE001
            print(f"  ep {e} failed: {exc}")
            continue
        for seat in (0, 1):
            n += 1
            agg.update(res[seat]["sell_rev"])
            aggu.update(res[seat]["sell_units"])
            banks.append(replay_banks[seat].get("reward", 0))
    if n:
        print("\n" + "=" * 80)
        print(f"AGGREGATE over {n} player-games   mean bank ${sum(banks)/n:,.0f}")
        total = sum(agg.values()) or 1
        for k, v in agg.most_common():
            print(f"  {k:<12} ${v/n:>9,.0f}/game {100*v/total:5.1f}%  "
                  f"{aggu[k]/n:>7,.0f} u/game  ${v/max(1,aggu[k]):.0f}/u")
        print(f"  {'TOTAL':<12} ${total/n:>9,.0f}/game")


if __name__ == "__main__":
    main()
