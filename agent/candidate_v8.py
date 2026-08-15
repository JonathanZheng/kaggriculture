import json

# ==== kaggriculture 1.32.7 constants and views ====

# ==== agent/v7/constants.py ====
"""Engine tables transcribed from kaggle-environments 1.32.7.

Transcribed rather than imported because the submission is a single
stdlib-only file. tests/test_v7_constants.py asserts they stay in sync.
"""

BOARD_SIZE = 10
TURNS_PER_DAY = 24
SEASON_DAYS = 30
SHED_CAPACITY = 100
MAX_ORDERS = 10
STARTING_MONEY = 3000
LAND_COSTS = (1000, 2000, 4000)
SHOP_SELL_INTERVAL = 4
CENTER_SELL_INTERVAL = 24
SHOP_UNLOCK_INTERVAL = 3
MAX_SHOP_INSTANCES = 8

MARKET_I0 = 10000
PRICE_FLOOR = 1
HINGE_GAIN = 8.0

FARMER_MOVES = {
    "NORTH": (0, -1),
    "SOUTH": (0, 1),
    "EAST": (1, 0),
    "WEST": (-1, 0),
}

CROPS = {
    "WHEAT":      {"seed": 10, "first_yield_day": 2, "max_yield_day": 4, "interval": 0, "max_yield": 6, "ongoing": False},
    "CARROT":     {"seed": 20, "first_yield_day": 2, "max_yield_day": 3, "interval": 0, "max_yield": 4, "ongoing": False},
    "TOMATO":     {"seed": 50, "first_yield_day": 8, "max_yield_day": 8, "interval": 1, "max_yield": 4, "ongoing": True},
    "STRAWBERRY": {"seed": 100, "first_yield_day": 10, "max_yield_day": 10, "interval": 2, "max_yield": 4, "ongoing": True},
    "MELON":      {"seed": 80, "first_yield_day": 10, "max_yield_day": 12, "interval": 0, "max_yield": 6, "ongoing": False},
}

ANIMALS = {
    "GOOSE": {"cost": 300, "structure": "COOP",    "first_yield_day": 4, "interval": 1, "max_held": 4, "product": "EGG"},
    "COW":   {"cost": 400, "structure": "PASTURE", "first_yield_day": 8, "interval": 2, "max_held": 6, "product": "MILK"},
    "SHEEP": {"cost": 500, "structure": "PASTURE", "first_yield_day": 6, "interval": 3, "max_held": 6, "product": "WOOL"},
}

PRODUCTS = ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON", "EGG", "MILK", "WOOL", "FERTILIZER"]

SHOPS = {
    "BAKERY":         ["EGG", "WHEAT"],
    "PIZZA_SHOP":     ["MILK", "TOMATO", "WHEAT"],
    "BRUNCH_SPOT":    ["EGG", "WHEAT", "STRAWBERRY"],
    "YARN_STORE":     ["WOOL"],
    "ICE_CREAM_SHOP": ["STRAWBERRY", "MILK", "WHEAT"],
    "PET_CAFE":       ["CARROT"],
    "SMOOTHIE_SHOP":  ["STRAWBERRY", "MILK"],
    "FARMERS_MARKET": ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY"],
}

TOWN_CENTER_PRODUCTS = [p for p in PRODUCTS if p != "FERTILIZER"]

MARKET_PARAMS = {
    "WHEAT":      {"base":  25, "I0": MARKET_I0, "T": 400, "below_func": "sqrt",  "below_target": 0.80, "above_func": "log",    "above_target": 0.20},
    "CARROT":     {"base":  35, "I0": MARKET_I0, "T": 450, "below_func": "hinge", "below_target": 1.00, "above_func": "sqrt",   "above_target": 0.70},
    "TOMATO":     {"base":  60, "I0": MARKET_I0, "T": 200, "below_func": "hinge", "below_target": 0.40, "above_func": "sqrt",   "above_target": 0.60},
    "STRAWBERRY": {"base": 120, "I0": MARKET_I0, "T": 100, "below_func": "sqrt",  "below_target": 0.70, "above_func": "linear", "above_target": 1.60},
    "MELON":      {"base": 250, "I0": MARKET_I0, "T": 300, "below_func": "log",   "below_target": 0.20, "above_func": "sq",     "above_target": 3.60},
    "EGG":        {"base":  50, "I0": MARKET_I0, "T": 332, "below_func": "hinge", "below_target": 0.40, "above_func": "log",    "above_target": 0.20},
    "MILK":       {"base": 160, "I0": MARKET_I0, "T": 122, "below_func": "sqrt",  "below_target": 0.60, "above_func": "linear", "above_target": 1.60},
    "WOOL":       {"base": 200, "I0": MARKET_I0, "T": 105, "below_func": "log",   "below_target": 0.20, "above_func": "sq",     "above_target": 3.20},
    "FERTILIZER": {"base": 100, "I0": MARKET_I0, "T": 200, "below_func": "linear", "below_target": 0.40, "above_func": "linear", "above_target": 0.40},
}


# ==== agent/v7/economy.py ====
"""Market model for Kaggriculture 1.32.7.

Everything here is a pure function of observable market state. The price
function is a transcription of the engine's, including the `hinge` shape
introduced in 1.32.7 for carrot, tomato and egg.
"""
import math



def shape(func, x, T=None):
    x = max(0.0, x)
    if func == "linear":
        return x
    if func == "sq":
        return x * x
    if func == "sqrt":
        return math.sqrt(x)
    if func == "log":
        return math.log(1.0 + x)
    if func == "log10":
        return math.log10(1.0 + x)
    if func == "hinge":
        if not T or T <= 0:
            return x
        u = x / T
        return u + HINGE_GAIN * max(0.0, u - 1.0) ** 2
    return x


def market_price(item, inventory):
    """Exact quote for one unit at the given market inventory."""
    p = MARKET_PARAMS[item]
    base, I0, T = p["base"], p["I0"], p["T"]
    if inventory < I0:
        f = p["below_func"]
        amp = p["below_target"] * base / shape(f, T, T)
        price = base + amp * shape(f, I0 - inventory, T)
    else:
        f = p["above_func"]
        amp = p["above_target"] * base / shape(f, T, T)
        price = base - amp * shape(f, inventory - I0, T)
    return max(PRICE_FLOOR, int(round(price)))


def depth(inventory):
    """Units the market is below equilibrium. Positive means scarce."""
    return MARKET_I0 - inventory



_SHOP_TICKS_PER_DAY = TURNS_PER_DAY // SHOP_SELL_INTERVAL   # 6


def drain_per_day(unlocked_shops):
    """Units of each product the town removes from the market per day.

    Exact, not estimated: `unlocked_shops` is fully observable. Shops are drawn
    with replacement, so the same shop can appear more than once and each
    instance consumes independently. Single-product shops consume double.
    """
    out = {item: 0 for item in PRODUCTS}
    for name in unlocked_shops or ():
        products = SHOPS.get(name)
        if not products:
            continue
        mult = 2 if len(products) == 1 else 1
        for item in products:
            out[item] += mult * _SHOP_TICKS_PER_DAY
    for item in TOWN_CENTER_PRODUCTS:
        out[item] += 1
    return out


def walk_revenue(item, inventory, qty):
    """Revenue from selling `qty` units one at a time into the market.

    Units sold at the price floor do not raise market inventory, matching the
    engine, so the walk saturates instead of going negative.
    """
    total = 0
    inv = inventory
    for _ in range(max(0, int(qty))):
        price = market_price(item, inv)
        total += price
        if price > PRICE_FLOOR:
            inv += 1
    return total


def hold_value(item, inventory, drain_day, horizon_days):
    """What one unit fetches after the town drains for `horizon_days`."""
    future_inv = inventory - drain_day * horizon_days
    return market_price(item, int(round(future_inv)))


def sell_quantity(item, inventory, available, drain_day, horizon_days):
    """How many units to sell now.

    Sell the scarcity the town has already dug, keeping back the depth the town
    will restore over `horizon_days` so the price stays at its peak. Selling
    more than that erases scarcity faster than it regenerates and walks our own
    price down.
    """
    available = max(0, int(available))
    if available == 0:
        return 0
    if horizon_days <= 0:
        return available            # season over, holding is worth nothing
    if drain_day <= 0:
        return available            # nothing consumes it, so depth never returns
    keep = drain_day * horizon_days
    sellable = max(0, depth(inventory) - keep)
    return int(min(available, sellable))


# ==== agent/v7/world.py ====
"""Typed views over one Kaggriculture observation.

Nothing here decides anything. It exists so the planner, job board and market
never touch raw observation dicts, and so their tests can be written against a
small synthetic observation.
"""


def _get(obj, key, default=None):
    """Observations arrive as dicts locally and as attr-dicts inside the engine."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


class World:
    def __init__(self, obs):
        self.obs = obs
        self.seat = _get(obs, "player", 0) or 0
        self.step = _get(obs, "step", 0) or 0
        day = _get(obs, "day", 1)
        self.day = 1 if day is None else day
        hour = _get(obs, "hour", 0)
        self.hour = 0 if hour is None else hour
        self.days_remaining = max(0, SEASON_DAYS - self.day)

        farms = _get(obs, "farms", []) or []
        farm = farms[self.seat] if self.seat < len(farms) else {}
        self.farm = farm
        self.money = _get(farm, "money", 0.0) or 0.0
        self.hires_today = _get(farm, "hires_today", 0) or 0
        self.unlocked_quadrants = list(_get(farm, "unlocked_quadrants", []) or [])
        self.tiles = _get(farm, "tiles", []) or []
        self.size = len(self.tiles) or BOARD_SIZE

        private = _get(obs, "private", {}) or {}
        self.shed = dict(_get(private, "shed", {}) or {})
        self.shed_count = sum(v for k, v in self.shed.items() if k in PRODUCTS)
        self.seeds = dict(_get(private, "seeds", {}) or {})
        self.unit_inventories = [dict(i or {}) for i in
                                 (_get(private, "inventories", []) or [])]

        market = _get(obs, "market", {}) or {}
        self.market_inv = dict(_get(market, "inventory", {}) or {})
        town = _get(obs, "town", {}) or {}
        self.shops = list(_get(town, "unlocked_shops", []) or [])

        farmer = list(_get(farm, "farmer", [0, 0]) or [0, 0])
        hands = [list(h) for h in (_get(farm, "hands", []) or [])]
        self.unit_positions = [farmer] + hands

        half = self.size // 2
        self.shed_access = [[half - 1, half - 1], [half, half - 1],
                            [half - 1, half], [half, half]]
        self._shed_access_set = {tuple(p) for p in self.shed_access}

        self.plants = []
        self.animals = []
        self.empty_tiles = []
        self.weeds = []
        self.empty_structures = []
        self._scan_tiles()

    def _scan_tiles(self):
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                pos = [x, y]
                if tile is None:
                    self.empty_tiles.append(pos)
                    continue
                if not isinstance(tile, dict):
                    continue                       # "LOCKED"
                kind = tile.get("kind")
                if kind == "PLANT":
                    self.plants.append(self._plant_view(pos, tile))
                elif kind == "WEED":
                    self.weeds.append(pos)
                elif "animal" in tile and tile.get("animal"):
                    self.animals.append(self._animal_view(pos, tile))
                elif kind in ("COOP", "PASTURE"):
                    self.empty_structures.append((pos, kind))

    def _plant_view(self, pos, tile):
        crop = tile.get("crop")
        data = CROPS.get(crop, {})
        age = self.day - tile.get("planted_day", self.day)
        window_start = (data.get("max_yield_day", 0) + 1) // 2
        in_window = (not data.get("ongoing", False)
                     and window_start <= age <= data.get("max_yield_day", 0))
        if data.get("ongoing", False):
            in_window = age >= 1        # ongoing crops need water every day
        return {
            "pos": pos,
            "crop": crop,
            "yield_units": tile.get("yield_units", 0),
            "watered_today": bool(tile.get("watered_today")),
            "fertilized_until_day": tile.get("fertilized_until_day", -1),
            "planted_day": tile.get("planted_day", self.day),
            "age_days": age,
            "ongoing": bool(data.get("ongoing", False)),
            "harvestable": (tile.get("yield_units", 0) > 0
                            and age >= data.get("first_yield_day", 99)),
            "in_water_window": bool(in_window),
        }

    def _animal_view(self, pos, tile):
        animal = tile.get("animal")
        return {
            "pos": pos,
            "animal": animal,
            "product": ANIMALS.get(animal, {}).get("product"),
            "fed_today": bool(tile.get("fed_today")),
            "cared_today": bool(tile.get("cared_today")),
            "yield_units": tile.get("yield_units", 0),
            "fertilizer_available": bool(tile.get("fertilizer_available")),
            "pending_care_bonus": tile.get("pending_care_bonus", 0),
        }

    def tile(self, pos):
        x, y = pos
        if 0 <= y < len(self.tiles) and 0 <= x < len(self.tiles[y]):
            return self.tiles[y][x]
        return "LOCKED"

    def is_shed_adjacent(self, pos):
        return tuple(pos) in self._shed_access_set

    @staticmethod
    def distance(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    @staticmethod
    def step_toward(src, dst):
        """One legal move from src toward dst, or None if already there.

        Locked tiles are passable, so Manhattan stepping is always valid.
        """
        if src[0] == dst[0] and src[1] == dst[1]:
            return None
        if src[1] != dst[1]:
            return "SOUTH" if dst[1] > src[1] else "NORTH"
        return "EAST" if dst[0] > src[0] else "WEST"


# ==== agent/v7/meta.py ====
"""The converged top-field meta plan, transcribed 2026-08-15.

Across 30 freshly pulled 1.32.7 top-team replays, kawashigi (rank 1),
jasonstillchasin, Aqib Raza, researchstudio.site and ~15 more run the same
skeleton: a fixed hire schedule, the same two land-buy days, 10 cows + 4
sheep, wheat early then strawberries then wheat for feed, drip feed-buying,
and drip selling milk / strawberry / wool / fertilizer / surplus wheat.

This module encodes that plan as TARGETS for the planner and market modules,
not as a tape: every target is re-checked against live state (money, tiles,
structures, feed) each turn.
"""

# Hires per day. Byte-identical across the converged field (5 on day 0, none
# on day 1, then climbing to 11-12 hands by day 9, held until the end).
HIRE_SCHEDULE = [5, 0, 4, 5, 5, 4, 4, 8, 11, 12, 11, 12, 10, 11, 8, 12, 9,
                 12, 12, 12, 12, 12, 12, 12, 11, 11, 11, 11, 10, 8]
HIRE_PER_TURN = 6          # leave order slots free for buys and sells
HIRE_HOURS = 3
HIRE_CASH_FLOOR = 400

# Herd targets, in buy order. Measured from the #1 player's own 1.32.7 game
# (kawashigi ep 93263506): 6 cows + 8 sheep. Wool holds ~170-225 all season
# (the field does not flood it) while milk collapses to the floor by day 16,
# so the sheep-heavy herd is the stronger 1.32.7 play.
TARGET_COWS = 6
TARGET_SHEEP = 8

# The two land purchases (costs 1000 and 2000).
LAND_DAYS = (6, 10)
LAND_CASH_BUFFER = 1500

# Sell cadence: from which day each item is drip-sold for cash.
SELL_FERT_FROM_DAY = 1     # collected from animals; no town demand
SELL_WOOL_FROM_DAY = 7
SELL_MILK_FROM_DAY = 9
SELL_STRAW_FROM_DAY = 16
SELL_MELON_FROM_DAY = 10   # melon only ever sells in its day-10-12 window
FERT_STOCK_TARGET = 30     # kept back for fertilizing

# Wheat is feed first: sell only surplus above the herd's reserve.
WHEAT_RESERVE_FACTOR = 1.25
FEED_BUY_BELOW_FRACTION = 0.5   # buy wheat when shed < half the reserve
FEED_BUY_MAX_PER_DAY = 12

# Crop mix, measured from the #1 player's 1.32.7 game (ep 93263506): 12 melons
# day 0 (harvest + dump day 10-12 before the price crash), wheat on every free
# tile all season (111 plantings), strawberries from day 8 to ~40 tiles, a few
# carrots planted late (day ~22+) to catch the hinge's rising price.
MELON_TILES = 12
STRAWBERRY_FROM_DAY = 6
TARGET_STRAWBERRY_TILES = 40
CARROT_FROM_DAY = 22
TARGET_CARROT_TILES = 8

SEED_STOCK_TARGET = 6


# ==== agent/v7/planner.py ====
"""Value-driven allocation: what to plant, buy and build, at live prices.

The crop and animal choices follow the converged top-field meta plan
(agent/v7/meta.py): 10 cows / 4 sheep, wheat early, strawberries from day 8
up to the target tile count, wheat fills the rest for feed. The free-market
scoring methods remain available for scoring diagnostics, but the decisions
the agent acts on are the meta targets.
"""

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
        """The measured #1-player mix: 12 melons day 0, strawberries from
        day 8 to the target tile count, wheat fills every free tile, a few
        carrots late to catch the hinge's rising price."""
        melons = sum(1 for p in self.w.plants if p["crop"] == "MELON")
        if self.w.day < 2 and melons < MELON_TILES:
            crop = "MELON"
        else:
            carrots = sum(1 for p in self.w.plants if p["crop"] == "CARROT")
            if self.w.day >= CARROT_FROM_DAY and carrots < TARGET_CARROT_TILES:
                crop = "CARROT"
            elif self.w.day >= STRAWBERRY_FROM_DAY:
                strawberries = sum(1 for p in self.w.plants
                                   if p["crop"] == "STRAWBERRY")
                crop = ("STRAWBERRY" if strawberries < TARGET_STRAWBERRY_TILES
                        else "WHEAT")
            else:
                crop = "WHEAT"
        if CROPS[crop]["seed"] > self.w.money:
            return None
        if self.w.days_remaining < CROPS[crop]["first_yield_day"]:
            return None        # cannot mature before the season ends
        return crop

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
        """The measured #1-player herd, bought in parallel like the field
        (2 cows and 2 sheep in the first days, alternating pairs, all 14
        placed by ~day 10): 6 cows + 8 sheep."""
        if self.w.days_remaining < 3:
            return None        # nothing pays back this late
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
        """Structure to build on a free tile so a bought animal has a home."""
        kind = self.best_animal()
        if kind is None:
            return None
        want = ANIMALS[kind]["structure"]
        # Homes only for the herd we still need, not for animals already on
        # the field or waiting in the shed.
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
        """Wheat to keep back for the herd: the same rolling two-day feed
        buffer the buy side maintains, so surplus above it sells freely."""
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
        # Only worth it once the land we own is basically full.
        return len(self.w.empty_tiles) <= 4

    def land_cost(self):
        bought = max(0, len(self.w.unlocked_quadrants) - 1)
        return LAND_COSTS[min(bought, len(LAND_COSTS) - 1)]


# ==== agent/v7/jobs.py ====
"""Enumerate the work available this turn and hand it to the units.

Assignment is recomputed from scratch every turn and holds no state, so there
are no stale targets to go wrong. Units are matched to jobs greedily by value
over travel distance.
"""
from collections import namedtuple


Job = namedtuple("Job", "value pos action units")

FERTILIZER_WORTH_COLLECTING = 10
WHEAT_CARRY = 4


def _carriers(world, item):
    """Indices of units holding `item`. FEED and PLACE act on unit inventory."""
    return frozenset(i for i, inv in enumerate(world.unit_inventories)
                     if inv.get(item, 0) > 0)


