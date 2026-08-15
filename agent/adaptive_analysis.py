"""Adaptive-heuristic extraction for the #1 player.

For each of kawashigi's recent games vs unique opponents, output the daily
decision/state table: plants alive, weeds, empty tiles, unwatered in-window
plants, and the daily WATER / PLANT / BUY_SEED / SELL counts, plus thirst
deaths (plants whose consecutive_unwatered reached 2).

Tile counts are per-day AVERAGES (the obs repeats across 24 turns).
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

REPLAYS = Path("replay")


def analyze(ep, seat, label=""):
    raw = json.load(open(REPLAYS / f"{ep}.json"))
    steps = raw["steps"]
    info = raw.get("info") or {}
    names = info.get("TeamNames") or []
    seed = info.get("seed")

    per_day = defaultdict(lambda: {"plants": [], "weeds": [], "empty": [],
                                   "unwatered": [], "money": [],
                                   "ops": Counter()})
    thirst_deaths = 0
    lifespan_deaths = 0
    unwatered_run = {}

    for i, st in enumerate(steps):
        rec = st[seat]
        obs = rec["observation"]
        day = obs["day"]
        d = per_day[day]
        tiles = obs["farms"][seat]["tiles"]
        n_plants = n_weeds = n_empty = n_unwatered = 0
        now_run = {}
        for y, row in enumerate(tiles):
            for x, tile in enumerate(row):
                pos = (x, y)
                if tile is None:
                    n_empty += 1
                    if pos in unwatered_run:
                        del unwatered_run[pos]
                    continue
                if not isinstance(tile, dict):
                    continue
                k = tile.get("kind")
                if k == "PLANT":
                    n_plants += 1
                    if tile.get("watered_today"):
                        now_run[pos] = 0
                    else:
                        run = unwatered_run.get(pos, 0) + 1
                        now_run[pos] = run
                        if run >= 2:
                            thirst_deaths += 1
                            now_run[pos] = 0
                    n_unwatered += 0 if tile.get("watered_today") else 1
                elif k == "WEED":
                    n_weeds += 1
                    now_run[pos] = 0
        unwatered_run = now_run
        d["plants"].append(n_plants)
        d["weeds"].append(n_weeds)
        d["empty"].append(n_empty)
        d["unwatered"].append(n_unwatered)
        d["money"].append(obs["farms"][seat]["money"])
        a = rec["action"]
        for ua in [a.get("farmer")] + list(a.get("hands", [])):
            if ua:
                d["ops"][ua[0]] += 1
        for o in a.get("market", []):
            if o:
                d["ops"]["MKT:" + o[0]] += 1

    print(f"--- {label or ep} seat {seat} seed {seed} "
          f"bank {raw['rewards'][seat]:,.0f}  thirst_deaths {thirst_deaths}")
    for day in sorted(per_day):
        d = per_day[day]
        n = len(d["plants"])
        plants = sum(d["plants"]) // n
        weeds = sum(d["weeds"]) // n
        empty = sum(d["empty"]) // n
        unwatered = sum(d["unwatered"]) // n
        money = d["money"][-1]
        ops = d["ops"]
        print(f"d{day:2d} pl {plants:3d} wd {weeds:3d} mt {empty:3d} uw {unwatered:3d} "
              f"| W {ops['WATER']:3d} P {ops['PLANT']:3d} D {ops['DIG']:3d} "
              f"S {ops['MKT:SELL']:3d} BS {ops['MKT:BUY_SEED']:3d} "
              f"BP {ops['MKT:BUY_PRODUCT']:3d} $ {money:>8,.0f}")


if __name__ == "__main__":
    ep = sys.argv[1]
    seat = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    label = sys.argv[3] if len(sys.argv) > 3 else ""
    analyze(ep, seat, label)
