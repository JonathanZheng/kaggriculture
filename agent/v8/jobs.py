"""v8 jobs: patch-ownership scheduler.

The tape's efficiency comes from choreography: each unit works a LOCAL
region and never thrash-renavigates. v8 reproduces that with patch
ownership:

  - the farmer and up to two hands form the ANIMAL POOL: feed / care /
    collect / pickup / place / fertilize, nearest-work-first;
  - every other hand owns a vertical column band of the board and works it
    every turn in fixed priority: water (unwatered in-window plants) >
    harvest (ready) > plant (empty tiles, day crop) > dig (weeds);
  - bands rotate every 3 days so growth is balanced;
  - a hand whose band is clean helps the nearest dirty band.

Watering is structurally guaranteed: each band's plants are serviced daily
by their owner, so plants stop dying of thirst and the board fills.
"""
from ..v7.constants import ANIMALS, CROPS, MARKET_I0
from ..v7.economy import market_price

FERTILIZER_WORTH_COLLECTING = 10
WHEAT_CARRY = 4
ANIMAL_POOL_SIZE = 3
BAND_ROTATE_DAYS = 3


def _tile(world, x, y):
    if 0 <= y < len(world.tiles) and 0 <= x < len(world.tiles[0]):
        return world.tiles[y][x]
    return None


