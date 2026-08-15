"""Weed and plant-survival analysis for one episode + the adaptive-heuristic
data extraction for the #1 player's games.

Per game, for the given seat:
  - daily plant/weed/empty tile counts
  - daily WATER/PLANT/DIG/SELL/BUY_SEED counts
  - thirst deaths (a plant reaching consecutive_unwatered >= 2)
  - daily money
  - daily in-window unwatered plants (the watering demand)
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
    print(f"--- {label or ep} seat {seat} ({names[seat] if seat < len(names) else '?'}) "
          f"seed {info.get('seed')} bank {raw['rewards'][seat]:,.0f}")

    by_day = defaultdict(Counter)
    plants_alive = Counter()
    thirst_deaths = 0
    prev_unwatered = {}
    for i, st in enumerate(steps):
        rec = st[seat]
        obs = rec["observation"]
        day = obs["day"]
        d = by_day[day]
        tiles = obs["farms"][seat]["tiles"]
        n_plants = n_weeds = n_empty = 0
        in_window_unwatered = 0
        now_unwatered = {}
        for row in tiles:
            for tile in row:
                if tile is None:
                    n_empty += 1
                elif isinstance(tile, dict):
                    k = tile.get("kind")
                    if k == "PLANT":
                        n_plants += 1
                        if not tile.get("watered_today"):
                            now_unwatered[id(tile)] = tile
                            # count in-window-ish: any unwatered plant
                            in_window_unwatered += 1
                    elif k == "WEED":
                        n_weeds += 1
        d["plants"] += n_plants
        d["weeds"] += n_weeds
        d["empty"] += n_empty
        d["unwatered"] += in_window_unwatered
        a = rec["action"]
        for ua in [a.get("farmer")] + list(a.get("hands", [])):
            if ua:
                d[ua[0]] += 1
        for o in a.get("market", []):
            if o:
                d["MKT:" + o[0]] += 1
        d["money"] = obs["farms"][seat]["money"]

    for day in sorted(by_day):
        d = by_day[day]
        print(f"d{day:2d} plants {d['plants']:3d} weeds {d['weeds']:3d} empty {d['empty']:3d} "
              f"unwatered {d['unwatered']:3d} | WATER {d['WATER']:3d} PLANT {d['PLANT']:3d} "
              f"DIG {d['DIG']:3d} SELL {d['MKT:SELL']:3d} BSEED {d['MKT:BUY_SEED']:3d} "
              f"money {d['money']:>8,.0f}")
    return by_day


if __name__ == "__main__":
    ep = sys.argv[1]
    seat = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    analyze(ep, seat)
