"""v8 planner: the measured skeleton + shop-adaptive crop mix.

Skeleton (validated across 6 kawashigi tapes): 12 melons day 0, wheat fill,
strawberries from day 6, carrots late, 6 cows / 8 sheep bought in parallel
pairs, lands on the schedule. The crop TARGETS now come from the live town
shops instead of fixed constants.
"""
from ..v7.constants import ANIMALS, CROPS, LAND_COSTS, MARKET_I0
from ..v7.economy import drain_per_day, market_price
from ..v7.meta import (FEED_BUY_BELOW_FRACTION, FEED_BUY_MAX_PER_DAY,
                       FERT_STOCK_TARGET, HIRE_CASH_FLOOR, HIRE_HOURS,
                       HIRE_PER_TURN, HIRE_SCHEDULE, LAND_CASH_BUFFER,
                       LAND_DAYS, MELON_TILES, SEED_STOCK_TARGET,
                       SELL_FERT_FROM_DAY, SELL_MELON_FROM_DAY,
                       SELL_MILK_FROM_DAY, SELL_STRAW_FROM_DAY,
                       SELL_WOOL_FROM_DAY, STRAWBERRY_FROM_DAY,
                       TARGET_COWS, TARGET_SHEEP, WHEAT_RESERVE_FACTOR)
from ..v7.planner import (LAND_MIN_DAYS_LEFT, ANIMAL_CASH_BUFFER,
                          WHEAT_PER_ANIMAL_PER_DAY)
from .meta import (CARROT_FROM_DAY, TOMATO_FROM_DAY, carrot_target,
                   strawberry_target, tomato_target)

# Per-crop tile budgets for the free-tile choice.
BUDGETS = {"STRAWBERRY": 44, "TOMATO": 12, "CARROT": 20, "WHEAT": 200}


class Planner:
    def __init__(self, world):
        self.w = world
        self.drain = drain_per_day(world.shops)
        self._straw = strawberry_target(world.shops)
        self._carrot = carrot_target(world.shops)
        self._tomato = tomato_target(world.shops)

    # ----------------------------------------------------------------- crops

    def _pipeline(self, item):
        total = self.w.shed.get(item, 0)
        for inv in self.w.unit_inventories:
            total += inv.get(item, 0)
        for p in self.w.plants:
            if p["crop"] == item:
                total += max(p["yield_units"], CROPS[item]["max_yield"])
        return total

    def _expected_price(self, item, lead_days):
        now = self.w.market_inv.get(item, MARKET_I0)
        future = now - self.drain.get(item, 0) * lead_days + self._pipeline(item)
        return market_price(item, int(round(future)))

    def _crop_score(self, crop):
        """Expected dollars per tile per day, net of seed cost, at the live
        price trajectory implied by the current inventory and the shop drain
        over the crop's lead time."""
        data = CROPS[crop]
        if data["ongoing"]:
            lead = data["first_yield_day"]
            productions = data["max_yield"]
            cycle = lead + productions * max(1, data["interval"])
            units = productions * 2          # fertilized and watered
        else:
            lead = data["max_yield_day"]
            cycle = lead + 1
            units = data["max_yield"]
        if cycle > self.w.days_remaining:
            return -1.0
        price = self._expected_price(crop, lead)
        if crop == "MELON":
            return -1.0                      # opening only, never a fill crop
        return (units * price - data["seed"]) / float(cycle)

    def best_crop(self):
        """Melons day 0; then score every viable crop at live prices and
        plant the best mix the free tiles can take. Timing skeleton: wheat
        before the strawberry window, strawberry/tomato/carrot by their
        windows, wheat fill otherwise."""
        melons = sum(1 for p in self.w.plants if p["crop"] == "MELON")
        if self.w.day < 2 and melons < MELON_TILES:
            return "MELON"
        candidates = ["WHEAT"]
        if self.w.day >= STRAWBERRY_FROM_DAY:
            candidates.append("STRAWBERRY")
        if self.w.day >= TOMATO_FROM_DAY:
            candidates.append("TOMATO")
        if self.w.day >= CARROT_FROM_DAY:
            candidates.append("CARROT")
        best, best_score = None, -2.0
        for crop in candidates:
            if CROPS[crop]["seed"] > self.w.money:
                continue
            if self.w.days_remaining < CROPS[crop]["first_yield_day"]:
                continue
            grown = sum(1 for p in self.w.plants if p["crop"] == crop)
            if grown >= BUDGETS.get(crop, 200):
                continue
            s = self._crop_score(crop)
            if s > best_score:
                best, best_score = crop, s
        return best

    # --------------------------------------------------------------- animals

    def best_animal(self):
        """6 cows + 8 sheep bought in parallel pairs (the field's mix)."""
        if self.w.days_remaining < 3:
            return None
        cows = sum(1 for a in self.w.animals if a["animal"] == "COW")
        sheep = sum(1 for a in self.w.animals if a["animal"] == "SHEEP")
        if cows < TARGET_COWS and (sheep >= TARGET_SHEEP or cows <= sheep):
            kind = "COW"
        elif sheep < TARGET_SHEEP:
            kind = "SHEEP"
        else:
            return None
        if ANIMALS[kind]["cost"] + ANIMAL_CASH_BUFFER > self.w.money:
            return None
        return kind

    def wanted_structure(self):
        kind = self.best_animal()
        if kind is None:
            return None
        want = ANIMALS[kind]["structure"]
        need = (TARGET_COWS - sum(1 for a in self.w.animals if a["animal"] == "COW")
                - self.w.shed.get("COW", 0)) if kind == "COW" else (
                    TARGET_SHEEP - sum(1 for a in self.w.animals if a["animal"] == "SHEEP")
                    - self.w.shed.get("SHEEP", 0))
        if need <= 0:
            return None
        existing = sum(1 for s in self.w.empty_structures if s[1] == want)
        if existing >= need:
            return None
        return want

    # ----------------------------------------------------------------- inputs

    def wheat_reserve(self):
        herd = len(self.w.animals) + self.w.shed.get("COW", 0) \
            + self.w.shed.get("SHEEP", 0)
        return max(6, herd * WHEAT_PER_ANIMAL_PER_DAY * 2)

    def want_land(self):
        bought = max(0, len(self.w.unlocked_quadrants) - 1)
        if bought >= len(LAND_COSTS):
            return False
        if self.w.days_remaining < LAND_MIN_DAYS_LEFT:
            return False
        cost = LAND_COSTS[bought]
        if self.w.money < cost + LAND_CASH_BUFFER:
            return False
        return len(self.w.empty_tiles) <= 4

    def land_cost(self):
        bought = max(0, len(self.w.unlocked_quadrants) - 1)
        return LAND_COSTS[min(bought, len(LAND_COSTS) - 1)]
