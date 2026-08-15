"""Value-driven allocation: what to plant, buy and build, at live prices.

Nothing here is a fixed layout. Every candidate crop and animal is scored in
dollars per tile per day against the market it will actually sell into, so a
shop draw that makes carrot worthless reallocates those tiles with no special
case.
"""
from .constants import ANIMALS, CROPS, LAND_COSTS, MARKET_I0
from .economy import drain_per_day, market_price

# Land is worth buying only while there is season left to farm it.
LAND_MIN_DAYS_LEFT = 8
LAND_CASH_BUFFER = 1500
ANIMAL_CASH_BUFFER = 100
WHEAT_PER_ANIMAL_PER_DAY = 1


class Planner:
    def __init__(self, world):
        self.w = world
        self.drain = drain_per_day(world.shops)

    # ---------------------------------------------------------------- pricing

    def _pipeline(self, item):
        """Units of `item` we already hold or have growing.

        Counted so the planner prices its own future supply instead of piling
        into a market it is about to flood.
        """
        total = self.w.shed.get(item, 0)
        for inv in self.w.unit_inventories:
            total += inv.get(item, 0)
        for p in self.w.plants:
            if p["crop"] == item:
                total += max(p["yield_units"], CROPS[item]["max_yield"])
        for a in self.w.animals:
            if a["product"] == item:
                total += a["yield_units"]
        return total

    def _expected_price(self, item, lead_days):
        """Price one unit will fetch when it reaches market."""
        now = self.w.market_inv.get(item, MARKET_I0)
        future = now - self.drain.get(item, 0) * lead_days + self._pipeline(item)
        return market_price(item, int(round(future)))

    # ----------------------------------------------------------------- crops

    def crop_score(self, crop):
        """Dollars per tile per day, net of seed cost."""
        data = CROPS[crop]
        if crop == "MELON":
            # Measured across live 1.32.7 games the field floods melon to the
            # floor; its net contribution is about zero, and at day 0 the
            # pristine market makes it look best while it can never sell.
            return 0.0
        if data["ongoing"] and self.w.day < 8:
            # Ongoing crops need water every single day from planting. The
            # first days are feed-and-animal frenzies in which they die to
            # weeds; the field plants them from day ~8 onward.
            return 0.0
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
            return 0.0
        price = self._expected_price(crop, lead)
        return (units * price - data["seed"]) / float(cycle)

    def best_crop(self):
        affordable = [k for k in CROPS if CROPS[k]["seed"] <= self.w.money]
        scored = [(self.crop_score(k), k) for k in affordable]
        scored = [s for s in scored if s[0] > 0]
        if not scored:
            return None
        return max(scored)[1]

    # --------------------------------------------------------------- animals

    def animal_score(self, kind):
        """Dollars per animal per day, net of feed and amortised purchase."""
        data = ANIMALS[kind]
        interval = max(1, data["interval"])
        # Care banks one bonus per fed-and-cared day and pays out on the next
        # scheduled production, capped by max_held.
        per_production = min(data["max_held"], 1 + interval)
        units_per_day = per_production / float(interval)
        productive_days = self.w.days_remaining - data["first_yield_day"]
        if productive_days <= 0:
            return 0.0
        price = self._expected_price(data["product"], data["first_yield_day"])
        if kind == "SHEEP":
            # The field floods wool; price it at a flooded depth so sheep do
            # not win on a pristine day-0 market they would crash anyway.
            price = min(price, market_price("WOOL", MARKET_I0 + 1000))
        wheat_price = market_price("WHEAT", self.w.market_inv.get("WHEAT", MARKET_I0))
        return (units_per_day * price
                - WHEAT_PER_ANIMAL_PER_DAY * wheat_price
                - data["cost"] / float(productive_days))

    def best_animal(self):
        affordable = [k for k in ANIMALS
                      if ANIMALS[k]["cost"] + ANIMAL_CASH_BUFFER <= self.w.money]
        scored = [(self.animal_score(k), k) for k in affordable]
        scored = [s for s in scored if s[0] > 0]
        if not scored:
            return None
        return max(scored)[1]

    def wanted_structure(self):
        """Structure to build on a free tile so a bought animal has a home."""
        kind = self.best_animal()
        if kind is None:
            return None
        want = ANIMALS[kind]["structure"]
        if any(s[1] == want for s in self.w.empty_structures):
            return None                       # one is already waiting
        return want

    # ----------------------------------------------------------------- inputs

    def wheat_reserve(self):
        """Wheat to keep back so every animal eats for the rest of the season."""
        return len(self.w.animals) * WHEAT_PER_ANIMAL_PER_DAY * self.w.days_remaining

    def want_land(self):
        bought = max(0, len(self.w.unlocked_quadrants) - 1)
        if bought >= len(LAND_COSTS):
            return False
        if self.w.days_remaining < LAND_MIN_DAYS_LEFT:
            return False
        cost = LAND_COSTS[bought]
        if self.w.money < cost + LAND_CASH_BUFFER:
            return False
        # Only worth it once the land we own is basically full.
        return len(self.w.empty_tiles) <= 4

    def land_cost(self):
        bought = max(0, len(self.w.unlocked_quadrants) - 1)
        return LAND_COSTS[min(bought, len(LAND_COSTS) - 1)]