def build_jobs(world, planner):
    jobs = []
    wheat_carriers = _carriers(world, "WHEAT")
    fert_carriers = _carriers(world, "FERTILIZER")
    unfed = [a for a in world.animals if not a["fed_today"]]

    for a in world.animals:
        if not a["fed_today"] and wheat_carriers:
            jobs.append(Job(100.0, a["pos"], ["FEED"], wheat_carriers))
        if a["fed_today"] and not a["cared_today"]:
            jobs.append(Job(90.0, a["pos"], ["CARE"], None))
        if a["yield_units"] > 0:
            jobs.append(Job(80.0 + 6.0 * a["yield_units"], a["pos"],
                            ["HARVEST"], None))
        if a["fertilizer_available"]:
            price = market_price("FERTILIZER",
                                 world.market_inv.get("FERTILIZER", MARKET_I0))
            if price > FERTILIZER_WORTH_COLLECTING:
                jobs.append(Job(96.0, a["pos"], ["COLLECT_FERTILIZER"], None))

    # One pickup job per unfed animal, so enough carriers get loaded.
    # Capped: a pickup job at distance 0 outranks a water job at distance 5
    # in the greedy assignment, and a permanent pickup pool starves watering.
    if unfed and world.shed.get("WHEAT", 0) > 0:
        empty_handed = frozenset(i for i in range(len(world.unit_positions))
                                 if i not in wheat_carriers)
        if empty_handed:
            for _ in range(min(2, len(unfed))):
                jobs.append(Job(95.0, world.shed_access[0], ["PICKUP", "WHEAT", WHEAT_CARRY],
                                empty_handed))

    for p in world.plants:
        if not p["watered_today"]:
            # Watering is the field's top chore (892 waters a game vs 314
            # feeds): a plant skipped for two days dies, and dead plants
            # starve every downstream line.
            jobs.append(Job(102.0 if p["in_water_window"] else 25.0,
                            p["pos"], ["WATER"], None))
        if p["harvestable"]:
            jobs.append(Job(60.0 + 4.0 * p["yield_units"], p["pos"],
                            ["HARVEST"], None))
        if (fert_carriers and p["in_water_window"]
                and p["fertilized_until_day"] < world.day):
            # The field fertilizes every strawberry: fertilized+watered
            # yields 2 per production instead of 1, doubling the line.
            jobs.append(Job(93.0, p["pos"], ["FERTILIZE"], fert_carriers))

    structure = planner.wanted_structure()
    crop = planner.best_crop()
    plantable = crop if crop and world.seeds.get(crop, 0) > 0 else None
    built = 0
    planted = 0
    for pos in world.empty_tiles:
        if structure:
            jobs.append(Job(94.0, pos, ["BUILD_COOP" if structure == "COOP"
                                        else "BUILD_PASTURE"], None))
            built += 1
            if built >= 3:
                structure = None              # a few per turn, not one
        elif plantable and planted < 8:
            # Plant at the field's rate (~6-8 tiles a day): a planting burst
            # outruns the watering capacity and the young plants die.
            jobs.append(Job(84.0, pos, ["PLANT", plantable], None))
            planted += 1

    for pos in world.weeds:
        jobs.append(Job(20.0, pos, ["DIG"], None))

    # A bought animal lands in the shed. Someone has to carry it to a structure
    # or it sits there for the rest of the season.
    for pos, kind in world.empty_structures:
        for animal, data in ANIMALS.items():
            if data["structure"] != kind:
                continue
            holders = _carriers(world, animal)
            if holders:
                jobs.append(Job(98.0, pos, ["PLACE", animal, 1], holders))
            elif world.shed.get(animal, 0) > 0:
                free = frozenset(i for i in range(len(world.unit_positions))
                                 if i not in wheat_carriers)
                if free:
                    for shed_pos in world.shed_access:
                        jobs.append(Job(97.0, shed_pos,
                                        ["PICKUP", animal, 1], free))

    # Produce reaches the shed automatically at end of day; running it in
    # early costs a walk to the shed that the end-of-day drop makes free, so
    # no PLACE-produce jobs are generated.

    return jobs


def assign(world, jobs):
    """One action list per unit, index 0 is the farmer."""
    n_units = len(world.unit_positions)
    actions = [None] * n_units
    taken_units = set()

    # Units carrying an animal must deliver it: without a lock they get
    # hijacked every other turn by adjacent chores (a WATER job at distance 1
    # outbids a PLACE at distance 7) and the animal never reaches the field.
    for idx, inv in enumerate(world.unit_inventories):
        if idx >= n_units:
            break
        for animal, data in ANIMALS.items():
            if inv.get(animal, 0) <= 0:
                continue
            targets = [s[0] for s in world.empty_structures
                       if s[1] == data["structure"]]
            if not targets:
                break
            tgt = min(targets,
                      key=lambda s: world.distance(world.unit_positions[idx], s))
            move = world.step_toward(world.unit_positions[idx], tgt)
            actions[idx] = ["PLACE", animal, 1] if move is None else [move]
            taken_units.add(idx)
            break

    # Same lock for animals waiting in the shed: one unit per waiting animal
    # walks to the shed and picks it up, or the distance-scaled scoring never
    # sends anyone there.
    for animal, data in ANIMALS.items():
        waiting = world.shed.get(animal, 0) or 0
        if waiting <= 0:
            continue
        if not any(s[1] == data["structure"] for s in world.empty_structures):
            continue
        for _ in range(min(waiting, n_units - len(taken_units))):
            best = None
            for u_idx, pos in enumerate(world.unit_positions):
                if u_idx in taken_units:
                    continue
                d = min(world.distance(pos, sa) for sa in world.shed_access)
                if best is None or d < best[0]:
                    best = (d, u_idx)
            if best is None:
                break
            u_idx = best[1]
            tgt = min(world.shed_access,
                      key=lambda sa: world.distance(world.unit_positions[u_idx], sa))
            move = world.step_toward(world.unit_positions[u_idx], tgt)
            actions[u_idx] = ["PICKUP", animal, 1] if move is None else [move]
            taken_units.add(u_idx)

    # Same lock for wheat carriers while any animal is unfed: feed first, but
    # only one carrier per hungry animal — locking every carrier starves the
    # watering and kills the crops.
    hungry = [a for a in world.animals if not a["fed_today"]]
    if hungry:
        assigned = 0
        for idx, inv in enumerate(world.unit_inventories):
            if idx >= n_units or idx in taken_units:
                continue
            if inv.get("WHEAT", 0) <= 0:
                continue
            tgt = hungry[assigned % len(hungry)]["pos"]
            move = world.step_toward(world.unit_positions[idx], tgt)
            actions[idx] = ["FEED"] if move is None else [move]
            taken_units.add(idx)
            assigned += 1
            if assigned >= len(hungry):
                break

    if not jobs and taken_units:
        return [a if a else ["PASS"] for a in actions]
    if not jobs:
        return [["PASS"] for _ in range(n_units)]

    pairs = []
    for j_idx, job in enumerate(jobs):
        for u_idx, pos in enumerate(world.unit_positions):
            if u_idx in taken_units:
                continue
            if job.units is not None and u_idx not in job.units:
                continue
            dist = world.distance(pos, job.pos)
            pairs.append((job.value / (1.0 + dist), u_idx, j_idx))
    pairs.sort(key=lambda t: (-t[0], t[1], t[2]))

    taken_jobs = set()
    for _score, u_idx, j_idx in pairs:
        if u_idx in taken_units or j_idx in taken_jobs:
            continue
        taken_units.add(u_idx)
        taken_jobs.add(j_idx)
        job = jobs[j_idx]
        pos = world.unit_positions[u_idx]
        move = world.step_toward(pos, job.pos)
        actions[u_idx] = [str(a) for a in job.action] if move is None else [move]
        if len(taken_units) == n_units:
            break

    return [a if a else ["PASS"] for a in actions]


# ==== agent/v7/market.py ====
"""Build the market order list for one turn.

Follows the converged top-field meta plan (agent/v7/meta.py): hires per the
field's schedule, the two scheduled land buys, herd purchases toward 10 cows
/ 4 sheep, drip feed-buying, and drip sells of milk / strawberry / wool /
fertilizer / surplus wheat from the field's start days. The drain-matched
sell rule from economy still governs the hinge items (carrot, tomato, egg)
if any are ever produced.
"""

HOLD_HORIZON_DAYS = 3.0
SHED_PRESSURE = 90
SHED_RELIEF_TARGET = 70
FERTILIZER_BUY_BELOW = 12
HINGE_ITEMS = ("CARROT", "TOMATO", "EGG")
META_SELL_FROM = {
    "FERTILIZER": SELL_FERT_FROM_DAY,
    "WOOL": SELL_WOOL_FROM_DAY,
    "MILK": SELL_MILK_FROM_DAY,
    "STRAWBERRY": SELL_STRAW_FROM_DAY,
    "MELON": SELL_MELON_FROM_DAY,
}