class PatchScheduler:
    def __init__(self):
        self.targets = {}       # unit -> (pos, op)

    # ------------------------------------------------------------- animals

    def _animal_jobs(self, world):
        jobs = []
        wheat_carriers = frozenset(
            i for i, inv in enumerate(world.unit_inventories)
            if inv.get("WHEAT", 0) > 0)
        fert_carriers = frozenset(
            i for i, inv in enumerate(world.unit_inventories)
            if inv.get("FERTILIZER", 0) > 0)
        for a in world.animals:
            if not a["fed_today"] and wheat_carriers:
                jobs.append((110.0, a["pos"], ["FEED"], wheat_carriers))
            if a["yield_units"] > 0:
                jobs.append((105.0, a["pos"], ["HARVEST"], None))
            if a["fed_today"] and not a["cared_today"]:
                jobs.append((90.0, a["pos"], ["CARE"], None))
            if a["fertilizer_available"]:
                price = market_price(
                    "FERTILIZER", world.market_inv.get("FERTILIZER", MARKET_I0))
                if price > FERTILIZER_WORTH_COLLECTING:
                    jobs.append((88.0, a["pos"], ["COLLECT_FERTILIZER"], None))
        if world.shed.get("WHEAT", 0) > 0:
            for _ in range(3):
                jobs.append((95.0, world.shed_access[0],
                             ["PICKUP", "WHEAT", WHEAT_CARRY],
                             frozenset(i for i in range(len(world.unit_positions))
                                       if i not in wheat_carriers)))
        for pos, kind in world.empty_structures:
            for animal, data in ANIMALS.items():
                if data["structure"] != kind:
                    continue
                holders = frozenset(
                    i for i, inv in enumerate(world.unit_inventories)
                    if inv.get(animal, 0) > 0)
                if holders:
                    jobs.append((100.0, pos, ["PLACE", animal, 1], holders))
                elif world.shed.get(animal, 0) > 0:
                    jobs.append((97.0, world.shed_access[0],
                                 ["PICKUP", animal, 1],
                                 frozenset(range(len(world.unit_positions)))))
        for p in world.plants:
            data = CROPS.get(p["crop"], {})
            in_production = p["age_days"] >= data.get("first_yield_day", 99)
            if (fert_carriers and in_production
                    and p["fertilized_until_day"] < world.day):
                jobs.append((85.0, p["pos"], ["FERTILIZE"], fert_carriers))
        # structures for the herd: the animal pool builds them
        built = 0
        for pos in world.empty_tiles:
            jobs.append((93.0, pos, ["BUILD_PASTURE"], None))
            built += 1
            if built >= 3:
                break
        return jobs

    def _animal_action(self, world, idx):
        t = self.targets.get(idx)
        if t is not None:
            pos, op = t
            if self._valid(world, idx, pos, op):
                return self._toward(world, idx, pos, op)
        jobs = self._animal_jobs(world)
        best = None
        for value, pos, op, allowed in jobs:
            if allowed is not None and idx not in allowed:
                continue
            dist = world.distance(world.unit_positions[idx], pos)
            score = value / (1.0 + dist)
            if best is None or score > best[0]:
                best = (score, pos, op)
        if best is None:
            return ["PASS"]
        pos = best[1]
        self.targets[idx] = (pos, best[2])
        return self._toward(world, idx, pos, best[2])

    # --------------------------------------------------------------- field

    def _band(self, world, idx, n_patches):
        """The vertical column band this hand owns this epoch."""
        field_hands = [i for i in range(min(ANIMAL_POOL_SIZE, len(world.unit_positions)),
                                        len(world.unit_positions))]
        if not field_hands:
            return (0, 0)
        k = field_hands.index(idx) if idx in field_hands else 0
        n = len(field_hands)
        epoch = (world.day // BAND_ROTATE_DAYS) % n
        k = (k + epoch) % n
        band = world.size / float(n)
        return (int(k * band), max(int((k + 1) * band), int(k * band) + 1))

    def _band_work(self, world, idx):
        x0, x1 = self._band(world, idx, 0)
        best = None
        for p in world.plants:
            if not (x0 <= p["pos"][0] < x1):
                continue
            if not p["watered_today"]:
                # every unwatered plant gets watered, young ones included:
                # an unwatered plant dies on its second day, so the window
                # rule must never exclude a plant that can still live.
                score = 112.0 if p["in_water_window"] else 60.0
                if best is None or score > best[0]:
                    best = (score, p["pos"], ["WATER"])
            elif p["harvestable"]:
                if best is None or 105.0 > best[0]:
                    best = (105.0, p["pos"], ["HARVEST"])
        if best is None:
            for y in range(world.size):
                for x in range(x0, x1):
                    tile = _tile(world, x, y)
                    if tile is None:
                        if best is None:
                            best = (95.0, [x, y], ["PLANT", "WHEAT"])
                    elif isinstance(tile, dict) and tile.get("kind") == "WEED":
                        if best is None:
                            best = (45.0, [x, y], ["DIG"])
        return best

    def _field_action(self, world, planner, idx):
        t = self.targets.get(idx)
        if t is not None:
            pos, op = t
            if self._valid(world, idx, pos, op):
                return self._toward(world, idx, pos, op)
        work = self._band_work(world, idx)
        if work is not None:
            pos = work[1]
            op = list(work[2])
            if op[0] == "PLANT":
                crop = planner.best_crop()
                if crop and world.seeds.get(crop, 0) > 0:
                    op = ["PLANT", crop]
                else:
                    work = None
            if work is not None:
                self.targets[idx] = (pos, op)
                return self._toward(world, idx, pos, op)
        # band clean: help the nearest dirty band
        best = None
        for p in world.plants:
            if p["watered_today"] or not p["in_water_window"]:
                continue
            dist = world.distance(world.unit_positions[idx], p["pos"])
            if best is None or dist < best[0]:
                best = (dist, p["pos"], ["WATER"])
        if best is not None:
            self.targets[idx] = (best[1], best[2])
            return self._toward(world, idx, best[1], best[2])
        return ["PASS"]

    # ------------------------------------------------------------- shared

    def _toward(self, world, idx, pos, op):
        move = world.step_toward(world.unit_positions[idx], pos)
        if move is None:
            return [str(a) for a in op]
        return [move]

    def _valid(self, world, idx, pos, op):
        tile = _tile(world, pos[0], pos[1])
        op_name = op[0] if op else None
        if op_name == "WATER":
            return (isinstance(tile, dict) and tile.get("kind") == "PLANT"
                    and not tile.get("watered_today"))
        if op_name == "HARVEST":
            if isinstance(tile, dict) and tile.get("animal"):
                return tile.get("yield_units", 0) > 0
            return (isinstance(tile, dict) and tile.get("kind") == "PLANT"
                    and tile.get("yield_units", 0) > 0)
        if op_name == "PLANT":
            crop = op[1] if len(op) > 1 else None
            return (tile is None and bool(crop)
                    and world.seeds.get(crop, 0) > 0)
        if op_name == "DIG":
            return isinstance(tile, dict) and tile.get("kind") == "WEED"
        if op_name == "FEED":
            inv = world.unit_inventories[idx]
            return (isinstance(tile, dict) and tile.get("animal")
                    and not tile.get("fed_today")
                    and inv.get("WHEAT", 0) > 0)
        if op_name == "CARE":
            return (isinstance(tile, dict) and tile.get("animal")
                    and not tile.get("cared_today"))
        if op_name == "COLLECT_FERTILIZER":
            return (isinstance(tile, dict) and tile.get("animal")
                    and tile.get("fertilizer_available"))
        if op_name == "FERTILIZE":
            return (isinstance(tile, dict) and tile.get("kind") == "PLANT"
                    and tile.get("fertilized_until_day", 9) < world.day)
        if op_name == "PICKUP":
            item = op[1] if len(op) > 1 else None
            inv = world.unit_inventories[idx]
            return (item and inv.get(item, 0) <= 0
                    and world.shed.get(item, 0) > 0)
        if op_name == "PLACE":
            animal = op[1] if len(op) > 1 else None
            inv = world.unit_inventories[idx]
            return (animal and inv.get(animal, 0) > 0
                    and (tile is None or (isinstance(tile, dict)
                                          and tile.get("kind")
                                          in ("COOP", "PASTURE"))))
        return False

    # --------------------------------------------------------------- entry

    def assign(self, world, planner, n_units):
        actions = [None] * n_units
        pool = min(ANIMAL_POOL_SIZE, n_units)
        for idx in range(pool):
            actions[idx] = self._animal_action(world, idx)
        for idx in range(pool, n_units):
            actions[idx] = self._field_action(world, planner, idx)
        return [a if a else ["PASS"] for a in actions]
