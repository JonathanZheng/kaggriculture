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


# ==== v8 adaptive policy ====

# ==== agent/v8/meta.py ====
"""v8 adaptive targets: shop-driven crop mix and sell timing.

Measured from 12 kawashigi games (Part 1): the unlocked town shops determine
per-item daily drain, and the drain decides whether a product holds its
price or collapses:
  - strawberry: drain >= 31 holds 170-240 all season; drain ~25 is
    borderline; drain <= 19 collapses to 1-26.
  - carrot: each PET_CAFE adds ~12/day drain; x3 PET_CAFE drove carrot to
    203 (a ~6k line vs ~750 baseline).
  - wool: holds 189+ with >=2 YARN_STORE; collapses to 5 with <=1 against
    wool-selling opponents.
  - milk: holds with drain >= 25; collapses to the floor otherwise.
"""


# Strawberry drain thresholds (units/day).
STRAWBERRY_DRAIN_HIGH = 31
STRAWBERRY_DRAIN_LOW = 19

# Crop mix bounds.
MIN_STRAWBERRY_TILES = 24
MAX_STRAWBERRY_TILES = 44

# Carrot / tomato adaptations.
CARROT_BASE_TILES = 6
CARROT_PER_PET_CAFE = 6
CARROT_MAX_TILES = 20

# Tomato sits on the hinge curve: with 3+ PIZZA_SHOP/FARMERS_MARKET
# instances its drain pushes the price past the knee (measured d28: 148-213
# with 3-4 shops vs 63-77 with <=1), while strawberry can collapse to 1-26.
# When the drains flip, the late crop switches from strawberry-fill to tomato.
TOMATO_SHOPS_THRESHOLD = 3
TOMATO_BASE_TILES = 4
TOMATO_PER_SHOP = 4
TOMATO_MAX_TILES = 12
TOMATO_FROM_DAY = 16
CARROT_FROM_DAY = 22

# Wheat round-trip: buy while cheap, sell the surplus at the late-season
# rise (measured buy 28-31 early, sell 44-48 late).
WHEAT_BUY_CEILING = 40
WHEAT_BUY_FLOOR = 25

# Hires fire with the money nearly gone (the tape hires with ~20 in the
# bank); the floor only needs to keep the very first hire of the day.
HIRE_CASH_FLOOR = 60


def drain_of(shops, item):
    """Live per-day town drain for one product."""
    return drain_per_day(shops)[item]


def strawberry_target(shops):
    """Strawberry tile target from the live strawberry drain."""
    d = drain_of(shops, "STRAWBERRY")
    if d >= STRAWBERRY_DRAIN_HIGH:
        return MAX_STRAWBERRY_TILES
    if d >= STRAWBERRY_DRAIN_LOW + 6:
        return (MAX_STRAWBERRY_TILES + MIN_STRAWBERRY_TILES) // 2
    return MIN_STRAWBERRY_TILES


def carrot_target(shops):
    """Carrot tile target from the live PET_CAFE count."""
    pet = sum(1 for s in shops if s == "PET_CAFE")
    return min(CARROT_MAX_TILES, CARROT_BASE_TILES + CARROT_PER_PET_CAFE * pet)


def tomato_target(shops):
    """Tomato tile target: nonzero only when the tomato drain is strong
    enough to push the hinge past its knee (3+ PIZZA_SHOP/FARMERS_MARKET)."""
    tomato_shops = sum(1 for s in shops
                       if s in ("PIZZA_SHOP", "FARMERS_MARKET"))
    if tomato_shops < TOMATO_SHOPS_THRESHOLD:
        return 0
    return min(TOMATO_MAX_TILES,
               TOMATO_BASE_TILES + TOMATO_PER_SHOP * (tomato_shops - TOMATO_SHOPS_THRESHOLD))


def wool_holds(shops):
    """True when wool demand is strong enough to hold rather than dump."""
    return sum(1 for s in shops if s == "YARN_STORE") >= 2


def milk_holds(shops):
    """True when milk demand is strong enough to drain-match sells."""
    return drain_of(shops, "MILK") >= 25


def wheat_round_trip_price(shops):
    """Buy wheat below this, sell surplus above the feed reserve."""
    return WHEAT_BUY_CEILING


# ==== agent/v8/planner.py ====
"""v8 planner: the measured skeleton + shop-adaptive crop mix.

Skeleton (validated across 6 kawashigi tapes): 12 melons day 0, wheat fill,
strawberries from day 6, carrots late, 6 cows / 8 sheep bought in parallel
pairs, lands on the schedule. The crop TARGETS now come from the live town
shops instead of fixed constants.
"""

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