def build_orders(world, planner):
    head = []
    sells = []
    drain = planner.drain
    horizon = min(HOLD_HORIZON_DAYS, float(world.days_remaining))

    # ------------------------------------------------------------ labour
    # The field's byte-identical hire schedule, capped per turn so the
    # 10-order cap always leaves room for buys and sells.
    if world.hour < HIRE_HOURS:
        day_target = HIRE_SCHEDULE[min(int(world.day), len(HIRE_SCHEDULE) - 1)]
        if world.hires_today < day_target and world.money > HIRE_CASH_FLOOR:
            want = min(HIRE_PER_TURN, day_target - world.hires_today)
            head.extend([["HIRE"]] * want)

    # ------------------------------------------------------------- land
    if int(world.day) in LAND_DAYS:
        cost = planner.land_cost()
        if world.money >= cost + LAND_CASH_BUFFER:
            head.append(["BUY_LAND"])

    # ---------------------------------------------------------- animals
    kind = planner.best_animal()
    if kind and any(s[1] == ANIMALS[kind]["structure"]
                    for s in world.empty_structures):
        # buy two at a time like the field, but never more than empty homes
        homes = sum(1 for s in world.empty_structures
                    if s[1] == ANIMALS[kind]["structure"])
        if world.shed.get(kind, 0) == 0:
            qty = min(2, homes, int(world.money // ANIMALS[kind]["cost"]))
            if qty > 0:
                head.append(["BUY_ANIMAL", kind, qty])

    # ------------------------------------------------------------ seeds
    crop = planner.best_crop()
    if crop and world.seeds.get(crop, 0) < SEED_STOCK_TARGET and world.empty_tiles:
        # The field buys all 12 melon seeds on day 0 so the opening tiles are
        # melons, not wheat.
        want_target = (MELON_TILES if crop == "MELON" and world.day < 2
                       else SEED_STOCK_TARGET)
        want = want_target - world.seeds.get(crop, 0)
        # Never spend the money the day's hires will need, never buy more
        # seeds than tiles that can take them right now, and never more than
        # the hands can plant this turn.
        afford = int(max(0, world.money - HIRE_CASH_FLOOR - 500)
                     // CROPS[crop]["seed"])
        want = min(want, afford, len(world.empty_tiles),
                   len(world.unit_positions))
        if want > 0:
            head.append(["BUY_SEED", crop, want])

    # ------------------------------------------------------ feed buying
    # The field drip-buys 189-266 wheat a game, sized to the actual herd.
    # Only ever buy for animals that exist: a hoard bought for a future herd
    # fills the shed and starves the farm of cash.
    held_wheat = world.shed.get("WHEAT", 0)
    for inv in world.unit_inventories:
        held_wheat += inv.get("WHEAT", 0)
    wheat_price = market_price(
        "WHEAT", world.market_inv.get("WHEAT", MARKET_I0))
    need = len(world.animals) * 2            # a two-day buffer for the herd
    # The field drip-buys wheat nearly every day (643 units a game), mostly
    # early while it is cheap, and sells the harvest surplus back at the
    # rising end-of-season price. Buy the buffer when short, and buy a little
    # extra whenever the price is genuinely cheap.
    want = 0
    if world.animals:
        if held_wheat < need:
            want = min(need - held_wheat, FEED_BUY_MAX_PER_DAY)
        elif (wheat_price < MARKET_PARAMS["WHEAT"]["base"] * 1.2
              and held_wheat < need + 20):
            want = min((need + 20) - held_wheat, 8)
    want = max(0, min(want, SHED_CAPACITY - world.shed_count,
                      int(world.money // max(1, wheat_price))))
    if want > 0:
        head.append(["BUY_PRODUCT", "WHEAT", want])

    # ------------------------------------------------------- fertilizer
    fert_price = market_price("FERTILIZER",
                              world.market_inv.get("FERTILIZER", MARKET_I0))
    held_fert = world.shed.get("FERTILIZER", 0)
    if fert_price <= FERTILIZER_BUY_BELOW and held_fert < FERT_STOCK_TARGET:
        want = FERT_STOCK_TARGET - held_fert
        room = SHED_CAPACITY - world.shed_count
        want = min(want, room, int(world.money // max(1, fert_price)))
        if want > 0:
            head.append(["BUY_PRODUCT", "FERTILIZER", want])

    # ------------------------------------------------------------ sells
    reserve = planner.wheat_reserve()
    reserve_map = {"WHEAT": reserve}
    if fert_price <= FERTILIZER_BUY_BELOW:
        reserve_map["FERTILIZER"] = FERT_STOCK_TARGET

    for item in PRODUCTS:
        available = world.shed.get(item, 0) - reserve_map.get(item, 0)
        if available <= 0:
            continue
        inv = world.market_inv.get(item, MARKET_I0)
        if item in META_SELL_FROM and world.day >= META_SELL_FROM[item]:
            # the field drip-sells these freely: their prices are already
            # flooded by the meta, so holding never pays
            qty = available
        elif item == "WHEAT":
            qty = available          # surplus above the feed reserve sells
        elif item in HINGE_ITEMS:
            # the hinge markets are the one place scarcity still pays
            qty = sell_quantity(item, inv, available, drain.get(item, 0),
                                horizon)
        else:
            continue
        if qty > 0:
            sells.append((walk_revenue(item, inv, qty), item, qty))

    # Shed overflow is destroyed at end of day, so relieve pressure at any
    # price, regardless of whether other items are selling normally.
    if world.shed_count >= SHED_PRESSURE:
        surplus = []
        for item in PRODUCTS:
            available = world.shed.get(item, 0) - reserve_map.get(item, 0)
            if available > 0:
                inv = world.market_inv.get(item, MARKET_I0)
                surplus.append((market_price(item, inv), item, available))
        surplus.sort(reverse=True)
        to_shed = world.shed_count - SHED_RELIEF_TARGET
        for _price, item, available in surplus:
            if to_shed <= 0:
                break
            qty = min(available, to_shed)
            inv = world.market_inv.get(item, MARKET_I0)
            sells.append((walk_revenue(item, inv, qty), item, qty))
            to_shed -= qty

    sells.sort(reverse=True)
    orders = head[:MAX_ORDERS]
    for _rev, item, qty in sells:
        if len(orders) >= MAX_ORDERS:
            break
        orders.append(["SELL", item, int(qty)])
    return orders


# ==== v8: tape + Market Pulse layers ====
"""v8: the v7 tape + the Market Pulse layers (from the 2883-score notebook).

The tape is the proven 139k core. On top of it, three LOCAL, money-safe
adaptive layers (reimplemented from andrewsokolovsky's "Breaking the Tie
2883 score" notebook, adapted to the kawashigi tape):

  1. WEED recovery (route-drift repair): when a unit's BUILD/PLANT action
     lands on a weed, dig it and replay the tape's next 8 steps for that
     unit, so the choreography re-syncs. Local and per-unit: no money or
     other units touched.
  2. One-turn premium sale lead: on quiet market turns (no town demand
     that step), sell MELON/MILK/STRAWBERRY/WOOL one turn before the tape's
     scheduled sale, catching the price before the town consumption dips
     it. A "due" ledger settles the advanced sale so the tape's own order
     never double-sells.
  3. Final-step cash sweep: project the shed after the units' DROP/PICKUP/
     PLACE resolve, then sell every remaining product on the last turn.

These are the measured "guaranteed improvements" in the direction you
wanted: small, local, and they never change WHAT the tape produces - only
when a blocked action is retried and when already-produced goods are sold.
"""
import json

# ------------------------------------------------------------------ state

_PREMIUM_PRODUCTS = ("MELON", "MILK", "STRAWBERRY", "WOOL")
_SELLABLE_PRODUCTS = ("WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON",
                      "EGG", "MILK", "WOOL", "FERTILIZER")
_WEED_REPLAY_STEPS = 8
_SHOP_PRODUCTS = {
    "BAKERY": ("EGG", "WHEAT"),
    "PIZZA_SHOP": ("MILK", "TOMATO", "WHEAT"),
    "BRUNCH_SPOT": ("EGG", "WHEAT", "STRAWBERRY"),
    "YARN_STORE": ("WOOL",),
    "ICE_CREAM_SHOP": ("STRAWBERRY", "MILK", "WHEAT"),
    "PET_CAFE": ("CARROT",),
    "SMOOTHIE_SHOP": ("STRAWBERRY", "MILK"),
    "FARMERS_MARKET": ("WHEAT", "CARROT", "TOMATO", "STRAWBERRY"),
}
_FINAL_STEP = 718


class AdaptiveTapeAgent:
    def __init__(self, tape):
        self.tape = tape
        self.step = 0
        self.weed_state = {}
        self.lead_state = {}

    # ------------------------------------------------------------- helpers

    def _trace_unit_action(self, step, actor):
        trace = self.tape[min(max(int(step), 0), len(self.tape) - 1)] or {}
        if actor == "farmer":
            return list(trace.get("farmer") or ["PASS"])
        hands = trace.get("hands", []) or []
        return list(hands[actor] if actor < len(hands) else ["PASS"])

    def _tile_at(self, w, position):
        try:
            x, y = int(position[0]), int(position[1])
            return w.tiles[y][x]
        except (IndexError, TypeError, ValueError):
            return "LOCKED"

    # ---------------------------------------------------- 1. weed recovery

    def _weed_repair(self, w, act):
        seat = w.seat
        game = self.weed_state.get(seat)
        step = self.step
        if game is None or step == 0 or step < int(game.get("last_step", -1)):
            game = {"last_step": step, "active": {}}
            self.weed_state[seat] = game
        game["last_step"] = step

        positions = w.unit_positions
        unit_actions = [list(a) for a in
                        [act.get("farmer") or ["PASS"]] + list(act.get("hands") or [])]
        while len(unit_actions) < len(positions):
            unit_actions.append(["PASS"])
        active = game.setdefault("active", {})

        for actor, transaction in list(active.items()):
            index = 0 if actor == "farmer" else int(actor) + 1
            if index >= len(unit_actions):
                active.pop(actor, None)
                continue
            age = step - int(transaction["start"])
            if age == 1:
                unit_actions[index] = list(transaction["intended"])
            elif 2 <= age <= 1 + _WEED_REPLAY_STEPS:
                unit_actions[index] = self._trace_unit_action(step - 1, actor)
            else:
                active.pop(actor, None)

        for index, (position, intended) in enumerate(zip(positions, unit_actions)):
            actor = "farmer" if index == 0 else index - 1
            if actor in active or not isinstance(intended, list) or not intended:
                continue
            if intended[0] not in ("BUILD_PASTURE", "PLANT"):
                continue
            tile = self._tile_at(w, position)
            if not isinstance(tile, dict) or tile.get("kind") != "WEED":
                continue
            active[actor] = {"start": step, "intended": list(intended)}
            unit_actions[index] = ["DIG"]

        return {"farmer": unit_actions[0], "hands": unit_actions[1:],
                "market": act.get("market") or []}

    # ------------------------------------------- 2. one-turn premium lead

    def _town_demand(self, obs, item, step):
        demand = 1 if item != "FERTILIZER" and step % 24 == 0 else 0
        if step % 4 != 0:
            return demand
        town = obs.get("town") if isinstance(obs, dict) else getattr(obs, "town", {})
        for shop in list((town or {}).get("unlocked_shops", []) or []):
            products = _SHOP_PRODUCTS.get(shop, ())
            if item in products:
                demand += 2 if len(products) == 1 else 1
        return demand

    def _next_sale_quantity(self, step, item):
        future = step + 1
        if not 0 <= future < len(self.tape):
            return 0
        return sum(
            max(0, int(order[2]))
            for order in (self.tape[future].get("market") or [])
            if len(order) >= 3 and order[0] == "SELL" and order[1] == item
        )

    def _lead(self, obs, step):
        seat = 1 if int((obs.get("player", 0) if isinstance(obs, dict)
                         else getattr(obs, "player", 0)) or 0) == 1 else 0
        state = self.lead_state.get(seat)
        if state is None or step == 0 or step < int(state.get("last_step", -1)):
            state = {"last_step": step, "due_step": -1, "due": {}}
            self.lead_state[seat] = state
        state["last_step"] = step
        if 0 <= int(state.get("due_step", -1)) < step:
            state["due_step"], state["due"] = -1, {}
        return state

    def _settle_advanced_sale(self, act, state, step):
        if int(state.get("due_step", -1)) != step:
            return act
        due = {str(k): max(0, int(v)) for k, v in dict(state.get("due", {})).items()}
        market = []
        for raw in act.get("market") or []:
            order = list(raw)
            if (len(order) >= 3 and order[0] == "SELL"
                    and order[1] in due and due[order[1]] > 0):
                requested = max(0, int(order[2]))
                reduction = min(requested, due[order[1]])
                requested -= reduction
                due[order[1]] -= reduction
                if requested <= 0:
                    continue
                order[2] = requested
            market.append(order)
        act["market"] = market[:10]
        state["due_step"], state["due"] = -1, {}
        return act

    def _apply_premium_lead(self, act, obs, state, step):
        shed = (obs.get("private") if isinstance(obs, dict)
                else getattr(obs, "private", {}) or {})
        shed = dict(shed.get("shed", {}) or {})
        moved = {}
        act = dict(act)
        market = [list(o) for o in (act.get("market") or [])]
        for item in _PREMIUM_PRODUCTS:
            target = self._next_sale_quantity(step, item)
            if target <= 0 or self._town_demand(obs, item, step) > 0:
                continue
            stock = max(0, int(shed.get(item, 0) or 0))
            reserve = sum(
                max(0, int(o[2])) for o in market
                if len(o) >= 3 and o[0] == "SELL" and o[1] == item)
            quantity = min(target, max(0, stock - reserve))
            if quantity <= 0:
                continue
            existing = next((o for o in market if len(o) >= 3
                             and o[0] == "SELL" and o[1] == item), None)
            if existing is not None:
                existing[2] = max(0, int(existing[2])) + quantity
            elif len(market) < 10:
                market.append(["SELL", item, quantity])
            else:
                continue
            moved[item] = moved.get(item, 0) + quantity
        if moved:
            act["market"] = market[:10]
            state["due_step"] = step + 1
            state["due"] = moved
        return act

    # -------------------------------------------------- 3. final cash sweep

    def _project_shed_after_units(self, w, act):
        shed = dict((str(k), max(0, int(v))) for k, v in w.shed.items())
        inventories = [dict((str(k), max(0, int(v)))
                            for k, v in inv.items())
                       for inv in w.unit_inventories]
        positions = w.unit_positions
        orders = [act.get("farmer") or ["PASS"]] + list(act.get("hands") or [])
        access = {(p[0], p[1]) for p in w.shed_access}

        def room():
            return max(0, 100 - sum(shed.values()))

        structures = {"COW": "PASTURE", "SHEEP": "PASTURE", "GOOSE": "COOP"}
        for actor, order in enumerate(orders):
            if actor >= len(positions) or actor >= len(inventories):
                continue
            if not isinstance(order, list) or not order:
                continue
            pos = positions[actor]
            if not isinstance(pos, (list, tuple)) or len(pos) < 2:
                continue
            x, y = int(pos[0]), int(pos[1])
            at_shed = (x, y) in access
            inventory = inventories[actor]
            op = order[0]
            if op == "PICKUP" and at_shed and len(order) >= 2:
                item = str(order[1])
                requested = max(0, int(order[2])) if len(order) >= 3 else 1
                qty = min(requested, shed.get(item, 0))
                if qty:
                    shed[item] = shed.get(item, 0) - qty
                    inventory[item] = inventory.get(item, 0) + qty
                continue
            if op == "DROP" and at_shed:
                for item, available in list(inventory.items()):
                    qty = min(max(0, int(available or 0)), room())
                    if qty:
                        shed[item] = shed.get(item, 0) + qty
                    inventory.pop(item, None)
                continue
            if op != "PLACE" or len(order) < 2:
                continue
            item = str(order[1])
            structure = structures.get(item)
            tile = self._tile_at(w, pos)
            placed = (structure is not None and isinstance(tile, dict)
                      and tile.get("kind") == structure
                      and "animal" not in tile)
            if placed or not at_shed:
                continue
            qty = min(max(0, int(order[2])) if len(order) >= 3 else 1,
                      inventory.get(item, 0), room())
            if qty:
                inventory[item] = inventory.get(item, 0) - qty
                shed[item] = shed.get(item, 0) + qty
        return shed

    def _final_cash_sweep(self, w, act, step):
        if step < _FINAL_STEP:
            return act
        projected = self._project_shed_after_units(w, act)
        market = [list(o) for o in (act.get("market") or [])]
        sell_orders = {}
        committed = {}
        for index, order in enumerate(market):
            if len(order) >= 3 and order[0] == "SELL":
                item = str(order[1])
                sell_orders.setdefault(item, index)
                committed[item] = committed.get(item, 0) + max(0, int(order[2]))
        prices = dict(w.market_prices if hasattr(w, "market_prices") else {}) or {}
        if not prices:
            try:
                m = (w.obs.get("market") if isinstance(w.obs, dict)
                     else getattr(w.obs, "market", {}))
                prices = dict(m.get("prices", {}) or {})
            except Exception:
                prices = {}
        remaining = []
        for item in _SELLABLE_PRODUCTS:
            available = max(0, int(projected.get(item, 0) or 0))
            extra = max(0, available - committed.get(item, 0))
            if extra:
                remaining.append((float(prices.get(item, 0) or 0), item, extra))
        for _, item, extra in sorted(remaining, reverse=True):
            if item in sell_orders:
                market[sell_orders[item]][2] = (max(0, int(market[sell_orders[item]][2]))
                                                + extra)
        for _, item, extra in sorted(remaining, reverse=True):
            if item in sell_orders or len(market) >= 10:
                continue
            market.append(["SELL", item, extra])
        act["market"] = market[:10]
        return act

    # ------------------------------------------------------------- entry

    def __call__(self, obs):
        act = self.tape[self.step] if self.step < len(self.tape) else None
        self.step += 1
        if act is None:
            n_hands = 0
            try:
                farms = obs.get("farms") if isinstance(obs, dict) else getattr(obs, "farms", None)
                seat = obs.get("player", 0) if isinstance(obs, dict) else getattr(obs, "player", 0)
                n_hands = len(farms[seat or 0].get("hands") or [])
            except Exception:
                n_hands = 0
            return {"farmer": ["PASS"], "hands": [["PASS"]] * n_hands, "market": []}
        try:
            w = World(obs)
            step = self.step - 1
            # Every layer is fail-safe: a layer failure must return the
            # action UNCHANGED, never fall back to PASS (the platform's obs
            # shape differs subtly from the local runner's in ways we cannot
            # reproduce locally - a broken layer silently costs the game).
            act = dict(act)
            try:
                act = self._weed_repair(w, dict(act))
            except Exception:
                pass
            state = self._lead(obs, step)
            try:
                act = self._settle_advanced_sale(act, state, step)
            except Exception:
                pass
            try:
                act = self._apply_premium_lead(act, obs, state, step)
            except Exception:
                pass
            try:
                act = self._final_cash_sweep(w, act, step)
            except Exception:
                pass
            n_hands = max(0, len(w.unit_positions) - 1)
            hands = list(act.get("hands") or [])[:n_hands]
            while len(hands) < n_hands:
                hands.append(["PASS"])
            return {"farmer": act.get("farmer") or ["PASS"],
                    "hands": hands,
                    "market": act.get("market") or []}
        except Exception:
            n_hands = 0
            try:
                farms = obs.get("farms") if isinstance(obs, dict) else getattr(obs, "farms", None)
                seat = obs.get("player", 0) if isinstance(obs, dict) else getattr(obs, "player", 0)
                n_hands = len(farms[seat or 0].get("hands") or [])
            except Exception:
                n_hands = 0
            return {"farmer": ["PASS"], "hands": [["PASS"]] * n_hands, "market": []}


_TAPE = json.loads("""[{"farmer": ["BUILD_PASTURE"], "hands": [], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_ANIMAL", "COW", 2], ["BUY_ANIMAL", "SHEEP", 2], ["BUY_SEED", "WHEAT", 7], ["BUY_SEED", "MELON", 12], ["BUY_PRODUCT", "WHEAT", 6]]}, {"farmer": ["PICKUP", "SHEEP", 1], "hands": [["WEST"], ["NORTH"], ["WEST"], ["WEST"], ["WEST"]], "market": [["SELL", "WHEAT", 3]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "SHEEP", 1], ["NORTH"], ["NORTH"], ["BUILD_PASTURE"], ["WEST"]], "market": []}, {"farmer": ["BUILD_PASTURE"], "hands": [["NORTH"], ["NORTH"], ["PICKUP", "COW", 1], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["PLACE", "SHEEP", 1], "hands": [["WEST"], ["NORTH"], ["PLACE", "COW", 1], ["BUILD_PASTURE"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["PLACE", "SHEEP", 1], ["PLANT", "WHEAT"], ["PICKUP", "WHEAT", 1], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["WEST"], ["WATER"], ["NORTH"], ["PLANT", "MELON"], ["PLANT", "WHEAT"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["SOUTH"], "hands": [["PLANT", "MELON"], ["WEST"], ["FEED"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 1], "hands": [["WATER"], ["NORTH"], ["CARE"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["WEST"], ["PLANT", "WHEAT"], ["SOUTH"], ["PLANT", "MELON"], ["NORTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["PLANT", "MELON"], ["WATER"], ["PICKUP", "COW", 1], ["WATER"], ["PLANT", "WHEAT"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["WEST"], ["WEST"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["WEST"], ["PLACE", "COW", 1], ["WEST"], ["WEST"]], "market": [["BUY_PRODUCT", "WHEAT", 1]]}, {"farmer": ["NORTH"], "hands": [["PLANT", "MELON"], ["PLANT", "WHEAT"], ["WEST"], ["PLANT", "WHEAT"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["WATER"], ["WATER"], ["WEST"], ["WATER"], ["PLANT", "WHEAT"]], "market": []}, {"farmer": ["NORTH"], "hands": [["WEST"], ["EAST"], ["PLANT", "MELON"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["PLANT", "MELON"], "hands": [["PLANT", "MELON"], ["EAST"], ["WATER"], ["PLANT", "MELON"], ["SOUTH"]], "market": []}, {"farmer": ["WATER"], "hands": [["WATER"], ["EAST"], ["WEST"], ["WATER"], ["SOUTH"]], "market": []}, {"farmer": ["PASS"], "hands": [["SOUTH"], ["PLANT", "MELON"], ["PLANT", "MELON"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PLANT", "MELON"], ["WATER"], ["WATER"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 3], "hands": [], "market": []}, {"farmer": ["FEED"], "hands": [], "market": []}, {"farmer": ["WEST"], "hands": [], "market": []}, {"farmer": ["FEED"], "hands": [], "market": []}, {"farmer": ["CARE"], "hands": [], "market": []}, {"farmer": ["NORTH"], "hands": [], "market": []}, {"farmer": ["FEED"], "hands": [], "market": []}, {"farmer": ["CARE"], "hands": [], "market": []}, {"farmer": ["EAST"], "hands": [], "market": []}, {"farmer": ["SOUTH"], "hands": [], "market": []}, {"farmer": ["CARE"], "hands": [], "market": []}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [], "market": []}, {"farmer": ["NORTH"], "hands": [], "market": []}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [], "market": []}, {"farmer": ["WEST"], "hands": [], "market": []}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [], "market": []}, {"farmer": ["EAST"], "hands": [], "market": []}, {"farmer": ["SOUTH"], "hands": [], "market": []}, {"farmer": ["PLACE", "FERTILIZER", 3], "hands": [], "market": [["SELL", "FERTILIZER", 3], ["BUY_PRODUCT", "WHEAT", 5]]}, {"farmer": ["PICKUP", "WHEAT", 1], "hands": [], "market": []}, {"farmer": ["NORTH"], "hands": [], "market": []}, {"farmer": ["FEED"], "hands": [], "market": []}, {"farmer": ["CARE"], "hands": [], "market": []}, {"farmer": ["WEST"], "hands": [], "market": []}, {"farmer": ["PICKUP", "WHEAT", 4], "hands": [], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["WEST"], ["NORTH"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["WEST"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["NORTH"], "hands": [["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["SOUTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["WEST"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["WATER"], ["WATER"], ["WATER"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["NORTH"], ["NORTH"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["WATER"], ["WATER"], ["WATER"], ["WATER"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["NORTH"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["WATER"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["WEST"], ["WEST"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["WEST"], ["WATER"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["WEST"], "hands": [["WATER"], ["WEST"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["SOUTH"], ["WATER"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["PASS"], ["PASS"], ["SOUTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["PASS"], ["PASS"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["BUILD_PASTURE"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 4], "hands": [], "market": [["SELL", "FERTILIZER", 4], ["BUY_ANIMAL", "COW", 1], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["WEST"], ["WEST"]], "market": [["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["NORTH"], ["NORTH"], ["WEST"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["NORTH"], "hands": [["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["COLLECT_FERTILIZER"], ["NORTH"], ["PICKUP", "COW", 1], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["WEST"], ["NORTH"], ["WEST"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["NORTH"], ["WEST"], ["WATER"], ["EAST"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["NORTH"], ["PLACE", "COW", 1], ["WEST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["WATER"], ["NORTH"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["WEST"], ["WATER"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["WEST"], ["NORTH"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["WEST"], ["WATER"], ["NORTH"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["WEST"], ["SOUTH"], ["WATER"], ["WATER"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["WATER"], ["PASS"], ["PASS"], ["SOUTH"], ["WATER"]], "market": []}, {"farmer": ["WATER"], "hands": [["PASS"], ["PASS"], ["PASS"], ["SOUTH"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["WATER"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [], "market": [["SELL", "FERTILIZER", 4], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_PRODUCT", "WHEAT", 6], ["BUY_SEED", "WHEAT", 7]]}, {"farmer": ["PICKUP", "WHEAT", 5], "hands": [["WEST"], ["NORTH"], ["NORTH"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["WEST"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["WEST"], ["WEST"], ["NORTH"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["NORTH"], ["SOUTH"], ["WATER"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["WEST"], ["WEST"], ["SOUTH"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["WEST"], ["SOUTH"], ["HARVEST"], ["WATER"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["WATER"], ["FEED"], ["SOUTH"], ["HARVEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["NORTH"], ["CARE"], ["SOUTH"], ["WEST"]], "market": []}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["NORTH"], ["SOUTH"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["WATER"], ["EAST"], ["FEED"], ["WATER"], ["HARVEST"]], "market": []}, {"farmer": ["NORTH"], "hands": [["HARVEST"], ["NORTH"], ["CARE"], ["HARVEST"], ["EAST"]], "market": []}, {"farmer": ["PLANT", "WHEAT"], "hands": [["PLANT", "WHEAT"], ["WATER"], ["NORTH"], ["PLANT", "WHEAT"], ["PASS"]], "market": []}, {"farmer": ["WATER"], "hands": [["WATER"], ["HARVEST"], ["NORTH"], ["WATER"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["BUILD_PASTURE"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 5], "hands": [], "market": [["SELL", "FERTILIZER", 5], ["SELL", "WHEAT", 8], ["BUY_ANIMAL", "COW", 1], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_SEED", "STRAWBERRY", 3]]}, {"farmer": ["FEED"], "hands": [["WEST"], ["NORTH"], ["WEST"], ["NORTH"]], "market": [["SELL", "WHEAT", 8], ["BUY_SEED", "STRAWBERRY", 1]]}, {"farmer": ["CARE"], "hands": [["WEST"], ["WEST"], ["WEST"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "WHEAT", 2]]}, {"farmer": ["NORTH"], "hands": [["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["SOUTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["CARE"], "hands": [["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["PICKUP", "COW", 1]], "market": []}, {"farmer": ["WEST"], "hands": [["WEST"], ["WATER"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["WEST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["WEST"], ["NORTH"], ["NORTH"], ["PLACE", "COW", 1]], "market": []}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["WATER"], ["WATER"], ["SOUTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["WEST"], ["NORTH"], ["SOUTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["WEST"], ["PLANT", "STRAWBERRY"], ["PICKUP", "WHEAT", 1]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WATER"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["EAST"], ["EAST"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["EAST"], ["PLANT", "STRAWBERRY"], ["FEED"]], "market": []}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["EAST"], ["WATER"], ["CARE"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["PASS"], "hands": [["PLANT", "STRAWBERRY"], ["NORTH"], ["PASS"], ["NORTH"]], "market": []}, {"farmer": ["PASS"], "hands": [["WATER"], ["PLANT", "STRAWBERRY"], ["PASS"], ["WATER"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["WATER"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "FERTILIZER", 5], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_SEED", "STRAWBERRY", 3]]}, {"farmer": ["FEED"], "hands": [["WEST"], ["WEST"], ["NORTH"], ["NORTH"]], "market": [["BUY_SEED", "CARROT", 3]]}, {"farmer": ["CARE"], "hands": [["WEST"], ["NORTH"], ["NORTH"], ["HARVEST"]], "market": []}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["SOUTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["HARVEST"], ["WEST"], ["NORTH"], ["PLACE", "WOOL", 6]], "market": [["SELL", "WOOL", 6], ["BUY_LAND"]]}, {"farmer": ["CARE"], "hands": [["EAST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": [["BUY_PRODUCT", "WHEAT", 2], ["BUY_SEED", "CARROT", 5]]}, {"farmer": ["WEST"], "hands": [["SOUTH"], ["NORTH"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["PLACE", "WOOL", 6], ["WATER"], ["WATER"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "WOOL", 6]]}, {"farmer": ["CARE"], "hands": [["WEST"], ["NORTH"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["WATER"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["COLLECT_FERTILIZER"], ["NORTH"], ["EAST"], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["WEST"], ["WATER"], ["WATER"], ["WATER"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["WEST"], ["EAST"], ["EAST"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["WEST"], ["PLANT", "STRAWBERRY"], ["PLANT", "STRAWBERRY"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["WATER"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["WEST"], "hands": [["WATER"], ["NORTH"], ["EAST"], ["EAST"]], "market": []}, {"farmer": ["WATER"], "hands": [["WEST"], ["WATER"], ["SOUTH"], ["PLANT", "STRAWBERRY"]], "market": []}, {"farmer": ["WEST"], "hands": [["WATER"], ["SOUTH"], ["SOUTH"], ["WATER"]], "market": []}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["EAST"], ["BUILD_PASTURE"], ["SOUTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["WATER"], ["WATER"], ["SOUTH"], ["SOUTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["EAST"], ["EAST"], ["BUILD_PASTURE"], ["WEST"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["NORTH"], ["WEST"], ["SOUTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["PASS"], ["WATER"], ["BUILD_PASTURE"], ["BUILD_PASTURE"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "FERTILIZER", 6], ["BUY_ANIMAL", "COW", 2], ["BUY_ANIMAL", "SHEEP", 2], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_SEED", "STRAWBERRY", 1], ["BUY_SEED", "WHEAT", 4]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "SHEEP", 1], ["NORTH"], ["WEST"], ["COLLECT_FERTILIZER"], ["WEST"]], "market": [["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["PICKUP", "SHEEP", 1], ["NORTH"], ["NORTH"], ["WEST"], ["NORTH"], ["PICKUP", "SHEEP", 1], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["PLACE", "SHEEP", 1], ["WEST"], ["PICKUP", "COW", 1], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["PICKUP", "COW", 1], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["NORTH"], ["EAST"], ["WEST"], ["WEST"], ["PLACE", "COW", 1], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 3]]}, {"farmer": ["SOUTH"], "hands": [["WEST"], ["COLLECT_FERTILIZER"], ["PICKUP", "WHEAT", 2], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["COLLECT_FERTILIZER"], ["NORTH"], ["FEED"], ["WATER"], ["WEST"], ["NORTH"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["NORTH"], ["CARE"], ["NORTH"], ["WATER"], ["NORTH"], ["NORTH"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WATER"], ["NORTH"], ["NORTH"], ["WEST"], ["NORTH"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["WEST"], ["FEED"], ["WATER"], ["WATER"], ["WATER"], ["NORTH"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["WEST"], ["CARE"], ["WEST"], ["NORTH"], ["WEST"], ["WATER"], ["WEST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["WATER"], ["NORTH"], ["EAST"], ["WEST"], ["WATER"], ["WEST"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["EAST"], ["WATER"], ["SOUTH"], ["WEST"], ["EAST"], ["SOUTH"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["EAST"], ["PLACE", "COW", 1], ["WATER"], ["EAST"], ["WATER"], ["EAST"], ["EAST"]], "market": []}, {"farmer": ["WEST"], "hands": [["PLANT", "STRAWBERRY"], ["EAST"], ["WEST"], ["PASS"], ["EAST"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["EAST"], ["PICKUP", "WHEAT", 1], ["PASS"], ["EAST"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["CARE"], "hands": [["PASS"], ["SOUTH"], ["WEST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["EAST"], ["FEED"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["SOUTH"], ["CARE"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["EAST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["SOUTH"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["FEED"], "hands": [["PASS"], ["PLACE", "SHEEP", 1], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["WEST"], "hands": [["PASS"], ["SOUTH"], ["PICKUP", "WHEAT", 1], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["CARE"], ["EAST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 1], "hands": [], "market": [["SELL", "FERTILIZER", 6], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_PRODUCT", "WHEAT", 10], ["BUY_SEED", "WHEAT", 3]]}, {"farmer": ["EAST"], "hands": [["PICKUP", "WHEAT", 6], ["WEST"], ["EAST"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["NORTH"], ["NORTH"], ["FEED"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["NORTH"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["NORTH"], "hands": [["CARE"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["CARE"], ["NORTH"], ["NORTH"], ["WEST"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["NORTH"], ["EAST"], ["WEST"], ["NORTH"], ["NORTH"], ["NORTH"], ["HARVEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["FEED"], ["PLACE", "MILK", 6], ["COLLECT_FERTILIZER"], ["FEED"], ["WATER"], ["COLLECT_FERTILIZER"], ["PLACE", "MILK", 6], ["COLLECT_FERTILIZER"], ["WEST"], ["EAST"]], "market": [["SELL", "MILK", 12], ["HIRE"], ["BUY_PRODUCT", "WHEAT", 3], ["BUY_SEED", "STRAWBERRY", 11]]}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [["CARE"], ["COLLECT_FERTILIZER"], ["EAST"], ["CARE"], ["EAST"], ["WEST"], ["WEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["NORTH"], "hands": [["WEST"], ["NORTH"], ["EAST"], ["WEST"], ["NORTH"], ["WATER"], ["NORTH"], ["WATER"], ["WEST"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["PLANT", "STRAWBERRY"], "hands": [["NORTH"], ["NORTH"], ["BUILD_PASTURE"], ["FEED"], ["WATER"], ["NORTH"], ["NORTH"], ["WEST"], ["WATER"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["WATER"], "hands": [["FEED"], ["NORTH"], ["NORTH"], ["CARE"], ["SOUTH"], ["WATER"], ["WEST"], ["WATER"], ["WEST"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["CARE"], ["WATER"], ["PLANT", "STRAWBERRY"], ["SOUTH"], ["PLANT", "STRAWBERRY"], ["WEST"], ["WEST"], ["WEST"], ["WATER"], ["WATER"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["BUILD_PASTURE"], "hands": [["WEST"], ["HARVEST"], ["WATER"], ["FEED"], ["WATER"], ["WATER"], ["WATER"], ["WATER"], ["NORTH"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["PLANT", "WHEAT"], ["NORTH"], ["CARE"], ["EAST"], ["NORTH"], ["NORTH"], ["NORTH"], ["NORTH"], ["WEST"], ["HARVEST"]], "market": []}, {"farmer": ["EAST"], "hands": [["WEST"], ["WATER"], ["PLANT", "STRAWBERRY"], ["EAST"], ["PLANT", "STRAWBERRY"], ["WATER"], ["WATER"], ["WATER"], ["NORTH"], ["WEST"], ["PLANT", "WHEAT"]], "market": []}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["SOUTH"], ["EAST"], ["EAST"], ["WATER"], ["EAST"], ["EAST"], ["EAST"], ["WATER"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["FEED"], ["EAST"], ["PLANT", "STRAWBERRY"], ["EAST"], ["EAST"], ["EAST"], ["EAST"], ["EAST"], ["EAST"], ["WATER"], ["EAST"]], "market": []}, {"farmer": ["WATER"], "hands": [["CARE"], ["SOUTH"], ["EAST"], ["EAST"], ["PLANT", "STRAWBERRY"], ["EAST"], ["EAST"], ["EAST"], ["EAST"], ["HARVEST"], ["EAST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["EAST"], ["EAST"], ["PLANT", "STRAWBERRY"], ["EAST"], ["WATER"], ["EAST"], ["EAST"], ["EAST"], ["PASS"], ["PLANT", "WHEAT"], ["EAST"]], "market": []}, {"farmer": ["PLANT", "STRAWBERRY"], "hands": [["EAST"], ["SOUTH"], ["WATER"], ["PLANT", "STRAWBERRY"], ["NORTH"], ["EAST"], ["EAST"], ["PASS"], ["PASS"], ["WATER"], ["EAST"]], "market": []}, {"farmer": ["WATER"], "hands": [["PASS"], ["FEED"], ["PASS"], ["WATER"], ["PLANT", "STRAWBERRY"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["CARE"], ["NORTH"], ["EAST"], ["WATER"], ["EAST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PLANT", "WHEAT"], "hands": [["PASS"], ["PASS"], ["PLANT", "WHEAT"], ["PLANT", "WHEAT"], ["EAST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["WATER"], "hands": [["PASS"], ["PASS"], ["WATER"], ["WATER"], ["PLANT", "WHEAT"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": [["BUY_SEED", "WHEAT", 3]]}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "FERTILIZER", 6], ["SELL", "WHEAT", 8], ["BUY_ANIMAL", "SHEEP", 2], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 4], ["NORTH"], ["EAST"], ["PICKUP", "WHEAT", 4], ["NORTH"]], "market": [["SELL", "FERTILIZER", 4], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["WEST"], ["NORTH"], ["FEED"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["EAST"], ["NORTH"], ["NORTH"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["NORTH"], ["COLLECT_FERTILIZER"], ["CARE"], ["EAST"], ["NORTH"], ["WEST"], ["NORTH"], ["NORTH"], ["NORTH"], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["HARVEST"], ["WEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"], ["NORTH"], ["NORTH"], ["NORTH"], ["WEST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["FEED"], ["EAST"], ["COLLECT_FERTILIZER"], ["FEED"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["PICKUP", "SHEEP", 1]], "market": []}, {"farmer": ["PLACE", "WOOL", 4], "hands": [["CARE"], ["SOUTH"], ["PICKUP", "SHEEP", 1], ["CARE"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["EAST"], ["WEST"], ["NORTH"], ["EAST"], ["WEST"]], "market": [["SELL", "WOOL", 4], ["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["WEST"], "hands": [["EAST"], ["PLACE", "WOOL", 4], ["EAST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WATER"], ["NORTH"], ["NORTH"], ["WATER"], ["WATER"], ["NORTH"], ["WEST"]], "market": [["SELL", "WOOL", 4]]}, {"farmer": ["NORTH"], "hands": [["FEED"], ["WEST"], ["EAST"], ["WEST"], ["WEST"], ["WEST"], ["NORTH"], ["WATER"], ["NORTH"], ["WEST"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["WEST"], ["PLACE", "SHEEP", 1], ["WEST"], ["NORTH"], ["WATER"], ["WATER"], ["EAST"], ["NORTH"], ["WATER"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["SOUTH"], ["NORTH"], ["NORTH"], ["WEST"], ["WEST"], ["NORTH"], ["WEST"], ["EAST"], ["WATER"], ["WEST"], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 3]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["EAST"], ["NORTH"], ["WATER"], ["WEST"], ["WATER"], ["WATER"], ["WATER"], ["WEST"], ["EAST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["CARE"], ["EAST"], ["WATER"], ["EAST"], ["WEST"], ["WEST"], ["EAST"], ["WEST"], ["WEST"], ["SOUTH"], ["WATER"], ["EAST"]], "market": []}, {"farmer": ["FEED"], "hands": [["EAST"], ["EAST"], ["WEST"], ["EAST"], ["WATER"], ["NORTH"], ["PASS"], ["SOUTH"], ["WATER"], ["WATER"], ["PASS"], ["EAST"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["EAST"], ["NORTH"], ["EAST"], ["PASS"], ["WATER"], ["PASS"], ["WATER"], ["PASS"], ["PASS"], ["PASS"], ["EAST"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["WEST"], "hands": [["NORTH"], ["EAST"], ["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["EAST"], ["PASS"], ["PASS"], ["PASS"], ["EAST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["WATER"], ["EAST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["SOUTH"], ["PASS"], ["PASS"], ["PASS"], ["PLACE", "SHEEP", 1]], "market": []}, {"farmer": ["WEST"], "hands": [["EAST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["SOUTH"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["FEED"], "hands": [["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["CARE"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["EAST"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["EAST"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["NORTH"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["WEST"], ["EAST"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["EAST"], "hands": [["EAST"], ["NORTH"], ["NORTH"], ["FEED"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"]], "market": [["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["EAST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["CARE"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["EAST"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["WEST"], ["NORTH"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["NORTH"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["NORTH"], ["WATER"], ["NORTH"], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["SOUTH"], "hands": [["WEST"], ["WATER"], ["EAST"], ["WEST"], ["NORTH"], ["WATER"], ["WEST"], ["HARVEST"], ["WATER"], ["WEST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["HARVEST"], ["WATER"], ["WEST"], ["NORTH"], ["HARVEST"], ["NORTH"], ["WEST"], ["WEST"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["WEST"], ["SOUTH"], ["COLLECT_FERTILIZER"], ["WATER"], ["WEST"], ["WATER"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WATER"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["WEST"], ["HARVEST"], ["WATER"], ["HARVEST"], ["WATER"], ["NORTH"], ["NORTH"], ["WATER"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["EAST"], ["EAST"], ["WEST"], ["WEST"], ["HARVEST"], ["WEST"], ["HARVEST"], ["WATER"], ["WATER"], ["WEST"]], "market": [["SELL", "FERTILIZER", 18], ["SELL", "WHEAT", 1]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["EAST"], ["WATER"], ["NORTH"], ["WEST"], ["EAST"], ["WEST"], ["SOUTH"], ["EAST"], ["HARVEST"], ["WEST"]], "market": [["SELL", "FERTILIZER", 18]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["EAST"], ["NORTH"], ["WATER"], ["WATER"], ["EAST"], ["WEST"], ["EAST"], ["NORTH"], ["NORTH"], ["WATER"]], "market": [["SELL", "FERTILIZER", 18], ["SELL", "WHEAT", 6]]}, {"farmer": ["FEED"], "hands": [["SOUTH"], ["SOUTH"], ["NORTH"], ["HARVEST"], ["WEST"], ["EAST"], ["WATER"], ["SOUTH"], ["WATER"], ["WATER"], ["HARVEST"]], "market": [["SELL", "FERTILIZER", 18], ["BUY_PRODUCT", "WHEAT", 11]]}, {"farmer": ["CARE"], "hands": [["FEED"], ["PLACE", "MELON", 12], ["WATER"], ["EAST"], ["WEST"], ["EAST"], ["HARVEST"], ["EAST"], ["EAST"], ["EAST"], ["PLANT", "WHEAT"]], "market": [["SELL", "MELON", 12], ["SELL", "FERTILIZER", 18], ["SELL", "WHEAT", 6]]}, {"farmer": ["SOUTH"], "hands": [["CARE"], ["WEST"], ["WEST"], ["EAST"], ["WATER"], ["PLACE", "MELON", 12], ["EAST"], ["SOUTH"], ["EAST"], ["PLANT", "WHEAT"], ["WATER"]], "market": [["SELL", "FERTILIZER", 18], ["SELL", "MELON", 12], ["SELL", "WHEAT", 6], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["FEED"], "hands": [["NORTH"], ["NORTH"], ["NORTH"], ["EAST"], ["SOUTH"], ["NORTH"], ["EAST"], ["PLACE", "MELON", 12], ["WATER"], ["WATER"], ["EAST"]], "market": [["SELL", "MELON", 12], ["SELL", "FERTILIZER", 9], ["BUY_PRODUCT", "WHEAT", 14], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["CARE"], "hands": [["WEST"], ["COLLECT_FERTILIZER"], ["WATER"], ["EAST"], ["PLANT", "WHEAT"], ["NORTH"], ["SOUTH"], ["NORTH"], ["EAST"], ["EAST"], ["PLANT", "WHEAT"]], "market": [["SELL", "FERTILIZER", 10]]}, {"farmer": ["WEST"], "hands": [["NORTH"], ["NORTH"], ["EAST"], ["SOUTH"], ["WATER"], ["NORTH"], ["EAST"], ["WEST"], ["SOUTH"], ["PLANT", "WHEAT"], ["WATER"]], "market": [["SELL", "FERTILIZER", 11], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["PLANT", "WHEAT"], ["SOUTH"], ["PLACE", "MELON", 6], ["SOUTH"], ["WATER"], ["SOUTH"], ["WEST"], ["WATER"], ["WATER"], ["SOUTH"]], "market": [["SELL", "MELON", 6], ["SELL", "FERTILIZER", 11], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["WATER"], ["EAST"], ["WEST"], ["SOUTH"], ["NORTH"], ["EAST"], ["PLANT", "WHEAT"], ["NORTH"], ["WEST"], ["PLANT", "WHEAT"]], "market": [["SELL", "FERTILIZER", 3], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["EAST"], ["PASS"], ["SOUTH"], ["WEST"], ["PLANT", "WHEAT"], ["PLANT", "WHEAT"], ["SOUTH"], ["WATER"], ["WATER"], ["PASS"], ["WATER"]], "market": [["SELL", "FERTILIZER", 3], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["PASS"], ["PASS"], ["WATER"], ["WEST"], ["WATER"], ["WATER"], ["PLACE", "MELON", 12], ["PASS"], ["SOUTH"], ["PASS"], ["PASS"]], "market": [["SELL", "MELON", 12], ["SELL", "FERTILIZER", 3], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["WATER"], "hands": [["PASS"], ["PASS"], ["SOUTH"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "MILK", 6], ["BUY_ANIMAL", "SHEEP", 2], ["BUY_LAND"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_SEED", "STRAWBERRY", 23]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["WEST"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["SELL", "MELON", 17], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["NORTH"], ["BUILD_PASTURE"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["EAST"], ["NORTH"], ["NORTH"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["FEED"], ["PICKUP", "SHEEP", 1], ["WEST"], ["NORTH"], ["EAST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["EAST"], ["NORTH"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["CARE"], ["NORTH"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["SOUTH"], ["WEST"], ["EAST"], ["COLLECT_FERTILIZER"], ["PICKUP", "SHEEP", 1], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["COLLECT_FERTILIZER"], ["BUILD_PASTURE"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["PLACE", "SHEEP", 1], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["FEED"], ["WEST"], ["NORTH"], ["NORTH"], ["NORTH"], ["WEST"], ["EAST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 10]]}, {"farmer": ["EAST"], "hands": [["NORTH"], ["CARE"], ["NORTH"], ["NORTH"], ["WATER"], ["NORTH"], ["PLANT", "STRAWBERRY"], ["EAST"], ["NORTH"], ["NORTH"], ["PLANT", "STRAWBERRY"], ["NORTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["FEED"], ["WEST"], ["COLLECT_FERTILIZER"], ["WATER"], ["EAST"], ["WATER"], ["WATER"], ["EAST"], ["WATER"], ["NORTH"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["FEED"], ["SOUTH"], ["NORTH"], ["EAST"], ["EAST"], ["WEST"], ["NORTH"], ["EAST"], ["WATER"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["CARE"], ["SOUTH"], ["WATER"], ["WATER"], ["EAST"], ["PLANT", "STRAWBERRY"], ["WATER"], ["EAST"], ["WEST"], ["PLANT", "STRAWBERRY"], ["WEST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["SOUTH"], ["NORTH"], ["PLACE", "SHEEP", 1], ["WEST"], ["EAST"], ["WATER"], ["WATER"], ["EAST"], ["WATER"], ["SOUTH"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["FEED"], ["WATER"], ["SOUTH"], ["WEST"], ["EAST"], ["EAST"], ["WEST"], ["SOUTH"], ["SOUTH"], ["WATER"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["CARE"], ["WEST"], ["SOUTH"], ["WATER"], ["WATER"], ["WATER"], ["PLANT", "STRAWBERRY"], ["WATER"], ["WATER"], ["WEST"], ["PLANT", "STRAWBERRY"], ["WATER"]], "market": []}, {"farmer": ["FEED"], "hands": [["SOUTH"], ["NORTH"], ["PLANT", "STRAWBERRY"], ["SOUTH"], ["WEST"], ["WEST"], ["WATER"], ["WEST"], ["WEST"], ["SOUTH"], ["WATER"], ["SOUTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["FEED"], ["WATER"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WEST"], ["NORTH"], ["WEST"], ["SOUTH"], ["WEST"], ["WEST"], ["SOUTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["CARE"], ["SOUTH"], ["WEST"], ["WATER"], ["SOUTH"], ["SOUTH"], ["PLANT", "WHEAT"], ["WEST"], ["WEST"], ["SOUTH"], ["PLANT", "STRAWBERRY"], ["SOUTH"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["FEED"], "hands": [["EAST"], ["SOUTH"], ["PLANT", "STRAWBERRY"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WATER"], ["WATER"], ["SOUTH"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["CARE"], "hands": [["FEED"], ["SOUTH"], ["WATER"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WEST"], ["WEST"], ["SOUTH"], ["WEST"], ["SOUTH"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["CARE"], ["SOUTH"], ["WEST"], ["SOUTH"], ["WEST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WEST"], ["SOUTH"], ["PLANT", "STRAWBERRY"], ["SOUTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["SOUTH"], ["PLANT", "STRAWBERRY"], ["WATER"], ["WEST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["WEST"], ["WATER"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WEST"], ["PLANT", "STRAWBERRY"], ["WEST"], ["WEST"], ["EAST"], ["SOUTH"], ["SOUTH"]], "market": []}, {"farmer": ["PLANT", "STRAWBERRY"], "hands": [["SOUTH"], ["SOUTH"], ["PLANT", "STRAWBERRY"], ["WATER"], ["PASS"], ["SOUTH"], ["EAST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["PLANT", "STRAWBERRY"], ["SOUTH"]], "market": []}, {"farmer": ["WATER"], "hands": [["PASS"], ["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["WATER"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "MILK", 6], ["SELL", "FERTILIZER", 6], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["PICKUP", "FERTILIZER", 8], ["PICKUP", "WHEAT", 6], ["WEST"]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["NORTH"], ["FEED"], ["WEST"], ["NORTH"], ["WEST"], ["NORTH"], ["WEST"], ["EAST"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["EAST"], ["NORTH"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["WEST"], ["NORTH"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["EAST"], ["EAST"], ["WEST"], ["HARVEST"], ["EAST"]], "market": []}, {"farmer": ["WEST"], "hands": [["FEED"], ["FEED"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["EAST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"], ["SOUTH"], ["EAST"], ["COLLECT_FERTILIZER"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["CARE"], "hands": [["NORTH"], ["NORTH"], ["WATER"], ["NORTH"], ["WEST"], ["WATER"], ["WATER"], ["EAST"], ["NORTH"], ["WATER"]], "market": [["SELL", "MELON", 1], ["SELL", "FERTILIZER", 4]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["FEED"], ["WEST"], ["WEST"], ["NORTH"], ["NORTH"], ["NORTH"], ["EAST"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["NORTH"], ["WATER"], ["NORTH"], ["NORTH"], ["WATER"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["EAST"], ["WEST"], ["WATER"], ["WATER"], ["NORTH"], ["WATER"], ["WEST"], ["NORTH"], ["HARVEST"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["SOUTH"], ["FEED"], ["WEST"], ["WEST"], ["NORTH"], ["EAST"], ["NORTH"], ["NORTH"], ["PLANT", "WHEAT"], ["EAST"]], "market": [["SELL", "FERTILIZER", 1]]}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [["FEED"], ["CARE"], ["WEST"], ["WATER"], ["WATER"], ["EAST"], ["COLLECT_FERTILIZER"], ["WATER"], ["WATER"], ["EAST"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["CARE"], ["NORTH"], ["WATER"], ["SOUTH"], ["WEST"], ["WATER"], ["NORTH"], ["EAST"], ["EAST"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["WATER"], ["WEST"], ["WATER"], ["SOUTH"], ["EAST"], ["WATER"], ["SOUTH"], ["WEST"], ["HARVEST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["FEED"], ["WEST"], ["WEST"], ["HARVEST"], ["WATER"], ["WATER"], ["WEST"], ["WATER"], ["WEST"], ["PLANT", "STRAWBERRY"]], "market": [["SELL", "FERTILIZER", 4]]}, {"farmer": ["EAST"], "hands": [["CARE"], ["NORTH"], ["HARVEST"], ["PLANT", "WHEAT"], ["NORTH"], ["HARVEST"], ["WEST"], ["HARVEST"], ["SOUTH"], ["WATER"]], "market": [["SELL", "FERTILIZER", 3]]}, {"farmer": ["SOUTH"], "hands": [["SOUTH"], ["WATER"], ["PLANT", "WHEAT"], ["WATER"], ["WATER"], ["PLANT", "STRAWBERRY"], ["WEST"], ["SOUTH"], ["WEST"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 13], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["FEED"], "hands": [["SOUTH"], ["SOUTH"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WATER"], ["SOUTH"], ["HARVEST"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 13], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["CARE"], "hands": [["WEST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WATER"], ["PLANT", "STRAWBERRY"], ["SOUTH"], ["PLANT", "STRAWBERRY"]], "market": [["SELL", "FERTILIZER", 14]]}, {"farmer": ["WEST"], "hands": [["SOUTH"], ["WATER"], ["SOUTH"], ["WEST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WATER"], ["SOUTH"], ["WATER"]], "market": [["SELL", "FERTILIZER", 14]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WATER"], ["WEST"], ["SOUTH"], ["WEST"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 14]]}, {"farmer": ["SOUTH"], "hands": [["SOUTH"], ["WATER"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WEST"], ["SOUTH"], ["WEST"], ["WATER"], ["WEST"]], "market": [["SELL", "FERTILIZER", 14]]}, {"farmer": ["PASS"], "hands": [["WEST"], ["PASS"], ["PASS"], ["SOUTH"], ["SOUTH"], ["PASS"], ["WATER"], ["PASS"], ["PASS"], ["PASS"]], "market": [["SELL", "FERTILIZER", 14]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "MILK", 6], ["SELL", "FERTILIZER", 18], ["SELL", "WOOL", 8], ["SELL", "WHEAT", 8], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["NORTH"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["SELL", "WHEAT", 3], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["EAST"], ["FEED"], ["HARVEST"], ["PICKUP", "FERTILIZER", 4], ["NORTH"], ["WEST"], ["EAST"], ["WEST"]], "market": [["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["EAST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["COLLECT_FERTILIZER"], ["FEED"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["WATER"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["SOUTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["NORTH"], ["NORTH"], ["NORTH"], ["WEST"], ["NORTH"], ["WATER"], ["COLLECT_FERTILIZER"], ["WEST"], ["EAST"], ["WATER"], ["SOUTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["FEED"], ["COLLECT_FERTILIZER"], ["WATER"], ["FEED"], ["WATER"], ["SOUTH"], ["WEST"], ["WATER"], ["EAST"], ["WEST"], ["SOUTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["EAST"], ["EAST"], ["CARE"], ["WEST"], ["WATER"], ["COLLECT_FERTILIZER"], ["EAST"], ["COLLECT_FERTILIZER"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["EAST"], ["NORTH"], ["WEST"], ["WEST"], ["WEST"], ["NORTH"], ["SOUTH"], ["NORTH"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["EAST"], ["WATER"], ["WATER"], ["WATER"], ["WATER"], ["WATER"], ["WATER"], ["NORTH"], ["WATER"], ["WEST"]], "market": []}, {"farmer": ["EAST"], "hands": [["FEED"], ["FEED"], ["EAST"], ["WEST"], ["WEST"], ["WEST"], ["NORTH"], ["WEST"], ["WATER"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["CARE"], ["CARE"], ["SOUTH"], ["WATER"], ["WEST"], ["WATER"], ["WATER"], ["SOUTH"], ["EAST"], ["WATER"], ["SOUTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["NORTH"], ["EAST"], ["WATER"], ["NORTH"], ["WATER"], ["WEST"], ["WEST"], ["WATER"], ["EAST"], ["NORTH"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["WEST"], ["FEED"], ["EAST"], ["WATER"], ["EAST"], ["SOUTH"], ["WATER"], ["SOUTH"], ["WATER"], ["WATER"], ["EAST"]], "market": []}, {"farmer": ["WATER"], "hands": [["WEST"], ["CARE"], ["NORTH"], ["SOUTH"], ["EAST"], ["WATER"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["PLANT", "STRAWBERRY"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["SOUTH"], ["WATER"], ["SOUTH"], ["EAST"], ["EAST"], ["SOUTH"], ["PLANT", "STRAWBERRY"], ["SOUTH"], ["SOUTH"], ["WATER"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["WATER"], ["WEST"], ["PASS"], ["SOUTH"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WATER"], ["WATER"], ["PASS"], ["EAST"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PLANT", "STRAWBERRY"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PLANT", "STRAWBERRY"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["SOUTH"], ["PASS"], ["EAST"], ["PASS"], ["WATER"], ["SOUTH"], ["EAST"], ["PASS"], ["PASS"], ["WATER"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["SOUTH"], ["PASS"], ["PASS"], ["PASS"], ["EAST"], ["PASS"], ["EAST"], ["PASS"], ["PASS"], ["EAST"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["WEST"], ["PASS"], ["PASS"], ["PASS"], ["PLANT", "WHEAT"], ["PASS"], ["EAST"], ["PASS"], ["PASS"], ["PLANT", "WHEAT"]], "market": []}, {"farmer": ["PASS"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["WATER"]], "market": [["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "MILK", 9], ["SELL", "WOOL", 11], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["PICKUP", "FERTILIZER", 8], ["PICKUP", "WHEAT", 6], ["WEST"]], "market": [["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["EAST"], ["FEED"], ["WEST"], ["NORTH"], ["SOUTH"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["WATER"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["NORTH"], ["WEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["COLLECT_FERTILIZER"], ["FEED"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["CARE"], ["NORTH"], ["WATER"], ["COLLECT_FERTILIZER"], ["WEST"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["NORTH"], "hands": [["FEED"], ["NORTH"], ["SOUTH"], ["EAST"], ["NORTH"], ["EAST"], ["NORTH"], ["SOUTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["FEED"], ["PLACE", "FERTILIZER", 10], ["EAST"], ["WATER"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WATER"]], "market": [["SELL", "FERTILIZER", 2]]}, {"farmer": ["CARE"], "hands": [["EAST"], ["CARE"], ["COLLECT_FERTILIZER"], ["EAST"], ["NORTH"], ["WATER"], ["WEST"], ["EAST"]], "market": []}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [["SOUTH"], ["NORTH"], ["EAST"], ["FEED"], ["NORTH"], ["EAST"], ["COLLECT_FERTILIZER"], ["EAST"]], "market": []}, {"farmer": ["EAST"], "hands": [["FEED"], ["WATER"], ["CARE"], ["EAST"], ["FERTILIZE"], ["EAST"], ["NORTH"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["CARE"], ["HARVEST"], ["EAST"], ["COLLECT_FERTILIZER"], ["WATER"], ["WATER"], ["WATER"], ["EAST"]], "market": []}, {"farmer": ["WATER"], "hands": [["EAST"], ["WEST"], ["NORTH"], ["EAST"], ["WEST"], ["WEST"], ["HARVEST"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["WATER"], ["WATER"], ["WATER"], ["FERTILIZE"], ["SOUTH"], ["NORTH"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["EAST"], "hands": [["FEED"], ["HARVEST"], ["EAST"], ["NORTH"], ["WATER"], ["WATER"], ["HARVEST"], ["WEST"]], "market": []}, {"farmer": ["WATER"], "hands": [["CARE"], ["NORTH"], ["EAST"], ["WEST"], ["WEST"], ["EAST"], ["NORTH"], ["WEST"]], "market": [["SELL", "FERTILIZER", 4]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["HARVEST"], ["WATER"], ["WEST"], ["WATER"], ["EAST"], ["FERTILIZE"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["WEST"], ["NORTH"], ["WEST"], ["WEST"], ["SOUTH"], ["WATER"], ["WATER"], ["HARVEST"]], "market": [["SELL", "FERTILIZER", 2]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["WATER"], ["WEST"], ["WEST"], ["HARVEST"], ["WEST"], ["EAST"], ["WEST"]], "market": [["SELL", "FERTILIZER", 3]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["EAST"], ["WEST"], ["WEST"], ["SOUTH"], ["WEST"], ["HARVEST"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 3]]}, {"farmer": ["NORTH"], "hands": [["WEST"], ["HARVEST"], ["WEST"], ["WEST"], ["HARVEST"], ["WEST"], ["PLANT", "WHEAT"], ["HARVEST"]], "market": [["SELL", "FERTILIZER", 3]]}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["WATER"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 9], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "MILK", 6], ["SELL", "WHEAT", 8], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["NORTH"], ["PICKUP", "WHEAT", 6], ["EAST"]], "market": [["SELL", "WHEAT", 8], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["NORTH"], ["FEED"], ["HARVEST"], ["EAST"], ["NORTH"], ["WEST"], ["PICKUP", "FERTILIZER", 8], ["WEST"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["EAST"], ["NORTH"], ["NORTH"], ["WEST"], ["WEST"], ["NORTH"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["WEST"], ["HARVEST"], ["WEST"], ["HARVEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["EAST"], ["EAST"]], "market": []}, {"farmer": ["WEST"], "hands": [["FEED"], ["FEED"], ["COLLECT_FERTILIZER"], ["FEED"], ["WEST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["WEST"], ["EAST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "FERTILIZER", 8]]}, {"farmer": ["FEED"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 17]]}, {"farmer": ["CARE"], "hands": [["NORTH"], ["COLLECT_FERTILIZER"], ["FERTILIZE"], ["WEST"], ["PLACE", "WOOL", 5], ["NORTH"], ["WATER"], ["EAST"], ["WATER"], ["NORTH"], ["WEST"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "FERTILIZER", 18], ["SELL", "WOOL", 5], ["SELL", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["SOUTH"], ["WATER"], ["FEED"], ["NORTH"], ["COLLECT_FERTILIZER"], ["EAST"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["SOUTH"], ["EAST"]], "market": [["SELL", "FERTILIZER", 14]]}, {"farmer": ["NORTH"], "hands": [["CARE"], ["WATER"], ["EAST"], ["CARE"], ["EAST"], ["EAST"], ["NORTH"], ["NORTH"], ["WEST"], ["NORTH"], ["SOUTH"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "FERTILIZER", 14]]}, {"farmer": ["FEED"], "hands": [["EAST"], ["WEST"], ["WATER"], ["EAST"], ["EAST"], ["EAST"], ["FERTILIZE"], ["COLLECT_FERTILIZER"], ["WATER"], ["NORTH"], ["WATER"], ["EAST"]], "market": [["SELL", "FERTILIZER", 15]]}, {"farmer": ["CARE"], "hands": [["SOUTH"], ["WEST"], ["NORTH"], ["EAST"], ["NORTH"], ["EAST"], ["WATER"], ["WEST"], ["NORTH"], ["HARVEST"], ["WEST"], ["EAST"]], "market": [["SELL", "FERTILIZER", 14]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["WATER"], ["WATER"], ["EAST"], ["WATER"], ["WATER"], ["EAST"], ["NORTH"], ["WATER"], ["WEST"], ["WATER"], ["WATER"]], "market": [["SELL", "FERTILIZER", 16]]}, {"farmer": ["EAST"], "hands": [["CARE"], ["SOUTH"], ["EAST"], ["EAST"], ["EAST"], ["EAST"], ["EAST"], ["WATER"], ["HARVEST"], ["HARVEST"], ["SOUTH"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 15]]}, {"farmer": ["WEST"], "hands": [["EAST"], ["WATER"], ["WATER"], ["FEED"], ["NORTH"], ["NORTH"], ["EAST"], ["WEST"], ["PLANT", "WHEAT"], ["WEST"], ["WATER"], ["WEST"]], "market": [["SELL", "FERTILIZER", 18], ["SELL", "WHEAT", 2]]}, {"farmer": ["WEST"], "hands": [["SOUTH"], ["WEST"], ["WEST"], ["CARE"], ["WATER"], ["WATER"], ["EAST"], ["NORTH"], ["WATER"], ["HARVEST"], ["WEST"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 17], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["FEED"], ["WATER"], ["WEST"], ["SOUTH"], ["WEST"], ["WEST"], ["WATER"], ["HARVEST"], ["NORTH"], ["SOUTH"], ["WATER"], ["WEST"]], "market": [["SELL", "FERTILIZER", 18], ["SELL", "WHEAT", 1]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["CARE"], ["SOUTH"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["PLANT", "WHEAT"], ["EAST"], ["SOUTH"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 18]]}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["WATER"], ["WEST"], ["SOUTH"], ["WEST"], ["WEST"], ["WEST"], ["NORTH"], ["WATER"], ["SOUTH"], ["WATER"], ["WEST"]], "market": [["SELL", "FERTILIZER", 18], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["NORTH"], "hands": [["WEST"], ["SOUTH"], ["WATER"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["WATER"], ["NORTH"], ["EAST"], ["EAST"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 18]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["SOUTH"], ["WATER"], ["WEST"], ["SOUTH"], ["WEST"], ["WEST"], ["WEST"], ["SOUTH"], ["PLANT", "WHEAT"], ["SOUTH"], ["WATER"], ["FERTILIZE"]], "market": [["SELL", "FERTILIZER", 18]]}, {"farmer": ["WATER"], "hands": [["WEST"], ["EAST"], ["SOUTH"], ["WATER"], ["WEST"], ["WEST"], ["WEST"], ["PLANT", "WHEAT"], ["WATER"], ["EAST"], ["EAST"], ["WEST"]], "market": [["SELL", "FERTILIZER", 17], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["WEST"], "hands": [["SOUTH"], ["EAST"], ["PLANT", "WHEAT"], ["SOUTH"], ["SOUTH"], ["WEST"], ["SOUTH"], ["WATER"], ["EAST"], ["SOUTH"], ["NORTH"], ["PASS"]], "market": [["SELL", "FERTILIZER", 17], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WATER"], "hands": [["PASS"], ["PASS"], ["WEST"], ["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PLACE", "WOOL", 4], ["WATER"], ["PASS"]], "market": [["SELL", "FERTILIZER", 17], ["SELL", "WOOL", 4], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "WOOL", 9], ["SELL", "FERTILIZER", 14], ["SELL", "STRAWBERRY", 7], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["NORTH"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["SELL", "MILK", 17], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["EAST"], ["FEED"], ["HARVEST"], ["PICKUP", "FERTILIZER", 5], ["WEST"], ["SOUTH"], ["EAST"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["COLLECT_FERTILIZER"], ["WEST"], ["HARVEST"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["HARVEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["FEED"], ["NORTH"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WATER"], ["COLLECT_FERTILIZER"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["EAST"], "hands": [["NORTH"], ["WEST"], ["WATER"], ["CARE"], ["HARVEST"], ["NORTH"], ["WEST"], ["WEST"], ["EAST"]], "market": []}, {"farmer": ["NORTH"], "hands": [["FEED"], ["NORTH"], ["EAST"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["WEST"], ["EAST"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["FEED"], ["NORTH"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["NORTH"], ["WATER"], ["WATER"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["CARE"], ["WATER"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["NORTH"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [["SOUTH"], ["EAST"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["NORTH"], ["NORTH"], ["WATER"]], "market": []}, {"farmer": ["NORTH"], "hands": [["FEED"], ["EAST"], ["FERTILIZE"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["WATER"], ["NORTH"], ["WATER"], ["EAST"]], "market": []}, {"farmer": ["WATER"], "hands": [["CARE"], ["EAST"], ["WATER"], ["NORTH"], ["SOUTH"], ["WEST"], ["NORTH"], ["EAST"], ["NORTH"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["SOUTH"], ["EAST"], ["EAST"], ["NORTH"], ["PLACE", "WOOL", 4], ["WATER"], ["FERTILIZE"], ["PLANT", "WHEAT"], ["WATER"]], "market": [["SELL", "WOOL", 4]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["FEED"], ["EAST"], ["WATER"], ["WEST"], ["EAST"], ["WEST"], ["WATER"], ["WATER"], ["EAST"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WATER"], "hands": [["CARE"], ["FEED"], ["WEST"], ["NORTH"], ["EAST"], ["WATER"], ["NORTH"], ["NORTH"], ["NORTH"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["EAST"], ["CARE"], ["WEST"], ["HARVEST"], ["EAST"], ["WEST"], ["WATER"], ["PLANT", "WHEAT"], ["WATER"]], "market": []}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["NORTH"], ["HARVEST"], ["PLANT", "WHEAT"], ["WATER"], ["WEST"], ["SOUTH"], ["WATER"], ["SOUTH"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["WEST"], ["WEST"], ["WATER"], ["WATER"], ["WEST"], ["HARVEST"], ["SOUTH"], ["EAST"], ["SOUTH"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["SOUTH"], ["SOUTH"], ["WEST"], ["SOUTH"], ["PLANT", "WHEAT"], ["PLANT", "WHEAT"], ["PLANT", "WHEAT"], ["WATER"]], "market": []}, {"farmer": ["WATER"], "hands": [["WEST"], ["WEST"], ["SOUTH"], ["WATER"], ["SOUTH"], ["WATER"], ["WEST"], ["WATER"], ["WEST"]], "market": [["BUY_SEED", "WHEAT", 3]]}, {"farmer": ["SOUTH"], "hands": [["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WEST"], ["SOUTH"], ["WATER"], ["SOUTH"], ["WEST"]], "market": []}, {"farmer": ["PASS"], "hands": [["WEST"], ["WEST"], ["PASS"], ["SOUTH"], ["WEST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["PASS"]], "market": []}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "WOOL", 4], ["SELL", "STRAWBERRY", 6], ["SELL", "WHEAT", 3], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["WEST"], ["PICKUP", "WHEAT", 6], ["EAST"]], "market": [["SELL", "MILK", 7], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["WEST"], ["FEED"], ["HARVEST"], ["PICKUP", "FERTILIZER", 8], ["NORTH"], ["NORTH"], ["WEST"], ["WEST"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["HARVEST"], ["CARE"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["HARVEST"], ["HARVEST"], ["NORTH"], ["SOUTH"], ["HARVEST"], ["EAST"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["WATER"], ["FEED"], ["HARVEST"], ["PLACE", "WOOL", 6], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WATER"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "WOOL", 6]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["WEST"], ["CARE"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WEST"], ["EAST"], ["SOUTH"], ["NORTH"], ["SOUTH"], ["EAST"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["EAST"], "hands": [["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["WEST"], ["SOUTH"], ["WATER"], ["FERTILIZE"], ["WATER"], ["EAST"], ["SOUTH"], ["EAST"]], "market": [["SELL", "FERTILIZER", 5]]}, {"farmer": ["NORTH"], "hands": [["FEED"], ["NORTH"], ["WATER"], ["FEED"], ["EAST"], ["SOUTH"], ["WEST"], ["WATER"], ["WEST"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["COLLECT_FERTILIZER"], ["NORTH"], ["CARE"], ["EAST"], ["WATER"], ["NORTH"], ["NORTH"], ["WATER"], ["NORTH"], ["SOUTH"], ["EAST"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["EAST"], ["NORTH"], ["SOUTH"], ["EAST"], ["WEST"], ["WATER"], ["FERTILIZE"], ["WEST"], ["NORTH"], ["WATER"], ["FERTILIZE"]], "market": []}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["EAST"], ["WATER"], ["WEST"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["NORTH"], ["WATER"], ["WATER"], ["NORTH"], ["HARVEST"], ["WATER"]], "market": []}, {"farmer": ["NORTH"], "hands": [["FEED"], ["EAST"], ["NORTH"], ["SOUTH"], ["EAST"], ["WATER"], ["HARVEST"], ["NORTH"], ["WEST"], ["HARVEST"], ["WEST"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 2]]}, {"farmer": ["WATER"], "hands": [["CARE"], ["FEED"], ["NORTH"], ["WATER"], ["FERTILIZE"], ["WEST"], ["WEST"], ["WATER"], ["WATER"], ["EAST"], ["WEST"], ["FERTILIZE"]], "market": [["SELL", "FERTILIZER", 3]]}, {"farmer": ["NORTH"], "hands": [["EAST"], ["CARE"], ["WATER"], ["SOUTH"], ["WATER"], ["WATER"], ["HARVEST"], ["EAST"], ["SOUTH"], ["WATER"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["EAST"], ["EAST"], ["SOUTH"], ["NORTH"], ["SOUTH"], ["WATER"], ["HARVEST"], ["WATER"], ["WEST"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["FEED"], ["EAST"], ["HARVEST"], ["SOUTH"], ["FERTILIZE"], ["HARVEST"], ["SOUTH"], ["EAST"], ["SOUTH"], ["SOUTH"], ["EAST"], ["WATER"]], "market": [["SELL", "FERTILIZER", 2]]}, {"farmer": ["EAST"], "hands": [["CARE"], ["EAST"], ["WEST"], ["WATER"], ["WATER"], ["PLANT", "WHEAT"], ["SOUTH"], ["WATER"], ["WATER"], ["WATER"], ["EAST"], ["EAST"]], "market": [["SELL", "FERTILIZER", 4]]}, {"farmer": ["WATER"], "hands": [["EAST"], ["WATER"], ["SOUTH"], ["EAST"], ["NORTH"], ["WATER"], ["WATER"], ["EAST"], ["NORTH"], ["EAST"], ["EAST"], ["WATER"]], "market": [["SELL", "FERTILIZER", 4], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["NORTH"], ["WATER"], ["EAST"], ["FERTILIZE"], ["EAST"], ["SOUTH"], ["WATER"], ["NORTH"], ["EAST"], ["PLANT", "WHEAT"], ["WEST"]], "market": [["SELL", "FERTILIZER", 4]]}, {"farmer": ["WEST"], "hands": [["PASS"], ["NORTH"], ["SOUTH"], ["PLANT", "WHEAT"], ["WATER"], ["EAST"], ["EAST"], ["PASS"], ["NORTH"], ["EAST"], ["WATER"], ["WEST"]], "market": [["SELL", "FERTILIZER", 3], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["PASS"], ["FERTILIZE"], ["SOUTH"], ["WATER"], ["PASS"], ["PLANT", "WHEAT"], ["WATER"], ["PASS"], ["NORTH"], ["EAST"], ["NORTH"], ["WEST"]], "market": [["SELL", "FERTILIZER", 3], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["PASS"], ["WATER"], ["WATER"], ["PASS"], ["PASS"], ["WATER"], ["WEST"], ["PASS"], ["PASS"], ["FERTILIZE"], ["NORTH"], ["WEST"]], "market": [["SELL", "FERTILIZER", 2], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WATER"], "hands": [["PASS"], ["NORTH"], ["EAST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["EAST"], ["PASS"], ["WATER"]], "market": [["SELL", "FERTILIZER", 1]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "WOOL", 6], ["SELL", "STRAWBERRY", 10], ["SELL", "FERTILIZER", 1], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["WEST"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["SELL", "MILK", 12], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["SOUTH"], ["FEED"], ["NORTH"], ["PICKUP", "FERTILIZER", 8], ["WEST"], ["EAST"], ["NORTH"], ["WEST"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["WATER"], ["CARE"], ["HARVEST"], ["EAST"], ["HARVEST"], ["EAST"], ["NORTH"], ["NORTH"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["WEST"], ["NORTH"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["EAST"], ["HARVEST"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["FEED"], ["FEED"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["EAST"], ["COLLECT_FERTILIZER"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["FEED"], ["HARVEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["NORTH"], ["WEST"], ["COLLECT_FERTILIZER"], ["CARE"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["HARVEST"], ["HARVEST"], ["EAST"], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 9]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["NORTH"], ["WEST"], ["NORTH"], ["HARVEST"], ["PLACE", "FERTILIZER", 10], ["WATER"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WATER"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 12]]}, {"farmer": ["NORTH"], "hands": [["CARE"], ["FEED"], ["SOUTH"], ["COLLECT_FERTILIZER"], ["EAST"], ["PICKUP", "FERTILIZER", 2], ["WEST"], ["HARVEST"], ["HARVEST"], ["EAST"], ["NORTH"], ["WATER"]], "market": [["SELL", "WHEAT", 2]]}, {"farmer": ["FEED"], "hands": [["EAST"], ["CARE"], ["COLLECT_FERTILIZER"], ["NORTH"], ["HARVEST"], ["EAST"], ["WATER"], ["NORTH"], ["EAST"], ["EAST"], ["NORTH"], ["NORTH"]], "market": [["SELL", "WHEAT", 4]]}, {"farmer": ["CARE"], "hands": [["SOUTH"], ["EAST"], ["WEST"], ["WATER"], ["SOUTH"], ["EAST"], ["SOUTH"], ["HARVEST"], ["NORTH"], ["EAST"], ["FERTILIZE"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 2], ["BUY_PRODUCT", "WHEAT", 9]]}, {"farmer": ["NORTH"], "hands": [["FEED"], ["EAST"], ["SOUTH"], ["NORTH"], ["SOUTH"], ["EAST"], ["SOUTH"], ["SOUTH"], ["WATER"], ["HARVEST"], ["WATER"], ["WATER"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 5]]}, {"farmer": ["WATER"], "hands": [["CARE"], ["EAST"], ["WATER"], ["NORTH"], ["SOUTH"], ["HARVEST"], ["WATER"], ["WEST"], ["EAST"], ["EAST"], ["WEST"], ["WEST"]], "market": [["SELL", "WHEAT", 6], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["NORTH"], "hands": [["SOUTH"], ["EAST"], ["NORTH"], ["FERTILIZE"], ["WEST"], ["NORTH"], ["NORTH"], ["SOUTH"], ["HARVEST"], ["WATER"], ["WATER"], ["NORTH"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 4]]}, {"farmer": ["WATER"], "hands": [["FEED"], ["EAST"], ["NORTH"], ["WATER"], ["SOUTH"], ["NORTH"], ["NORTH"], ["WEST"], ["SOUTH"], ["NORTH"], ["WEST"], ["WATER"]], "market": [["SELL", "WHEAT", 4], ["BUY_PRODUCT", "WHEAT", 12]]}, {"farmer": ["HARVEST"], "hands": [["CARE"], ["FEED"], ["NORTH"], ["SOUTH"], ["PLACE", "WOOL", 4], ["HARVEST"], ["NORTH"], ["SOUTH"], ["HARVEST"], ["HARVEST"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WOOL", 4], ["SELL", "FERTILIZER", 7], ["SELL", "WHEAT", 7]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["NORTH"], ["CARE"], ["WATER"], ["WATER"], ["NORTH"], ["WATER"], ["WATER"], ["PLACE", "WOOL", 4], ["EAST"], ["WEST"], ["WATER"], ["SOUTH"]], "market": [["SELL", "WOOL", 4], ["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 4]]}, {"farmer": ["WATER"], "hands": [["NORTH"], ["NORTH"], ["WEST"], ["WEST"], ["NORTH"], ["NORTH"], ["NORTH"], ["EAST"], ["WATER"], ["WEST"], ["EAST"], ["WATER"]], "market": [["SELL", "WHEAT", 2], ["BUY_PRODUCT", "WHEAT", 11], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["WATER"], ["WATER"], ["NORTH"], ["WATER"], ["NORTH"], ["NORTH"], ["NORTH"], ["EAST"], ["WEST"], ["WEST"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 6], ["SELL", "WHEAT", 7]]}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["WEST"], ["WATER"], ["SOUTH"], ["WATER"], ["WATER"], ["EAST"], ["EAST"], ["WEST"], ["SOUTH"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WHEAT", 6]]}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["PASS"], ["NORTH"], ["WATER"], ["WATER"], ["WEST"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WHEAT", 2], ["BUY_PRODUCT", "WHEAT", 11]]}, {"farmer": ["PASS"], "hands": [["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["PASS"], ["FERTILIZE"], ["PASS"], ["PASS"], ["SOUTH"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 6], ["SELL", "WHEAT", 7]]}, {"farmer": ["PASS"], "hands": [["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["PASS"], ["PASS"], ["SOUTH"], ["PASS"], ["PASS"], ["PLACE", "WOOL", 4], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WOOL", 4], ["SELL", "WHEAT", 5]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "STRAWBERRY", 17], ["SELL", "WOOL", 4], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_PRODUCT", "WHEAT", 11]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["EAST"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["SELL", "STRAWBERRY", 9], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["NORTH"], ["FEED"], ["HARVEST"], ["PICKUP", "FERTILIZER", 8], ["NORTH"], ["EAST"], ["WEST"], ["WEST"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["HARVEST"], ["CARE"], ["EAST"], ["WEST"], ["NORTH"], ["EAST"], ["WEST"], ["WEST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["WEST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["EAST"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["HARVEST"], ["FEED"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["HARVEST"], ["WATER"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["COLLECT_FERTILIZER"], ["CARE"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["WATER"], ["COLLECT_FERTILIZER"], ["WEST"], ["EAST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["EAST"], "hands": [["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["WATER"], ["WATER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["EAST"], ["WEST"], ["EAST"], ["FERTILIZE"]], "market": [["SELL", "WHEAT", 6]]}, {"farmer": ["NORTH"], "hands": [["FEED"], ["EAST"], ["COLLECT_FERTILIZER"], ["FEED"], ["NORTH"], ["SOUTH"], ["WEST"], ["WATER"], ["COLLECT_FERTILIZER"], ["WATER"], ["COLLECT_FERTILIZER"], ["WATER"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["FEED"], "hands": [["CARE"], ["EAST"], ["EAST"], ["CARE"], ["WATER"], ["WATER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["EAST"], ["EAST"], ["NORTH"]], "market": [["SELL", "MILK", 1], ["BUY_PRODUCT", "WHEAT", 9]]}, {"farmer": ["CARE"], "hands": [["EAST"], ["EAST"], ["EAST"], ["NORTH"], ["NORTH"], ["WEST"], ["NORTH"], ["WATER"], ["NORTH"], ["SOUTH"], ["EAST"], ["WATER"]], "market": [["SELL", "MILK", 2], ["SELL", "WHEAT", 7]]}, {"farmer": ["NORTH"], "hands": [["SOUTH"], ["NORTH"], ["EAST"], ["WATER"], ["FERTILIZE"], ["WATER"], ["WATER"], ["EAST"], ["NORTH"], ["WATER"], ["WATER"], ["EAST"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["WATER"], "hands": [["FEED"], ["FEED"], ["WATER"], ["NORTH"], ["WATER"], ["WEST"], ["HARVEST"], ["FERTILIZE"], ["NORTH"], ["WEST"], ["EAST"], ["EAST"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["WEST"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["WATER"], ["EAST"], ["WATER"], ["PLANT", "WHEAT"], ["WATER"], ["HARVEST"], ["SOUTH"], ["WATER"], ["HARVEST"]], "market": [["SELL", "MILK", 1]]}, {"farmer": ["WATER"], "hands": [["WEST"], ["EAST"], ["WATER"], ["WEST"], ["EAST"], ["SOUTH"], ["WATER"], ["EAST"], ["WEST"], ["WATER"], ["NORTH"], ["WATER"]], "market": [["SELL", "MILK", 2], ["SELL", "WHEAT", 2], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["HARVEST"], "hands": [["SOUTH"], ["FEED"], ["EAST"], ["NORTH"], ["WATER"], ["WATER"], ["WEST"], ["NORTH"], ["HARVEST"], ["SOUTH"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["PICKUP", "FERTILIZER", 3], ["CARE"], ["WATER"], ["HARVEST"], ["WEST"], ["EAST"], ["WEST"], ["WATER"], ["WEST"], ["WATER"], ["NORTH"], ["WEST"]], "market": [["SELL", "WHEAT", 5]]}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["WATER"], ["WEST"], ["WEST"], ["HARVEST"], ["SOUTH"], ["NORTH"], ["WEST"]], "market": [["SELL", "WHEAT", 5]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["NORTH"], ["SOUTH"], ["WEST"], ["HARVEST"], ["WEST"], ["EAST"], ["HARVEST"], ["WEST"], ["SOUTH"], ["WATER"], ["NORTH"], ["WEST"]], "market": [["SELL", "FERTILIZER", 3], ["SELL", "WHEAT", 7]]}, {"farmer": ["WATER"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["NORTH"], ["WEST"], ["WATER"], ["SOUTH"], ["WEST"], ["EAST"], ["EAST"], ["FERTILIZE"], ["WATER"]], "market": [["SELL", "FERTILIZER", 9], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["NORTH"], ["SOUTH"], ["WEST"], ["WATER"], ["WEST"], ["EAST"], ["HARVEST"], ["WEST"], ["SOUTH"], ["WATER"], ["WEST"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 8], ["SELL", "WHEAT", 7]]}, {"farmer": ["SOUTH"], "hands": [["FERTILIZE"], ["WEST"], ["WEST"], ["SOUTH"], ["WEST"], ["WATER"], ["SOUTH"], ["WEST"], ["EAST"], ["EAST"], ["WEST"], ["PLANT", "WHEAT"]], "market": [["SELL", "FERTILIZER", 11], ["SELL", "WHEAT", 7]]}, {"farmer": ["WATER"], "hands": [["WEST"], ["SOUTH"], ["WEST"], ["PLANT", "WHEAT"], ["WEST"], ["SOUTH"], ["HARVEST"], ["SOUTH"], ["SOUTH"], ["WATER"], ["WEST"], ["WATER"]], "market": [["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["SOUTH"], "hands": [["PASS"], ["WATER"], ["PASS"], ["WATER"], ["WATER"], ["WATER"], ["EAST"], ["PASS"], ["EAST"], ["EAST"], ["PASS"], ["PASS"]], "market": [["SELL", "FERTILIZER", 13], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "MILK", 12], ["SELL", "WOOL", 8], ["SELL", "STRAWBERRY", 10], ["SELL", "FERTILIZER", 12], ["SELL", "WHEAT", 16], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["WEST"], ["PICKUP", "WHEAT", 6], ["WEST"]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["WEST"], ["HARVEST"], ["WEST"], ["PICKUP", "FERTILIZER", 8], ["NORTH"], ["WEST"], ["NORTH"], ["EAST"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 10]]}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["NORTH"], ["WATER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["SOUTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["WATER"], ["COLLECT_FERTILIZER"], ["WEST"], ["PLACE", "WOOL", 4], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "WOOL", 4]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["WEST"], ["SOUTH"], ["SOUTH"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WATER"], ["NORTH"], ["NORTH"], ["WEST"], ["EAST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["COLLECT_FERTILIZER"], ["WATER"], ["WEST"], ["FERTILIZE"], ["SOUTH"], ["HARVEST"], ["WEST"], ["WATER"], ["HARVEST"], ["WATER"], ["EAST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["SOUTH"], ["WEST"], ["NORTH"], ["WEST"], ["FERTILIZE"], ["NORTH"], ["WATER"], ["WEST"], ["NORTH"], ["HARVEST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["FERTILIZE"], ["WATER"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["SOUTH"], ["HARVEST"], ["SOUTH"], ["WATER"], ["HARVEST"], ["EAST"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["WEST"], ["SOUTH"], ["SOUTH"], ["WEST"], ["WATER"], ["FERTILIZE"], ["EAST"], ["WATER"], ["WEST"], ["EAST"], ["FEED"], ["HARVEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["WATER"], ["WATER"], ["WEST"], ["SOUTH"], ["WATER"], ["HARVEST"], ["WEST"], ["WATER"], ["HARVEST"], ["CARE"], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["EAST"], ["SOUTH"], ["WATER"], ["WATER"], ["WEST"], ["EAST"], ["SOUTH"], ["WEST"], ["EAST"], ["EAST"], ["HARVEST"]], "market": []}, {"farmer": ["EAST"], "hands": [["EAST"], ["SOUTH"], ["WATER"], ["HARVEST"], ["WEST"], ["FERTILIZE"], ["FERTILIZE"], ["WATER"], ["WATER"], ["HARVEST"], ["EAST"], ["EAST"]], "market": []}, {"farmer": ["EAST"], "hands": [["EAST"], ["WATER"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["WEST"], ["WATER"], ["EAST"], ["SOUTH"], ["WEST"], ["EAST"], ["HARVEST"]], "market": [["SELL", "WHEAT", 3]]}, {"farmer": ["FEED"], "hands": [["SOUTH"], ["SOUTH"], ["WATER"], ["SOUTH"], ["NORTH"], ["FERTILIZE"], ["EAST"], ["SOUTH"], ["FERTILIZE"], ["SOUTH"], ["EAST"], ["EAST"]], "market": [["SELL", "WHEAT", 2]]}, {"farmer": ["CARE"], "hands": [["FEED"], ["WATER"], ["EAST"], ["FERTILIZE"], ["NORTH"], ["NORTH"], ["HARVEST"], ["WATER"], ["WATER"], ["WEST"], ["EAST"], ["HARVEST"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["EAST"], "hands": [["CARE"], ["WEST"], ["EAST"], ["WEST"], ["PLANT", "WHEAT"], ["FERTILIZE"], ["EAST"], ["WEST"], ["SOUTH"], ["SOUTH"], ["FEED"], ["WEST"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["CARE"], "hands": [["EAST"], ["DIG"], ["WATER"], ["FERTILIZE"], ["WATER"], ["WEST"], ["SOUTH"], ["WATER"], ["HARVEST"], ["WEST"], ["EAST"], ["WEST"]], "market": [["BUY_PRODUCT", "WHEAT", 9], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["EAST"], ["PLANT", "WHEAT"], ["NORTH"], ["SOUTH"], ["EAST"], ["FERTILIZE"], ["WATER"], ["NORTH"], ["EAST"], ["SOUTH"], ["HARVEST"], ["WEST"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 2]]}, {"farmer": ["EAST"], "hands": [["HARVEST"], ["WATER"], ["NORTH"], ["FERTILIZE"], ["EAST"], ["SOUTH"], ["WEST"], ["NORTH"], ["HARVEST"], ["PLACE", "STRAWBERRY", 8], ["WATER"], ["SOUTH"]], "market": [["SELL", "STRAWBERRY", 8], ["SELL", "WHEAT", 3], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["NORTH"], ["NORTH"], ["NORTH"], ["NORTH"], ["FERTILIZE"], ["WEST"], ["NORTH"], ["PLANT", "WHEAT"], ["NORTH"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["WATER"], "hands": [["WATER"], ["NORTH"], ["WEST"], ["NORTH"], ["HARVEST"], ["WEST"], ["WEST"], ["NORTH"], ["WATER"], ["NORTH"], ["NORTH"], ["SOUTH"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["NORTH"], ["NORTH"], ["PASS"], ["NORTH"], ["EAST"], ["FERTILIZE"], ["WEST"], ["PASS"], ["EAST"], ["NORTH"], ["WATER"], ["PLACE", "STRAWBERRY", 8]], "market": [["SELL", "STRAWBERRY", 8]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "STRAWBERRY", 12], ["SELL", "WOOL", 4], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["NORTH"], ["PICKUP", "WHEAT", 6], ["EAST"]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["NORTH"], ["FEED"], ["HARVEST"], ["EAST"], ["NORTH"], ["SOUTH"], ["PICKUP", "FERTILIZER", 7], ["WEST"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["EAST"], ["NORTH"], ["NORTH"], ["HARVEST"], ["WEST"], ["NORTH"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["WEST"], ["HARVEST"], ["WEST"], ["HARVEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["WEST"], ["EAST"]], "market": []}, {"farmer": ["WEST"], "hands": [["FEED"], ["FEED"], ["COLLECT_FERTILIZER"], ["FEED"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["NORTH"], ["NORTH"], ["HARVEST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["CARE"], ["EAST"], ["CARE"], ["NORTH"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["WEST"], ["COLLECT_FERTILIZER"], ["WATER"], ["COLLECT_FERTILIZER"], ["SOUTH"]], "market": [["SELL", "MILK", 3], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["CARE"], "hands": [["NORTH"], ["WEST"], ["FERTILIZE"], ["COLLECT_FERTILIZER"], ["FERTILIZE"], ["NORTH"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["WEST"], ["NORTH"], ["SOUTH"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "MILK", 3], ["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 3]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["NORTH"], ["WATER"], ["NORTH"], ["WATER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["SOUTH"], ["WATER"], ["HARVEST"], ["EAST"]], "market": [["SELL", "WHEAT", 3], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["NORTH"], "hands": [["CARE"], ["FEED"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["NORTH"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["EAST"]], "market": [["SELL", "FERTILIZER", 5], ["SELL", "WHEAT", 7]]}, {"farmer": ["FEED"], "hands": [["EAST"], ["CARE"], ["WATER"], ["NORTH"], ["WATER"], ["NORTH"], ["EAST"], ["WEST"], ["EAST"], ["WATER"], ["HARVEST"], ["FERTILIZE"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 1], ["BUY_PRODUCT", "WHEAT", 10]]}, {"farmer": ["CARE"], "hands": [["SOUTH"], ["EAST"], ["NORTH"], ["NORTH"], ["NORTH"], ["WATER"], ["EAST"], ["HARVEST"], ["PLACE", "FERTILIZER", 10], ["NORTH"], ["WEST"], ["WATER"]], "market": [["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["EAST"], ["WATER"], ["NORTH"], ["WATER"], ["NORTH"], ["FERTILIZE"], ["EAST"], ["SOUTH"], ["HARVEST"], ["HARVEST"], ["NORTH"]], "market": [["SELL", "WHEAT", 2], ["BUY_PRODUCT", "WHEAT", 9]]}, {"farmer": ["EAST"], "hands": [["CARE"], ["EAST"], ["EAST"], ["HARVEST"], ["EAST"], ["WATER"], ["EAST"], ["EAST"], ["SOUTH"], ["WEST"], ["EAST"], ["FERTILIZE"]], "market": [["SELL", "FERTILIZER", 4], ["SELL", "WHEAT", 7]]}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["EAST"], ["HARVEST"], ["EAST"], ["WATER"], ["EAST"], ["FERTILIZE"], ["EAST"], ["HARVEST"], ["HARVEST"], ["EAST"], ["WATER"]], "market": [["SELL", "WHEAT", 5], ["BUY_PRODUCT", "WHEAT", 10]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["EAST"], ["EAST"], ["WATER"], ["EAST"], ["EAST"], ["EAST"], ["EAST"], ["WEST"], ["SOUTH"], ["EAST"], ["EAST"]], "market": [["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7]]}, {"farmer": ["WATER"], "hands": [["CARE"], ["FEED"], ["WATER"], ["WEST"], ["WATER"], ["EAST"], ["EAST"], ["NORTH"], ["HARVEST"], ["HARVEST"], ["EAST"], ["WATER"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 2], ["BUY_PRODUCT", "WHEAT", 11]]}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["CARE"], ["WEST"], ["DIG"], ["WEST"], ["EAST"], ["WEST"], ["PLACE", "STRAWBERRY", 10], ["SOUTH"], ["EAST"], ["PLACE", "STRAWBERRY", 6], ["SOUTH"]], "market": [["SELL", "STRAWBERRY", 16], ["SELL", "FERTILIZER", 13], ["SELL", "WHEAT", 7]]}, {"farmer": ["WATER"], "hands": [["WEST"], ["WEST"], ["WATER"], ["PLANT", "CARROT"], ["WEST"], ["FERTILIZE"], ["WEST"], ["SOUTH"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WATER"]], "market": [["BUY_PRODUCT", "WHEAT", 11]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["WEST"], ["WEST"], ["WATER"], ["WEST"], ["WATER"], ["WEST"], ["SOUTH"], ["EAST"], ["EAST"], ["WEST"], ["WEST"]], "market": [["SELL", "WHEAT", 7], ["BUY_SEED", "CARROT", 1]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["SOUTH"], ["WEST"], ["SOUTH"], ["HARVEST"], ["SOUTH"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["WEST"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["FERTILIZE"], ["WEST"], ["SOUTH"], ["PLANT", "WHEAT"], ["EAST"], ["SOUTH"], ["WEST"]], "market": [["SELL", "WHEAT", 3]]}, {"farmer": ["WEST"], "hands": [["SOUTH"], ["WEST"], ["WEST"], ["WEST"], ["DIG"], ["WEST"], ["WEST"], ["HARVEST"], ["WATER"], ["SOUTH"], ["HARVEST"], ["WEST"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["SOUTH"], "hands": [["WEST"], ["SOUTH"], ["WEST"], ["SOUTH"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["PLACE", "WOOL", 4], ["WEST"], ["WEST"]], "market": [["SELL", "WOOL", 4], ["SELL", "WHEAT", 4]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "WOOL", 12], ["SELL", "STRAWBERRY", 16], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["NORTH"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["EAST"], ["FEED"], ["HARVEST"], ["PICKUP", "FERTILIZER", 3], ["WEST"], ["SOUTH"], ["EAST"], ["NORTH"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["COLLECT_FERTILIZER"], ["WEST"], ["HARVEST"], ["WATER"], ["NORTH"], ["NORTH"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["HARVEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["WATER"], ["WEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["FEED"], ["NORTH"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["WEST"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["CARE"], ["HARVEST"], ["WEST"], ["WATER"], ["WATER"], ["EAST"], ["WATER"], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["NORTH"], "hands": [["FEED"], ["NORTH"], ["NORTH"], ["EAST"], ["NORTH"], ["NORTH"], ["WEST"], ["WEST"], ["EAST"], ["NORTH"], ["WATER"], ["PLANT", "WHEAT"]], "market": [["SELL", "MILK", 5]]}, {"farmer": ["FEED"], "hands": [["CARE"], ["FEED"], ["HARVEST"], ["EAST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["WATER"], ["WATER"], ["COLLECT_FERTILIZER"], ["WATER"], ["SOUTH"], ["WATER"]], "market": [["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["CARE"], "hands": [["EAST"], ["CARE"], ["NORTH"], ["EAST"], ["SOUTH"], ["NORTH"], ["SOUTH"], ["WEST"], ["NORTH"], ["EAST"], ["WATER"], ["NORTH"]], "market": [["SELL", "MILK", 3]]}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["EAST"], ["HARVEST"], ["FEED"], ["SOUTH"], ["WATER"], ["SOUTH"], ["WATER"], ["HARVEST"], ["WATER"], ["SOUTH"], ["WATER"]], "market": []}, {"farmer": ["EAST"], "hands": [["FEED"], ["SOUTH"], ["SOUTH"], ["CARE"], ["SOUTH"], ["WEST"], ["WATER"], ["SOUTH"], ["NORTH"], ["EAST"], ["SOUTH"], ["HARVEST"]], "market": [["SELL", "WHEAT", 3]]}, {"farmer": ["SOUTH"], "hands": [["CARE"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["EAST"], ["SOUTH"], ["WEST"], ["HARVEST"], ["WATER"], ["HARVEST"], ["EAST"], ["SOUTH"], ["PLANT", "WHEAT"]], "market": [["SELL", "MILK", 3]]}, {"farmer": ["EAST"], "hands": [["EAST"], ["SOUTH"], ["SOUTH"], ["EAST"], ["PLACE", "WOOL", 4], ["PLANT", "WHEAT"], ["SOUTH"], ["HARVEST"], ["NORTH"], ["EAST"], ["FERTILIZE"], ["WATER"]], "market": [["SELL", "WOOL", 4], ["SELL", "WHEAT", 4], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["SOUTH"], "hands": [["EAST"], ["SOUTH"], ["WEST"], ["HARVEST"], ["SOUTH"], ["WATER"], ["FERTILIZE"], ["EAST"], ["HARVEST"], ["EAST"], ["WATER"], ["EAST"]], "market": [["BUY_PRODUCT", "WHEAT", 8], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["FEED"], "hands": [["HARVEST"], ["WATER"], ["SOUTH"], ["EAST"], ["SOUTH"], ["WEST"], ["WATER"], ["EAST"], ["NORTH"], ["EAST"], ["HARVEST"], ["DIG"]], "market": [["SELL", "MILK", 1], ["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 1]]}, {"farmer": ["CARE"], "hands": [["NORTH"], ["SOUTH"], ["PLACE", "WOOL", 4], ["HARVEST"], ["WEST"], ["PLANT", "WHEAT"], ["HARVEST"], ["WATER"], ["WATER"], ["HARVEST"], ["EAST"], ["PLANT", "WHEAT"]], "market": [["SELL", "WOOL", 4], ["SELL", "WHEAT", 2], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["EAST"], "hands": [["HARVEST"], ["FERTILIZE"], ["NORTH"], ["NORTH"], ["SOUTH"], ["WATER"], ["EAST"], ["SOUTH"], ["EAST"], ["EAST"], ["SOUTH"], ["WATER"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 1], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["WATER"], "hands": [["EAST"], ["WATER"], ["NORTH"], ["HARVEST"], ["WATER"], ["SOUTH"], ["WATER"], ["EAST"], ["HARVEST"], ["HARVEST"], ["WATER"], ["EAST"]], "market": [["SELL", "WHEAT", 1], ["BUY_PRODUCT", "WHEAT", 9]]}, {"farmer": ["NORTH"], "hands": [["HARVEST"], ["SOUTH"], ["NORTH"], ["WATER"], ["WEST"], ["PLANT", "WHEAT"], ["SOUTH"], ["EAST"], ["SOUTH"], ["NORTH"], ["WEST"], ["DIG"]], "market": [["SELL", "FERTILIZER", 7], ["SELL", "WHEAT", 7]]}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["WATER"], ["DIG"], ["WEST"], ["WEST"], ["WATER"], ["DIG"], ["WATER"], ["WEST"], ["HARVEST"], ["DIG"], ["PLANT", "WHEAT"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 1], ["BUY_PRODUCT", "WHEAT", 8], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WATER"], "hands": [["WATER"], ["EAST"], ["PLANT", "WHEAT"], ["WEST"], ["SOUTH"], ["EAST"], ["PLANT", "WHEAT"], ["NORTH"], ["SOUTH"], ["WEST"], ["PLANT", "WHEAT"], ["WATER"]], "market": [["SELL", "FERTILIZER", 9], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["NORTH"], ["WATER"], ["WATER"], ["FERTILIZE"], ["NORTH"], ["WATER"], ["NORTH"], ["WEST"], ["WATER"], ["WATER"], ["SOUTH"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 2], ["BUY_PRODUCT", "WHEAT", 9], ["BUY_SEED", "WHEAT", 3]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "STRAWBERRY", 33], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["WEST"], ["PICKUP", "WHEAT", 6], ["EAST"]], "market": [["SELL", "MILK", 6], ["SELL", "STRAWBERRY", 4], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["WEST"], ["FEED"], ["HARVEST"], ["PICKUP", "FERTILIZER", 8], ["NORTH"], ["NORTH"], ["WEST"], ["WEST"]], "market": [["HIRE"], ["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["HARVEST"], ["CARE"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["WEST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["HARVEST"], ["HARVEST"], ["NORTH"], ["HARVEST"], ["HARVEST"], ["EAST"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["HARVEST"], ["FEED"], ["HARVEST"], ["PLACE", "WOOL", 4], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "WOOL", 4]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["WEST"], ["CARE"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["WEST"], ["EAST"], ["HARVEST"], ["SOUTH"], ["SOUTH"], ["EAST"]], "market": [["BUY_PRODUCT", "WHEAT", 9]]}, {"farmer": ["EAST"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["EAST"], ["WEST"], ["WATER"], ["WATER"], ["WEST"], ["WEST"], ["SOUTH"], ["EAST"]], "market": [["SELL", "WHEAT", 5]]}, {"farmer": ["NORTH"], "hands": [["FEED"], ["NORTH"], ["WEST"], ["NORTH"], ["EAST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["EAST"], ["HARVEST"], ["SOUTH"], ["SOUTH"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "WHEAT", 3]]}, {"farmer": ["FEED"], "hands": [["CARE"], ["FEED"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["EAST"], ["EAST"], ["FERTILIZE"], ["SOUTH"], ["HARVEST"], ["HARVEST"], ["EAST"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["CARE"], "hands": [["EAST"], ["CARE"], ["EAST"], ["NORTH"], ["EAST"], ["PLACE", "FERTILIZER", 10], ["EAST"], ["WATER"], ["HARVEST"], ["WEST"], ["WEST"], ["WATER"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 4], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["EAST"], "hands": [["SOUTH"], ["NORTH"], ["EAST"], ["NORTH"], ["WATER"], ["PICKUP", "FERTILIZER", 8], ["SOUTH"], ["EAST"], ["WEST"], ["HARVEST"], ["HARVEST"], ["EAST"]], "market": [["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["NORTH"], ["EAST"], ["NORTH"], ["EAST"], ["SOUTH"], ["EAST"], ["FERTILIZE"], ["HARVEST"], ["SOUTH"], ["SOUTH"], ["WATER"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 4]]}, {"farmer": ["SOUTH"], "hands": [["CARE"], ["WATER"], ["EAST"], ["WATER"], ["FERTILIZE"], ["SOUTH"], ["SOUTH"], ["WATER"], ["EAST"], ["HARVEST"], ["HARVEST"], ["EAST"]], "market": [["SELL", "FERTILIZER", 3], ["SELL", "WHEAT", 7], ["BUY_PRODUCT", "WHEAT", 9]]}, {"farmer": ["EAST"], "hands": [["NORTH"], ["NORTH"], ["PLACE", "WOOL", 4], ["SOUTH"], ["WATER"], ["SOUTH"], ["FEED"], ["NORTH"], ["EAST"], ["EAST"], ["WEST"], ["FERTILIZE"]], "market": [["SELL", "WOOL", 4], ["SELL", "FERTILIZER", 11], ["SELL", "WHEAT", 7]]}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["WATER"], ["WEST"], ["WATER"], ["NORTH"], ["WATER"], ["CARE"], ["WATER"], ["NORTH"], ["EAST"], ["HARVEST"], ["WATER"]], "market": [["SELL", "FERTILIZER", 2], ["SELL", "WHEAT", 7], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["FEED"], "hands": [["WATER"], ["HARVEST"], ["WEST"], ["HARVEST"], ["NORTH"], ["WEST"], ["NORTH"], ["WEST"], ["EAST"], ["EAST"], ["WEST"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7]]}, {"farmer": ["CARE"], "hands": [["EAST"], ["PLANT", "WHEAT"], ["WATER"], ["PLANT", "WHEAT"], ["FERTILIZE"], ["SOUTH"], ["EAST"], ["WATER"], ["NORTH"], ["NORTH"], ["HARVEST"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7]]}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["WATER"], ["WEST"], ["WATER"], ["WATER"], ["WATER"], ["NORTH"], ["EAST"], ["PLACE", "STRAWBERRY", 10], ["EAST"], ["EAST"], ["WATER"]], "market": [["SELL", "STRAWBERRY", 10], ["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["WEST"], "hands": [["HARVEST"], ["NORTH"], ["WEST"], ["SOUTH"], ["NORTH"], ["WEST"], ["WEST"], ["NORTH"], ["WEST"], ["NORTH"], ["NORTH"], ["WEST"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["WEST"], "hands": [["DIG"], ["DIG"], ["NORTH"], ["PLANT", "WHEAT"], ["NORTH"], ["WEST"], ["NORTH"], ["WATER"], ["SOUTH"], ["PLACE", "STRAWBERRY", 6], ["EAST"], ["FERTILIZE"]], "market": [["SELL", "STRAWBERRY", 6], ["SELL", "FERTILIZER", 2], ["SELL", "WHEAT", 7]]}, {"farmer": ["WEST"], "hands": [["PLANT", "WHEAT"], ["PLANT", "CARROT"], ["WATER"], ["WATER"], ["WATER"], ["HARVEST"], ["EAST"], ["WEST"], ["WATER"], ["SOUTH"], ["NORTH"], ["WEST"]], "market": [["SELL", "WHEAT", 2], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["WATER"], ["WATER"], ["EAST"], ["EAST"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["WEST"], ["SOUTH"], ["EAST"], ["WEST"]], "market": [["SELL", "WHEAT", 3], ["BUY_SEED", "CARROT", 1], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["WEST"], ["NORTH"], ["NORTH"], ["FERTILIZE"], ["NORTH"], ["WEST"], ["WEST"], ["WEST"], ["WATER"], ["NORTH"], ["WEST"]], "market": [["SELL", "WHEAT", 3]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "STRAWBERRY", 19], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["WEST"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["SELL", "MILK", 12], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["SOUTH"], ["HARVEST"], ["NORTH"], ["PICKUP", "FERTILIZER", 8], ["WEST"], ["EAST"], ["NORTH"], ["WEST"]], "market": [["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["WATER"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["EAST"], ["HARVEST"], ["EAST"], ["NORTH"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["EAST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["EAST"], ["HARVEST"], ["NORTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["FEED"], ["FEED"], ["WATER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["EAST"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["FEED"], "hands": [["CARE"], ["CARE"], ["WEST"], ["WEST"], ["WATER"], ["EAST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["CARE"], "hands": [["NORTH"], ["NORTH"], ["WATER"], ["SOUTH"], ["NORTH"], ["EAST"], ["SOUTH"], ["HARVEST"], ["HARVEST"], ["EAST"], ["WATER"]], "market": [["SELL", "WHEAT", 5]]}, {"farmer": ["EAST"], "hands": [["FEED"], ["FEED"], ["WEST"], ["COLLECT_FERTILIZER"], ["WATER"], ["HARVEST"], ["FERTILIZE"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"]], "market": [["SELL", "WHEAT", 4]]}, {"farmer": ["NORTH"], "hands": [["CARE"], ["CARE"], ["WATER"], ["SOUTH"], ["EAST"], ["WEST"], ["WATER"], ["HARVEST"], ["HARVEST"], ["WEST"], ["WATER"]], "market": [["SELL", "WHEAT", 2], ["BUY_PRODUCT", "WHEAT", 11]]}, {"farmer": ["FEED"], "hands": [["EAST"], ["WEST"], ["WEST"], ["FERTILIZE"], ["WATER"], ["WEST"], ["WEST"], ["NORTH"], ["EAST"], ["WEST"], ["WEST"]], "market": [["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7]]}, {"farmer": ["CARE"], "hands": [["SOUTH"], ["FEED"], ["WATER"], ["WEST"], ["EAST"], ["WEST"], ["FERTILIZE"], ["HARVEST"], ["EAST"], ["COLLECT_FERTILIZER"], ["WATER"]], "market": [["SELL", "WHEAT", 3], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["SOUTH"], "hands": [["FEED"], ["CARE"], ["NORTH"], ["FERTILIZE"], ["EAST"], ["PLACE", "STRAWBERRY", 2], ["WATER"], ["SOUTH"], ["HARVEST"], ["SOUTH"], ["HARVEST"]], "market": [["SELL", "WHEAT", 7], ["SELL", "STRAWBERRY", 2], ["SELL", "FERTILIZER", 2]]}, {"farmer": ["SOUTH"], "hands": [["CARE"], ["EAST"], ["WATER"], ["WEST"], ["HARVEST"], ["SOUTH"], ["SOUTH"], ["WEST"], ["EAST"], ["SOUTH"], ["PLANT", "CARROT"]], "market": [["SELL", "WHEAT", 3], ["BUY_PRODUCT", "WHEAT", 12]]}, {"farmer": ["FEED"], "hands": [["SOUTH"], ["EAST"], ["NORTH"], ["FERTILIZE"], ["EAST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["WATER"]], "market": [["SELL", "FERTILIZER", 8], ["SELL", "WHEAT", 7], ["BUY_SEED", "CARROT", 1]]}, {"farmer": ["CARE"], "hands": [["FEED"], ["EAST"], ["NORTH"], ["SOUTH"], ["HARVEST"], ["WEST"], ["WATER"], ["WEST"], ["SOUTH"], ["SOUTH"], ["WEST"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 2], ["BUY_PRODUCT", "WHEAT", 10]]}, {"farmer": ["WEST"], "hands": [["CARE"], ["EAST"], ["WATER"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WEST"], ["SOUTH"], ["HARVEST"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 8], ["SELL", "WHEAT", 7]]}, {"farmer": ["WEST"], "hands": [["EAST"], ["EAST"], ["NORTH"], ["SOUTH"], ["WEST"], ["FERTILIZE"], ["WATER"], ["PLACE", "WOOL", 4], ["WEST"], ["FERTILIZE"], ["SOUTH"]], "market": [["SELL", "WOOL", 4], ["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 3], ["BUY_PRODUCT", "WHEAT", 13]]}, {"farmer": ["WEST"], "hands": [["FEED"], ["EAST"], ["WATER"], ["WATER"], ["SOUTH"], ["WATER"], ["SOUTH"], ["EAST"], ["WEST"], ["WATER"], ["HARVEST"]], "market": [["SELL", "FERTILIZER", 7], ["SELL", "WHEAT", 7]]}, {"farmer": ["WEST"], "hands": [["CARE"], ["NORTH"], ["EAST"], ["WEST"], ["HARVEST"], ["WEST"], ["WATER"], ["EAST"], ["WEST"], ["WEST"], ["PLANT", "WHEAT"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 2], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["HARVEST"], "hands": [["EAST"], ["HARVEST"], ["WATER"], ["WATER"], ["WEST"], ["SOUTH"], ["HARVEST"], ["EAST"], ["SOUTH"], ["FERTILIZE"], ["WATER"]], "market": [["SELL", "FERTILIZER", 6], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["EAST"], ["EAST"], ["SOUTH"], ["SOUTH"], ["WEST"], ["WATER"], ["SOUTH"], ["DIG"], ["WEST"], ["WEST"], ["SOUTH"]], "market": [["SELL", "FERTILIZER", 5], ["SELL", "WHEAT", 7], ["BUY_PRODUCT", "WHEAT", 10]]}, {"farmer": ["WATER"], "hands": [["HARVEST"], ["HARVEST"], ["PLANT", "WHEAT"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WATER"], ["PLANT", "WHEAT"], ["SOUTH"], ["FERTILIZE"], ["PLANT", "WHEAT"]], "market": [["SELL", "FERTILIZER", 14], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["WATER"], ["WATER"], ["EAST"], ["WEST"], ["HARVEST"], ["EAST"], ["WATER"], ["PLACE", "STRAWBERRY", 10], ["NORTH"], ["WATER"]], "market": [["SELL", "STRAWBERRY", 10], ["SELL", "FERTILIZER", 10], ["SELL", "WHEAT", 7], ["BUY_PRODUCT", "WHEAT", 8], ["BUY_SEED", "WHEAT", 3]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "WOOL", 12], ["SELL", "STRAWBERRY", 20], ["SELL", "WHEAT", 7], ["SELL", "MILK", 1], ["SELL", "CARROT", 3], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["EAST"], ["PICKUP", "WHEAT", 6], ["NORTH"]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["NORTH"], ["NORTH"], ["HARVEST"], ["PICKUP", "FERTILIZER", 8], ["WEST"], ["EAST"], ["SOUTH"], ["WEST"]], "market": [["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["HARVEST"], ["NORTH"], ["EAST"], ["NORTH"], ["WEST"], ["EAST"], ["HARVEST"], ["WEST"], ["COLLECT_FERTILIZER"]], "market": [["BUY_PRODUCT", "WHEAT", 10]]}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["HARVEST"], ["HARVEST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["WEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["PLACE", "MILK", 3], ["COLLECT_FERTILIZER"], ["EAST"], ["HARVEST"], ["HARVEST"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "WHEAT", 4]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["COLLECT_FERTILIZER"], ["WEST"], ["WEST"], ["WEST"], ["EAST"], ["EAST"], ["WEST"], ["WEST"], ["NORTH"]], "market": [["SELL", "WHEAT", 5]]}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WATER"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["NORTH"], ["WATER"], ["HARVEST"], ["HARVEST"], ["WEST"]], "market": [["SELL", "WHEAT", 1], ["BUY_PRODUCT", "WHEAT", 12]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["SOUTH"], ["NORTH"], ["NORTH"], ["SOUTH"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["WEST"], ["WEST"]], "market": [["SELL", "MILK", 8], ["SELL", "FERTILIZER", 3], ["SELL", "WHEAT", 7]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["SOUTH"], ["NORTH"], ["WATER"], ["PLACE", "WOOL", 8], ["SOUTH"], ["NORTH"], ["WATER"], ["HARVEST"], ["HARVEST"], ["NORTH"]], "market": [["SELL", "WOOL", 1], ["BUY_PRODUCT", "WHEAT", 10]]}, {"farmer": ["WEST"], "hands": [["WEST"], ["HARVEST"], ["WATER"], ["WEST"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["WEST"], ["SOUTH"], ["WATER"]], "market": [["SELL", "WOOL", 7], ["SELL", "WHEAT", 4]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["WEST"], ["SOUTH"], ["NORTH"], ["NORTH"], ["HARVEST"], ["SOUTH"], ["NORTH"], ["HARVEST"], ["SOUTH"], ["EAST"]], "market": [["SELL", "WHEAT", 2]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["WATER"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["FERTILIZE"], ["EAST"], ["HARVEST"], ["EAST"]], "market": [["SELL", "WHEAT", 1], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["EAST"], "hands": [["EAST"], ["WEST"], ["EAST"], ["EAST"], ["NORTH"], ["NORTH"], ["SOUTH"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WATER"]], "market": [["SELL", "FERTILIZER", 5], ["SELL", "WHEAT", 7]]}, {"farmer": ["EAST"], "hands": [["EAST"], ["HARVEST"], ["NORTH"], ["EAST"], ["WATER"], ["PLACE", "STRAWBERRY", 2], ["SOUTH"], ["NORTH"], ["SOUTH"], ["HARVEST"], ["EAST"]], "market": [["SELL", "STRAWBERRY", 2], ["SELL", "WHEAT", 3], ["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["FEED"], "hands": [["SOUTH"], ["EAST"], ["EAST"], ["WATER"], ["EAST"], ["SOUTH"], ["SOUTH"], ["WATER"], ["HARVEST"], ["SOUTH"], ["EAST"]], "market": [["SELL", "FERTILIZER", 3], ["SELL", "WHEAT", 7]]}, {"farmer": ["CARE"], "hands": [["FEED"], ["SOUTH"], ["NORTH"], ["WEST"], ["WATER"], ["SOUTH"], ["SOUTH"], ["WEST"], ["EAST"], ["WATER"], ["DIG"]], "market": [["SELL", "WHEAT", 4], ["BUY_PRODUCT", "WHEAT", 11]]}, {"farmer": ["EAST"], "hands": [["CARE"], ["HARVEST"], ["WATER"], ["WATER"], ["EAST"], ["SOUTH"], ["HARVEST"], ["DIG"], ["NORTH"], ["EAST"], ["PLANT", "WHEAT"]], "market": [["SELL", "FERTILIZER", 3], ["SELL", "WHEAT", 7]]}, {"farmer": ["EAST"], "hands": [["EAST"], ["SOUTH"], ["EAST"], ["WEST"], ["SOUTH"], ["HARVEST"], ["WATER"], ["PLANT", "WHEAT"], ["EAST"], ["HARVEST"], ["WATER"]], "market": [["SELL", "WHEAT", 7], ["BUY_PRODUCT", "WHEAT", 12], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["FEED"], "hands": [["SOUTH"], ["DIG"], ["WATER"], ["WEST"], ["EAST"], ["PLANT", "WHEAT"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["NORTH"], ["EAST"]], "market": [["SELL", "FERTILIZER", 8], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["CARE"], "hands": [["FEED"], ["PLANT", "WHEAT"], ["EAST"], ["DIG"], ["DIG"], ["WATER"], ["PLANT", "WHEAT"], ["SOUTH"], ["EAST"], ["WATER"], ["DIG"]], "market": [["SELL", "WHEAT", 7], ["BUY_PRODUCT", "WHEAT", 13], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["NORTH"], "hands": [["CARE"], ["WATER"], ["FERTILIZE"], ["PLANT", "CARROT"], ["PLANT", "WHEAT"], ["SOUTH"], ["WATER"], ["DIG"], ["NORTH"], ["NORTH"], ["PLANT", "WHEAT"]], "market": [["SELL", "FERTILIZER", 7], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["NORTH"], ["SOUTH"], ["WATER"], ["WATER"], ["PLANT", "WHEAT"], ["NORTH"], ["PLANT", "WHEAT"], ["PLACE", "STRAWBERRY", 10], ["NORTH"], ["WATER"]], "market": [["SELL", "STRAWBERRY", 10], ["SELL", "WHEAT", 6], ["BUY_PRODUCT", "WHEAT", 13], ["BUY_SEED", "CARROT", 1], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["DIG"], "hands": [["DIG"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["WATER"], ["NORTH"], ["WATER"], ["WEST"], ["WATER"], ["SOUTH"]], "market": [["SELL", "WHEAT", 3], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "STRAWBERRY", 17], ["SELL", "FERTILIZER", 2], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["BUY_PRODUCT", "WHEAT", 9]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["WEST"], ["PICKUP", "WHEAT", 6], ["WEST"]], "market": [["SELL", "STRAWBERRY", 2], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["WEST"], ["FEED"], ["WEST"], ["PICKUP", "FERTILIZER", 8], ["NORTH"], ["WEST"], ["NORTH"], ["EAST"]], "market": [["HIRE"]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["HARVEST"], ["CARE"], ["HARVEST"], ["WEST"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WEST"], ["WEST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["NORTH"], ["WATER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["WATER"], ["WEST"], ["EAST"], ["PLACE", "WOOL", 4], ["COLLECT_FERTILIZER"], ["WEST"], ["SOUTH"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "WOOL", 4]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["CARE"], ["WEST"], ["FEED"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WATER"], ["COLLECT_FERTILIZER"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["NORTH"], ["WEST"], ["WATER"], ["CARE"], ["EAST"], ["WEST"], ["WATER"], ["WEST"], ["WEST"], ["EAST"], ["WATER"]], "market": [["BUY_PRODUCT", "WHEAT", 8]]}, {"farmer": ["NORTH"], "hands": [["FEED"], ["NORTH"], ["WEST"], ["EAST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["HARVEST"], ["WATER"], ["COLLECT_FERTILIZER"], ["EAST"], ["NORTH"]], "market": [["SELL", "MILK", 9], ["SELL", "FERTILIZER", 1], ["SELL", "WHEAT", 7]]}, {"farmer": ["FEED"], "hands": [["CARE"], ["FEED"], ["WATER"], ["EAST"], ["EAST"], ["EAST"], ["SOUTH"], ["SOUTH"], ["WEST"], ["SOUTH"], ["WATER"]], "market": []}, {"farmer": ["CARE"], "hands": [["EAST"], ["CARE"], ["NORTH"], ["EAST"], ["EAST"], ["PLACE", "FERTILIZER", 10], ["NORTH"], ["WATER"], ["WEST"], ["COLLECT_FERTILIZER"], ["WEST"]], "market": [["SELL", "FERTILIZER", 1]]}, {"farmer": ["NORTH"], "hands": [["SOUTH"], ["EAST"], ["WATER"], ["FEED"], ["EAST"], ["SOUTH"], ["NORTH"], ["WEST"], ["WATER"], ["EAST"], ["WATER"]], "market": []}, {"farmer": ["WATER"], "hands": [["FEED"], ["EAST"], ["NORTH"], ["CARE"], ["WATER"], ["SOUTH"], ["WATER"], ["WATER"], ["WEST"], ["EAST"], ["HARVEST"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["CARE"], ["EAST"], ["WATER"], ["NORTH"], ["EAST"], ["WATER"], ["HARVEST"], ["WEST"], ["NORTH"], ["HARVEST"], ["PLANT", "WHEAT"]], "market": []}, {"farmer": ["PLANT", "WHEAT"], "hands": [["EAST"], ["WEST"], ["HARVEST"], ["NORTH"], ["NORTH"], ["WEST"], ["WEST"], ["WATER"], ["WATER"], ["NORTH"], ["WATER"]], "market": [["SELL", "WHEAT", 6], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WATER"], "hands": [["SOUTH"], ["NORTH"], ["PLANT", "WHEAT"], ["PLANT", "WHEAT"], ["HARVEST"], ["WATER"], ["WATER"], ["NORTH"], ["HARVEST"], ["NORTH"], ["EAST"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 1], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["FEED"], ["WEST"], ["WATER"], ["WATER"], ["NORTH"], ["SOUTH"], ["HARVEST"], ["WATER"], ["PLANT", "WHEAT"], ["NORTH"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 5], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["WATER"], "hands": [["CARE"], ["NORTH"], ["EAST"], ["NORTH"], ["NORTH"], ["WATER"], ["WEST"], ["EAST"], ["WATER"], ["HARVEST"], ["NORTH"]], "market": [["SELL", "FERTILIZER", 3], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["NORTH"], ["WATER"], ["SOUTH"], ["NORTH"], ["NORTH"], ["WEST"], ["WATER"], ["WATER"], ["SOUTH"], ["WATER"], ["HARVEST"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 2]]}, {"farmer": ["WATER"], "hands": [["PLANT", "WHEAT"], ["EAST"], ["PLANT", "WHEAT"], ["HARVEST"], ["HARVEST"], ["WATER"], ["EAST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["PLANT", "CARROT"]], "market": [["SELL", "WHEAT", 7], ["SELL", "FERTILIZER", 2]]}, {"farmer": ["WEST"], "hands": [["WATER"], ["EAST"], ["WATER"], ["EAST"], ["WEST"], ["WEST"], ["PLANT", "WHEAT"], ["WEST"], ["SOUTH"], ["DIG"], ["WATER"]], "market": [["SELL", "FERTILIZER", 5], ["SELL", "WHEAT", 7], ["BUY_SEED", "CARROT", 1], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["DIG"], "hands": [["NORTH"], ["NORTH"], ["SOUTH"], ["WATER"], ["SOUTH"], ["WATER"], ["WATER"], ["SOUTH"], ["FERTILIZE"], ["PLANT", "WHEAT"], ["WEST"]], "market": [["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PLANT", "CARROT"], "hands": [["DIG"], ["PLANT", "WHEAT"], ["SOUTH"], ["WEST"], ["WEST"], ["SOUTH"], ["EAST"], ["WATER"], ["SOUTH"], ["WATER"], ["WEST"]], "market": [["SELL", "WHEAT", 6], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["WATER"], "hands": [["NORTH"], ["WATER"], ["EAST"], ["EAST"], ["SOUTH"], ["WATER"], ["WEST"], ["SOUTH"], ["FERTILIZE"], ["WEST"], ["DIG"]], "market": [["SELL", "WHEAT", 6], ["BUY_SEED", "CARROT", 1], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "WOOL", 4], ["SELL", "STRAWBERRY", 8], ["SELL", "FERTILIZER", 6], ["SELL", "CARROT", 2], ["SELL", "WHEAT", 13], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["NORTH"], "hands": [["PICKUP", "WHEAT", 6], ["PICKUP", "WHEAT", 6], ["NORTH"], ["PICKUP", "WHEAT", 6], ["EAST"]], "market": [["SELL", "FERTILIZER", 4], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["NORTH"], ["FEED"], ["HARVEST"], ["EAST"], ["NORTH"], ["SOUTH"], ["NORTH"], ["WEST"]], "market": [["HIRE"]]}, {"farmer": ["WEST"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["EAST"], ["NORTH"], ["HARVEST"], ["HARVEST"], ["NORTH"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["FEED"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["WEST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["EAST"], ["HARVEST"], ["HARVEST"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["FEED"], ["FEED"], ["EAST"], ["FEED"], ["EAST"], ["WEST"], ["HARVEST"], ["HARVEST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["EAST"], "hands": [["CARE"], ["CARE"], ["NORTH"], ["CARE"], ["EAST"], ["WEST"], ["WEST"], ["WEST"], ["EAST"], ["SOUTH"], ["WEST"]], "market": []}, {"farmer": ["NORTH"], "hands": [["EAST"], ["COLLECT_FERTILIZER"], ["WATER"], ["WEST"], ["WATER"], ["COLLECT_FERTILIZER"], ["WATER"], ["HARVEST"], ["EAST"], ["HARVEST"], ["WEST"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["EAST"], ["EAST"], ["FEED"], ["WEST"], ["EAST"], ["HARVEST"], ["WEST"], ["EAST"], ["WEST"], ["COLLECT_FERTILIZER"]], "market": [["SELL", "MILK", 6], ["SELL", "WHEAT", 2]]}, {"farmer": ["CARE"], "hands": [["CARE"], ["COLLECT_FERTILIZER"], ["WATER"], ["CARE"], ["WATER"], ["NORTH"], ["NORTH"], ["HARVEST"], ["FERTILIZE"], ["HARVEST"], ["WEST"]], "market": []}, {"farmer": ["COLLECT_FERTILIZER"], "hands": [["SOUTH"], ["SOUTH"], ["EAST"], ["NORTH"], ["NORTH"], ["COLLECT_FERTILIZER"], ["WATER"], ["WEST"], ["WATER"], ["WEST"], ["NORTH"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["FEED"], ["SOUTH"], ["WATER"], ["WATER"], ["NORTH"], ["EAST"], ["HARVEST"], ["HARVEST"], ["NORTH"], ["HARVEST"], ["NORTH"]], "market": [["SELL", "WHEAT", 3]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["CARE"], ["HARVEST"], ["NORTH"], ["WEST"], ["WATER"], ["EAST"], ["NORTH"], ["SOUTH"], ["NORTH"], ["EAST"], ["WATER"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["WATER"], "hands": [["NORTH"], ["SOUTH"], ["WATER"], ["WATER"], ["NORTH"], ["EAST"], ["WATER"], ["HARVEST"], ["WATER"], ["EAST"], ["NORTH"]], "market": [["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["NORTH"], "hands": [["EAST"], ["WATER"], ["EAST"], ["NORTH"], ["WEST"], ["EAST"], ["HARVEST"], ["EAST"], ["SOUTH"], ["EAST"], ["WATER"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["NORTH"], "hands": [["NORTH"], ["SOUTH"], ["WATER"], ["NORTH"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["EAST"], ["WATER"], ["EAST"], ["HARVEST"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["PLANT", "WHEAT"], ["WATER"], ["WEST"], ["NORTH"], ["HARVEST"], ["FERTILIZE"], ["SOUTH"], ["EAST"], ["WEST"], ["PLACE", "STRAWBERRY", 6], ["PLANT", "WHEAT"]], "market": [["SELL", "STRAWBERRY", 6], ["SELL", "WHEAT", 7]]}, {"farmer": ["WATER"], "hands": [["WATER"], ["WEST"], ["WEST"], ["WATER"], ["PLANT", "WHEAT"], ["WEST"], ["SOUTH"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["WATER"]], "market": [["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 3]]}, {"farmer": ["SOUTH"], "hands": [["WEST"], ["WATER"], ["WATER"], ["WEST"], ["WEST"], ["WEST"], ["EAST"], ["EAST"], ["DIG"], ["WEST"], ["WEST"]], "market": [["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 1]]}, {"farmer": ["PLANT", "WHEAT"], "hands": [["WEST"], ["WEST"], ["WEST"], ["PLANT", "WHEAT"], ["PLANT", "WHEAT"], ["WEST"], ["SOUTH"], ["NORTH"], ["PLANT", "WHEAT"], ["SOUTH"], ["WEST"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["WATER"], "hands": [["WEST"], ["WATER"], ["WATER"], ["WATER"], ["WEST"], ["WEST"], ["PLACE", "WOOL", 4], ["PLACE", "STRAWBERRY", 10], ["WATER"], ["HARVEST"], ["DIG"]], "market": [["SELL", "STRAWBERRY", 10], ["SELL", "WOOL", 4], ["SELL", "WHEAT", 7], ["BUY_SEED", "WHEAT", 4]]}, {"farmer": ["EAST"], "hands": [["WEST"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["PLANT", "WHEAT"], ["WEST"], ["SOUTH"], ["SOUTH"], ["WEST"], ["WEST"], ["PLANT", "WHEAT"]], "market": [["SELL", "WHEAT", 4]]}, {"farmer": ["WATER"], "hands": [["WEST"], ["HARVEST"], ["SOUTH"], ["WATER"], ["WATER"], ["WEST"], ["SOUTH"], ["DIG"], ["WEST"], ["HARVEST"], ["SOUTH"]], "market": [["SELL", "WHEAT", 4], ["BUY_SEED", "WHEAT", 2]]}, {"farmer": ["SOUTH"], "hands": [["WEST"], ["WEST"], ["WEST"], ["SOUTH"], ["SOUTH"], ["WEST"], ["SOUTH"], ["WEST"], ["WEST"], ["WEST"], ["SOUTH"]], "market": [["SELL", "WHEAT", 7]]}, {"farmer": ["PICKUP", "WHEAT", 6], "hands": [], "market": [["SELL", "WOOL", 12], ["SELL", "MILK", 12], ["SELL", "STRAWBERRY", 7], ["SELL", "FERTILIZER", 8], ["SELL", "CARROT", 3], ["SELL", "WHEAT", 11], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["WEST"], "hands": [["PICKUP", "WHEAT", 4], ["PICKUP", "WHEAT", 4], ["NORTH"], ["PICKUP", "WHEAT", 4]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["FEED"], "hands": [["FEED"], ["FEED"], ["NORTH"], ["HARVEST"], ["NORTH"], ["NORTH"], ["WEST"], ["EAST"], ["WEST"]], "market": [["HIRE"]]}, {"farmer": ["HARVEST"], "hands": [["CARE"], ["CARE"], ["HARVEST"], ["WEST"], ["EAST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["NORTH"], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 4]]}, {"farmer": ["SOUTH"], "hands": [["EAST"], ["COLLECT_FERTILIZER"], ["EAST"], ["WEST"], ["NORTH"], ["COLLECT_FERTILIZER"], ["SOUTH"], ["EAST"], ["COLLECT_FERTILIZER"], ["COLLECT_FERTILIZER"]], "market": []}, {"farmer": ["FEED"], "hands": [["FEED"], ["NORTH"], ["HARVEST"], ["WEST"], ["NORTH"], ["NORTH"], ["SOUTH"], ["NORTH"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["CARE"], "hands": [["CARE"], ["NORTH"], ["NORTH"], ["WATER"], ["WATER"], ["NORTH"], ["SOUTH"], ["WATER"], ["WEST"], ["NORTH"]], "market": [["BUY_PRODUCT", "WHEAT", 2]]}, {"farmer": ["WEST"], "hands": [["COLLECT_FERTILIZER"], ["NORTH"], ["HARVEST"], ["HARVEST"], ["NORTH"], ["WATER"], ["FERTILIZE"], ["HARVEST"], ["WATER"], ["NORTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["EAST"], ["FEED"], ["EAST"], ["NORTH"], ["WATER"], ["HARVEST"], ["WATER"], ["EAST"], ["HARVEST"], ["WATER"]], "market": []}, {"farmer": ["FEED"], "hands": [["EAST"], ["CARE"], ["NORTH"], ["NORTH"], ["HARVEST"], ["WEST"], ["HARVEST"], ["EAST"], ["NORTH"], ["HARVEST"]], "market": []}, {"farmer": ["CARE"], "hands": [["WATER"], ["NORTH"], ["WATER"], ["WATER"], ["EAST"], ["WEST"], ["WEST"], ["HARVEST"], ["WATER"], ["WEST"]], "market": []}, {"farmer": ["NORTH"], "hands": [["HARVEST"], ["WATER"], ["HARVEST"], ["HARVEST"], ["EAST"], ["WATER"], ["WATER"], ["SOUTH"], ["HARVEST"], ["WEST"]], "market": []}, {"farmer": ["WATER"], "hands": [["NORTH"], ["HARVEST"], ["EAST"], ["NORTH"], ["WATER"], ["HARVEST"], ["WEST"], ["HARVEST"], ["NORTH"], ["WEST"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["WEST"], ["HARVEST"], ["WATER"], ["EAST"], ["WEST"], ["SOUTH"], ["NORTH"], ["WATER"], ["SOUTH"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["WEST"], "hands": [["WATER"], ["WATER"], ["NORTH"], ["HARVEST"], ["HARVEST"], ["WATER"], ["WATER"], ["NORTH"], ["HARVEST"], ["WATER"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["WATER"], "hands": [["HARVEST"], ["EAST"], ["WATER"], ["WEST"], ["NORTH"], ["HARVEST"], ["HARVEST"], ["WATER"], ["SOUTH"], ["HARVEST"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["HARVEST"], "hands": [["SOUTH"], ["EAST"], ["HARVEST"], ["NORTH"], ["HARVEST"], ["SOUTH"], ["EAST"], ["HARVEST"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["SOUTH"], "hands": [["SOUTH"], ["EAST"], ["PASS"], ["WATER"], ["PASS"], ["SOUTH"], ["WATER"], ["PASS"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["SOUTH"], "hands": [["SOUTH"], ["NORTH"], ["PASS"], ["PASS"], ["PASS"], ["SOUTH"], ["HARVEST"], ["PASS"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["WEST"], ["WATER"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["EAST"], ["PASS"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["SOUTH"], "hands": [["SOUTH"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["WATER"], ["PASS"], ["SOUTH"], ["SOUTH"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["WEST"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["HARVEST"], ["PASS"], ["EAST"], ["SOUTH"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["SOUTH"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["EAST"], ["PASS"], ["SOUTH"], ["FERTILIZE"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["PASS"], ["WATER"], ["PASS"], ["FERTILIZE"], ["PASS"]], "market": [["SELL", "WHEAT", 1]]}, {"farmer": ["EAST"], "hands": [], "market": [["SELL", "WOOL", 8], ["SELL", "WHEAT", 66], ["SELL", "MILK", 6], ["SELL", "STRAWBERRY", 10], ["SELL", "FERTILIZER", 3], ["SELL", "CARROT", 7], ["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["HARVEST"], "hands": [["NORTH"], ["HARVEST"], ["EAST"], ["WEST"]], "market": [["HIRE"], ["HIRE"], ["HIRE"], ["HIRE"]]}, {"farmer": ["EAST"], "hands": [["NORTH"], ["WEST"], ["NORTH"], ["WEST"], ["NORTH"], ["SOUTH"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["HARVEST"], ["HARVEST"], ["NORTH"], ["HARVEST"], ["WEST"], ["SOUTH"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["WEST"], ["SOUTH"], ["EAST"], ["NORTH"], ["NORTH"], ["WEST"], ["WEST"], ["NORTH"]], "market": []}, {"farmer": ["EAST"], "hands": [["WATER"], ["SOUTH"], ["NORTH"], ["NORTH"], ["NORTH"], ["SOUTH"], ["NORTH"], ["NORTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["HARVEST"], ["SOUTH"], ["WATER"], ["NORTH"], ["NORTH"], ["WATER"], ["WATER"], ["WATER"]], "market": []}, {"farmer": ["WATER"], "hands": [["WEST"], ["HARVEST"], ["HARVEST"], ["WATER"], ["WATER"], ["HARVEST"], ["HARVEST"], ["HARVEST"]], "market": []}, {"farmer": ["HARVEST"], "hands": [["WEST"], ["NORTH"], ["NORTH"], ["HARVEST"], ["HARVEST"], ["WEST"], ["WEST"], ["EAST"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["WEST"], ["NORTH"], ["NORTH"], ["WEST"], ["PASS"], ["WEST"], ["SOUTH"], ["WATER"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["NORTH"], ["EAST"], ["WATER"], ["WEST"], ["PASS"], ["HARVEST"], ["SOUTH"], ["HARVEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["WATER"], ["NORTH"], ["HARVEST"], ["NORTH"], ["PASS"], ["WEST"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["SOUTH"], "hands": [["HARVEST"], ["DROP"], ["PASS"], ["WATER"], ["PASS"], ["SOUTH"], ["PASS"], ["PASS"]], "market": [["SELL", "WOOL", 8], ["SELL", "STRAWBERRY", 2]]}, {"farmer": ["PASS"], "hands": [["NORTH"], ["SOUTH"], ["PASS"], ["EAST"], ["PASS"], ["HARVEST"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["EAST"], ["SOUTH"], ["PASS"], ["SOUTH"], ["WEST"], ["NORTH"], ["PASS"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["SOUTH"], ["SOUTH"], ["SOUTH"], ["EAST"], ["SOUTH"], ["EAST"], ["NORTH"], ["PASS"]], "market": []}, {"farmer": ["PASS"], "hands": [["EAST"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["WEST"], ["SOUTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["SOUTH"], ["HARVEST"], ["WEST"], ["EAST"], ["EAST"], ["EAST"], ["EAST"], ["SOUTH"]], "market": []}, {"farmer": ["WEST"], "hands": [["EAST"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["EAST"], ["SOUTH"]], "market": []}, {"farmer": ["NORTH"], "hands": [["SOUTH"], ["NORTH"], ["WEST"], ["EAST"], ["EAST"], ["EAST"], ["SOUTH"], ["WEST"]], "market": []}, {"farmer": ["WEST"], "hands": [["EAST"], ["NORTH"], ["SOUTH"], ["SOUTH"], ["SOUTH"], ["NORTH"], ["EAST"], ["SOUTH"]], "market": []}, {"farmer": ["DROP"], "hands": [["SOUTH"], ["NORTH"], ["DROP"], ["DROP"], ["DROP"], ["DROP"], ["SOUTH"], ["DROP"]], "market": [["SELL", "MILK", 9], ["SELL", "STRAWBERRY", 4], ["SELL", "WHEAT", 17]]}, {"farmer": ["PASS"], "hands": [["DROP"], ["DROP"], ["PASS"], ["WEST"], ["PASS"], ["PASS"], ["DROP"], ["PASS"]], "market": [["SELL", "WHEAT", 9], ["SELL", "MILK", 3]]}]""")
_AGENT = AdaptiveTapeAgent(_TAPE)


def agent(obs):
    return _AGENT(obs)


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