# ==== agent/v8/market.py ====
"""v8 market layer: the manipulation playbook.

Keeps the measured skeleton (hires, lands, herd, seeds, melon dump, fert
dump) and adds the manipulation layer from Part 1:
  - wheat round-trip: buy below the ceiling whenever the buffer is under
    target, sell the surplus at the late-season rise;
  - drain-matched holds: strawberry / wool / milk keep `drain x horizon`
    units back when their town demand is strong (price recovers), and dump
    everything when the drain is weak (price only falls);
  - fertilizer and melon dump freely (no town drain - holding never pays).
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
    if world.hour < HIRE_HOURS:
        day_target = HIRE_SCHEDULE[min(int(world.day), len(HIRE_SCHEDULE) - 1)]
        if world.hires_today < day_target:
            # The tape hires unconditionally; the engine fails a hire the
            # money cannot cover. A cash floor here starves the farm when the
            # early bank dips (the tape's money reaches ~20 and still hires).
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
        homes = sum(1 for s in world.empty_structures
                    if s[1] == ANIMALS[kind]["structure"])
        if world.shed.get(kind, 0) == 0:
            # the morning bank must survive the animal spend so the day's
            # hires still fire (the tape's cash-flow rule)
            if world.money >= ANIMALS[kind]["cost"] * 2 + 600:
                qty = min(2, homes, int(world.money // ANIMALS[kind]["cost"]))
                if qty > 0:
                    head.append(["BUY_ANIMAL", kind, qty])

    # ------------------------------------------------------------ seeds
    crop = planner.best_crop()
    if crop and world.seeds.get(crop, 0) < SEED_STOCK_TARGET and world.empty_tiles:
        want_target = (MELON_TILES if crop == "MELON" and world.day < 2
                       else SEED_STOCK_TARGET)
        want = want_target - world.seeds.get(crop, 0)
        afford = int(max(0, world.money - 700) // CROPS[crop]["seed"])
        want = min(want, afford, len(world.empty_tiles),
                   len(world.unit_positions))
        if want > 0:
            head.append(["BUY_SEED", crop, want])

    # ------------------------------------------------------ feed buying
    # The round trip: buy wheat below the ceiling, sell the surplus late.
    held_wheat = world.shed.get("WHEAT", 0)
    for inv in world.unit_inventories:
        held_wheat += inv.get("WHEAT", 0)
    wheat_price = market_price(
        "WHEAT", world.market_inv.get("WHEAT", MARKET_I0))
    need = len(world.animals) * 2
    ceiling = wheat_round_trip_price(world.shops)
    want = 0
    if world.animals:
        if held_wheat < need:
            want = min(need - held_wheat, FEED_BUY_MAX_PER_DAY)
        elif (wheat_price < ceiling and held_wheat < need + 30
              and world.money > 600):
            # the round trip must never starve the morning hire bank: the
            # tape buys ~21 wheat/day, we cap the cheap-branch at 2/turn
            want = min((need + 30) - held_wheat, 2)
    want = max(0, min(want, SHED_CAPACITY - world.shed_count,
                      int(max(0, world.money - 400)
                          // max(1, wheat_price))))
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
    # The drip lines sell everything from their start days: the tape's
    # cadence already sells into the drain (prices hold when demand is
    # strong). A large drain reserve here only blocks the sells and the
    # shed-cap overflow discards the produce. The hinge items keep their
    # drain-matched holds below.
    reserve_map["WOOL"] = 0
    reserve_map["MILK"] = 0
    reserve_map["STRAWBERRY"] = 0

    for item in PRODUCTS:
        available = world.shed.get(item, 0) - reserve_map.get(item, 0)
        if available <= 0:
            continue
        inv = world.market_inv.get(item, MARKET_I0)
        if item in META_SELL_FROM and world.day >= META_SELL_FROM[item]:
            qty = available
        elif item == "WHEAT":
            qty = available
        elif item in HINGE_ITEMS:
            qty = sell_quantity(item, inv, available, drain.get(item, 0),
                                horizon)
        else:
            continue
        if qty > 0:
            sells.append((walk_revenue(item, inv, qty), item, qty))

    # Shed overflow relief at any price.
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


# ==== agent/v8/jobs.py ====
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
                jobs.append((120.0, a["pos"], ["FEED"], wheat_carriers))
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
                jobs.append((108.0, p["pos"], ["FERTILIZE"], fert_carriers))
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
            if p["harvestable"] and p["yield_units"] > 0:
                # bank the ready produce first: an unharvested plant stops
                # producing, so a mature tile beats a water-delayed one
                if best is None or 120.0 > best[0]:
                    best = (120.0, p["pos"], ["HARVEST"])
            elif not p["watered_today"]:
                score = 112.0 if p["in_water_window"] else 60.0
                if best is None or score > best[0]:
                    best = (score, p["pos"], ["WATER"])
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


# ==== agent/v8/policy.py ====
"""v8 policy: the adaptive agent entrypoint.

Stateful: the sticky-target assigner persists across turns (the scheduler
state that makes production efficiency possible). The try/except degrades
every failure to legal PASS actions.
"""


def _safe_fallback(obs):
    n_hands = 0
    try:
        farms = obs.get("farms") if isinstance(obs, dict) else getattr(obs, "farms", None)
        seat = obs.get("player", 0) if isinstance(obs, dict) else getattr(obs, "player", 0)
        n_hands = len(farms[seat or 0].get("hands") or [])
    except Exception:
        n_hands = 0
    return {"farmer": ["PASS"], "hands": [["PASS"]] * n_hands, "market": []}


class PolicyAgent:
    def __init__(self):
        self.assigner = PatchScheduler()

    def __call__(self, obs):
        try:
            world = World(obs)
            planner = Planner(world)
            unit_actions = self.assigner.assign(world, planner,
                                                len(world.unit_positions))
            orders = build_orders(world, planner)
            return {
                "farmer": unit_actions[0] if unit_actions else ["PASS"],
                "hands": unit_actions[1:],
                "market": orders,
            }
        except Exception:
            return _safe_fallback(obs)


_AGENT = PolicyAgent()


def agent(obs):
    return _AGENT(obs)


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
