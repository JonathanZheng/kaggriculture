# v7 Policy Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace our recorded-tape agent with a state-driven policy agent that scores crops and animals against live market prices, and sells each item at the rate the town drains it.

**Architecture:** Five focused modules under `agent/v7/` (constants, economy, world, planner, jobs, market) assembled by `agent/v7/policy.py`. A build script concatenates them into a single stdlib-only `agent/main.py` for submission, following the existing `build_v6_main.py` pattern. No recorded tape anywhere.

**Tech Stack:** Python 3.12, stdlib only in the agent modules, pytest 9.0.2 for tests, `kaggle-environments` 1.32.7 for the engine and for oracle tests.

## Global Constraints

- Agent modules (`agent/v7/*.py`) import **stdlib only**. No `kaggle_environments` import inside them; the submission is a single self-contained file.
- Target engine is **kaggle-environments 1.32.7**. Tests may import the engine as an oracle; the agent may not.
- The agent function must **never raise**. A raised exception forfeits the episode. Every entry point wraps in `try/except` and degrades to `PASS`.
- Board geometry: positions are `[x, y]`, tiles are indexed `tiles[y][x]`, and `y` grows downward. Moves are `NORTH (0,-1)`, `SOUTH (0,1)`, `EAST (1,0)`, `WEST (-1,0)`.
- Market orders are capped at **10 per turn**; extras are silently dropped.
- Shed capacity is **100** non-seed items; end-of-day overflow is **discarded**.
- `FEED` consumes wheat from the **acting unit's own inventory**, not the shed.
- `SELL` draws only from the **shed**.
- Commit messages use a bare conventional-commit type with **no scope**: `feat: ...`, `fix: ...`, `docs: ...`. Never `feat(v7): ...`.
- Spec: `docs/superpowers/specs/2026-08-15-v7-policy-agent-design.md`

## File Structure

| File | Responsibility |
| --- | --- |
| `agent/v7/__init__.py` | Empty package marker |
| `agent/v7/constants.py` | Engine tables transcribed for 1.32.7: `CROPS`, `ANIMALS`, `SHOPS`, `MARKET_PARAMS`, board and market constants |
| `agent/v7/economy.py` | Price function including `hinge`, town drain rates, revenue walks, hold value, sell quantity |
| `agent/v7/world.py` | Parse one observation into typed views of tiles, plants, animals, units, shed, market |
| `agent/v7/planner.py` | Score crops and animals at live prices; choose what to plant, buy, and build |
| `agent/v7/jobs.py` | Enumerate pending unit jobs; assign units to jobs by value over travel distance |
| `agent/v7/market.py` | Build the market order list |
| `agent/v7/policy.py` | `PolicyAgent` assembly and the `agent(obs)` entry point |
| `agent/build_v7_main.py` | Concatenate modules into `agent/candidate_v7.py`, `agent/main.py`, and `agent/opponents/ours_v7_main.py` |
| `tests/test_v7_*.py` | One test module per agent module, plus a full-game test |

---

### Task 1: Constants transcribed from the 1.32.7 engine

**Files:**
- Create: `agent/v7/__init__.py`
- Create: `agent/v7/constants.py`
- Test: `tests/test_v7_constants.py`

**Interfaces:**
- Consumes: nothing
- Produces: `CROPS`, `ANIMALS`, `PRODUCTS`, `SHOPS`, `TOWN_CENTER_PRODUCTS`, `MARKET_PARAMS`, `MARKET_I0=10000`, `PRICE_FLOOR=1`, `HINGE_GAIN=8.0`, `BOARD_SIZE=10`, `TURNS_PER_DAY=24`, `SHED_CAPACITY=100`, `MAX_ORDERS=10`, `LAND_COSTS=(1000,2000,4000)`, `SEASON_DAYS=30`, `FARMER_MOVES`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_v7_constants.py
"""Our transcribed engine tables must match the installed engine exactly."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from kaggle_environments.envs.kaggriculture import kaggriculture as eng

from agent.v7 import constants as c


def test_crops_match_engine():
    assert c.CROPS == eng.CROPS


def test_animals_match_engine():
    assert c.ANIMALS == eng.ANIMALS


def test_products_match_engine():
    assert c.PRODUCTS == eng.PRODUCTS


def test_shops_match_engine():
    assert c.SHOPS == eng.SHOPS


def test_town_center_products_match_engine():
    assert c.TOWN_CENTER_PRODUCTS == eng.TOWN_CENTER_PRODUCTS


def test_market_params_match_engine():
    assert c.MARKET_PARAMS == eng.MARKET_PARAMS


def test_scalars_match_engine():
    assert c.MARKET_I0 == eng.MARKET_I0
    assert c.PRICE_FLOOR == eng.PRICE_FLOOR
    assert c.HINGE_GAIN == eng.HINGE_GAIN
    assert c.FARMER_MOVES == eng.FARMER_MOVES


def test_carrot_uses_hinge():
    """The 1.32.7 rebalance is the whole premise of this agent."""
    for item in ("CARROT", "TOMATO", "EGG"):
        assert c.MARKET_PARAMS[item]["below_func"] == "hinge"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_constants.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'agent.v7'`

- [ ] **Step 3: Write the implementation**

```python
# agent/v7/__init__.py
```

(empty file)

```python
# agent/v7/constants.py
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_v7_constants.py -v`
Expected: 8 passed

- [ ] **Step 5: Commit**

```bash
git add agent/v7/__init__.py agent/v7/constants.py tests/test_v7_constants.py
git commit -m "feat: engine constants for 1.32.7 with oracle test"
```

---

### Task 2: Price function including the hinge curve

**Files:**
- Create: `agent/v7/economy.py`
- Test: `tests/test_v7_economy.py`

**Interfaces:**
- Consumes: `agent.v7.constants` (all tables)
- Produces:
  - `shape(func: str, x: float, T: float | None = None) -> float`
  - `market_price(item: str, inventory: int) -> int`
  - `depth(inventory: int) -> int` returning `MARKET_I0 - inventory`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_v7_economy.py
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import pytest
from kaggle_environments.envs.kaggriculture import kaggriculture as eng

from agent.v7 import constants as c
from agent.v7 import economy


@pytest.mark.parametrize("item", list(c.MARKET_PARAMS))
def test_price_matches_engine_across_the_curve(item):
    """Both sides of equilibrium, across the hinge knee, out to the floor."""
    offsets = list(range(-2000, 2001, 7))
    for off in offsets:
        inv = c.MARKET_I0 + off
        assert economy.market_price(item, inv) == eng.market_price(item, inv), (
            f"{item} at inventory {inv}")


def test_hinge_knee_is_exact():
    """f(T) == 1 by construction, so price at depth T is base * (1 + target)."""
    assert economy.shape("hinge", 450, 450) == pytest.approx(1.0)
    assert economy.market_price("CARROT", c.MARKET_I0 - 450) == 70


def test_hinge_runs_away_past_the_knee():
    """The premise of the whole agent: carrot at 2x T is worth far above base."""
    assert economy.market_price("CARROT", c.MARKET_I0 - 900) == 385


def test_price_floor():
    assert economy.market_price("MELON", c.MARKET_I0 + 5000) == 1


def test_depth():
    assert economy.depth(9_700) == 300
    assert economy.depth(10_200) == -200
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_economy.py -v`
Expected: FAIL with `ImportError: cannot import name 'economy'`

- [ ] **Step 3: Write the implementation**

```python
# agent/v7/economy.py
"""Market model for Kaggriculture 1.32.7.

Everything here is a pure function of observable market state. The price
function is a transcription of the engine's, including the `hinge` shape
introduced in 1.32.7 for carrot, tomato and egg.
"""
import math

from .constants import (HINGE_GAIN, MARKET_I0, MARKET_PARAMS, PRICE_FLOOR)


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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_v7_economy.py -v`
Expected: 13 passed

- [ ] **Step 5: Commit**

```bash
git add agent/v7/economy.py tests/test_v7_economy.py
git commit -m "feat: 1.32.7 price function with hinge, verified against engine"
```

---

### Task 3: Drain rates, revenue walks, and the sell rule

**Files:**
- Modify: `agent/v7/economy.py`
- Test: `tests/test_v7_economy.py`

**Interfaces:**
- Consumes: `market_price`, `depth` from Task 2
- Produces:
  - `drain_per_day(unlocked_shops: list[str]) -> dict[str, int]`
  - `walk_revenue(item: str, inventory: int, qty: int) -> int`
  - `hold_value(item: str, inventory: int, drain_day: int, horizon_days: float) -> int`
  - `sell_quantity(item, inventory, available, drain_day, horizon_days) -> int`

**Sell rule.** Sell the scarcity the town has already dug, but never more of it
than the town will restore over `horizon_days`. Keep `drain_day * horizon_days`
units of depth in reserve and sell whatever depth exists above that:

```
keep     = drain_day * horizon_days
sellable = max(0, depth(inventory) - keep)
qty      = min(available, sellable)
```

`horizon_days` is the single tunable of the sell policy. It starts at `3.0` and
callers clamp it to the days remaining in the season, which collapses the policy
into liquidation at the end of the game with no separate branch.

Two exceptions:
- `horizon_days <= 0` (season over): sell everything.
- `drain_day <= 0`: nothing consumes this item, so holding can never improve the
  price and there is no scarcity to preserve. Sell everything. In practice this is
  fertilizer alone, since the town center consumes every other product. The
  quantity we want to keep back for fertilizing is withheld by the caller's
  reserve, not by this rule.

A "sell while the current quote beats the future quote" rule does NOT work, and
was this plan's first attempt: in a draining market the future quote is always
higher, so it sells nothing until the horizon collapses at season end. Preserving
a depth reserve is what makes the policy trade continuously while holding the
price near its scarcity peak.

- [ ] **Step 1: Write the failing test**

```python
# append to tests/test_v7_economy.py

def test_drain_per_day_counts_shop_multiplier_and_town_center():
    """A single-product shop consumes double, and shops tick 6 times a day.
    The town center adds one of every product except fertilizer, once a day."""
    d = economy.drain_per_day(["PET_CAFE"])
    assert d["CARROT"] == 2 * 6 + 1
    assert d["WHEAT"] == 1
    assert d["FERTILIZER"] == 0


def test_drain_per_day_stacks_repeated_shops():
    """Shops are drawn with replacement, so demand for one item can multiply."""
    d = economy.drain_per_day(["PET_CAFE", "PET_CAFE", "FARMERS_MARKET"])
    assert d["CARROT"] == (2 * 6) + (2 * 6) + 6 + 1


def test_drain_per_day_empty_town():
    d = economy.drain_per_day([])
    assert d["CARROT"] == 1
    assert d["FERTILIZER"] == 0


def test_walk_revenue_matches_unit_by_unit_prices():
    inv = c.MARKET_I0 - 600
    expected = sum(economy.market_price("CARROT", inv + k) for k in range(50))
    assert economy.walk_revenue("CARROT", inv, 50) == expected


def test_walk_revenue_zero_qty():
    assert economy.walk_revenue("CARROT", c.MARKET_I0, 0) == 0


def test_hold_value_rises_with_horizon_when_market_drains():
    inv = c.MARKET_I0 - 400
    near = economy.hold_value("CARROT", inv, drain_day=19, horizon_days=1)
    far = economy.hold_value("CARROT", inv, drain_day=19, horizon_days=5)
    assert far > near


def test_sell_quantity_holds_a_shallow_draining_market():
    """Carrot barely below equilibrium: waiting is worth more than selling."""
    inv = c.MARKET_I0 - 20
    assert economy.sell_quantity("CARROT", inv, available=50,
                                 drain_day=19, horizon_days=3) == 0


def test_sell_quantity_sells_everything_into_a_deep_market():
    """900 units of depth dwarfs the 57 the town restores, so all 200 go."""
    inv = c.MARKET_I0 - 900
    q = economy.sell_quantity("CARROT", inv, available=200,
                              drain_day=19, horizon_days=3)
    assert q == 200


def test_sell_quantity_keeps_back_the_depth_the_town_will_restore():
    """Depth 100, town restores 19*3=57, so only the 43 above that are sold."""
    inv = c.MARKET_I0 - 100
    q = economy.sell_quantity("CARROT", inv, available=200,
                              drain_day=19, horizon_days=3)
    assert q == 43


def test_sell_quantity_never_exceeds_available():
    inv = c.MARKET_I0 - 3000
    assert economy.sell_quantity("CARROT", inv, available=7,
                                 drain_day=19, horizon_days=3) == 7


def test_sell_quantity_liquidates_at_zero_horizon():
    """Horizon collapses to zero at end of season, so everything goes."""
    inv = c.MARKET_I0 - 20
    assert economy.sell_quantity("CARROT", inv, available=40,
                                 drain_day=19, horizon_days=0) == 40


def test_sell_quantity_with_no_drain_sells_everything():
    """Fertilizer has no town demand, so depth never comes back. Take it now."""
    inv = c.MARKET_I0
    q = economy.sell_quantity("FERTILIZER", inv, available=600,
                              drain_day=0, horizon_days=3)
    assert q == 600
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_economy.py -v`
Expected: FAIL with `AttributeError: module 'agent.v7.economy' has no attribute 'drain_per_day'`

- [ ] **Step 3: Write the implementation**

```python
# append to agent/v7/economy.py

from .constants import (SHOP_SELL_INTERVAL, SHOPS, TOWN_CENTER_PRODUCTS,
                        TURNS_PER_DAY, PRODUCTS)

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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_v7_economy.py -v`
Expected: 26 passed

- [ ] **Step 5: Commit**

```bash
git add agent/v7/economy.py tests/test_v7_economy.py
git commit -m "feat: town drain rates and drain-matched sell rule"
```

---

### Task 4: World, the observation parser

**Files:**
- Create: `agent/v7/world.py`
- Create: `tests/__init__.py` (empty; later test modules import `make_obs` from `tests.test_v7_world`)
- Test: `tests/test_v7_world.py`

**Interfaces:**
- Consumes: `agent.v7.constants`
- Produces: `class World` with attributes `seat`, `step`, `day`, `hour`, `days_remaining`, `money`, `hires_today`, `shed`, `shed_count`, `seeds`, `market_inv`, `shops`, `unlocked_quadrants`, `unit_positions` (index 0 is the farmer), `unit_inventories`, `plants`, `animals`, `empty_tiles`, `weeds`, `empty_structures`, `shed_access`; and methods `tile(pos)`, `is_shed_adjacent(pos)`, `distance(a, b)`, `step_toward(src, dst)`.
  `plants` entries are dicts with keys `pos`, `crop`, `yield_units`, `watered_today`, `fertilized_until_day`, `planted_day`, `age_days`, `harvestable`, `in_water_window`.
  `animals` entries are dicts with keys `pos`, `animal`, `product`, `fed_today`, `cared_today`, `yield_units`, `fertilizer_available`, `pending_care_bonus`.
  `empty_structures` entries are `(pos, kind)` for a `COOP` or `PASTURE` with no animal.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_v7_world.py
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.world import World


def make_obs(tiles_overrides=None, **kw):
    """Minimal well-formed observation for seat 0."""
    size = c.BOARD_SIZE
    tiles = [[None] * size for _ in range(size)]
    for y in range(size):
        for x in range(size):
            if x >= size // 2 or y >= size // 2:
                tiles[y][x] = "LOCKED"
    for pos, tile in (tiles_overrides or {}).items():
        x, y = pos
        tiles[y][x] = tile
    farm = {
        "farmer": kw.get("farmer", [4, 4]),
        "hands": kw.get("hands", []),
        "hires_today": kw.get("hires_today", 0),
        "money": kw.get("money", 3000.0),
        "tiles": tiles,
        "unlocked_quadrants": kw.get("quadrants", ["NW"]),
    }
    other = dict(farm, tiles=[[None] * size for _ in range(size)])
    return {
        "day": kw.get("day", 1),
        "hour": kw.get("hour", 0),
        "step": kw.get("step", 0),
        "player": 0,
        "farms": [farm, other],
        "market": {"inventory": kw.get("inventory", {i: 10000 for i in c.PRODUCTS}),
                   "prices": {}},
        "private": {"inventories": kw.get("inventories", [{}]),
                    "seeds": kw.get("seeds", {k: 0 for k in c.CROPS}),
                    "shed": kw.get("shed", {})},
        "town": {"unlocked_shops": kw.get("shops", [])},
    }


def test_parses_scalars():
    w = World(make_obs(day=5, hour=3, step=99, money=1234.0))
    assert (w.seat, w.day, w.hour, w.step, w.money) == (0, 5, 3, 99, 1234.0)
    assert w.days_remaining == c.SEASON_DAYS - 5


def test_unit_positions_put_farmer_first():
    w = World(make_obs(farmer=[4, 4], hands=[[1, 2], [3, 3]]))
    assert w.unit_positions == [[4, 4], [1, 2], [3, 3]]


def test_parses_a_plant_with_derived_fields():
    tile = {"kind": "PLANT", "crop": "CARROT", "planted_day": 3,
            "watered_today": False, "consecutive_unwatered": 0,
            "yield_units": 1, "max_lifespan_step": 168,
            "fertilized_until_day": -1}
    w = World(make_obs({(2, 2): tile}, day=5))
    assert len(w.plants) == 1
    p = w.plants[0]
    assert p["pos"] == [2, 2]
    assert p["crop"] == "CARROT"
    assert p["age_days"] == 2
    # carrot first_yield_day is 2, so at age 2 it is harvestable
    assert p["harvestable"] is True
    # carrot window is ceil(3/2)=2 through 3, so age 2 is in the window
    assert p["in_water_window"] is True


def test_plant_outside_water_window():
    tile = {"kind": "PLANT", "crop": "CARROT", "planted_day": 0,
            "watered_today": False, "consecutive_unwatered": 0,
            "yield_units": 1, "max_lifespan_step": 96,
            "fertilized_until_day": -1}
    w = World(make_obs({(2, 2): tile}, day=5))
    assert w.plants[0]["in_water_window"] is False


def test_parses_an_animal():
    tile = {"kind": "PASTURE", "animal": "COW", "placed_day": 2,
            "yield_units": 3, "consecutive_unfed": 0, "fed_today": True,
            "cared_today": False, "fertilizer_available": True,
            "pending_care_bonus": 1}
    w = World(make_obs({(1, 1): tile}))
    assert len(w.animals) == 1
    a = w.animals[0]
    assert a["animal"] == "COW"
    assert a["product"] == "MILK"
    assert a["fertilizer_available"] is True


def test_empty_structure_is_not_an_animal():
    w = World(make_obs({(1, 1): {"kind": "COOP"}}))
    assert w.animals == []
    assert w.empty_structures == [([1, 1], "COOP")]


def test_empty_tiles_exclude_locked_and_occupied():
    w = World(make_obs({(1, 1): {"kind": "WEED"}}))
    assert [1, 1] not in w.empty_tiles
    assert [5, 5] not in w.empty_tiles      # locked quadrant
    assert [0, 0] in w.empty_tiles
    assert w.weeds == [[1, 1]]


def test_shed_access_and_adjacency():
    w = World(make_obs())
    assert sorted(w.shed_access) == [[4, 4], [4, 5], [5, 4], [5, 5]]
    assert w.is_shed_adjacent([4, 4]) is True
    assert w.is_shed_adjacent([0, 0]) is False


def test_shed_count_ignores_seeds():
    w = World(make_obs(shed={"WHEAT": 10, "MILK": 5}, seeds={"WHEAT": 99}))
    assert w.shed_count == 15


def test_step_toward_uses_engine_directions():
    w = World(make_obs())
    assert w.step_toward([4, 4], [4, 0]) == "NORTH"
    assert w.step_toward([4, 4], [4, 9]) == "SOUTH"
    assert w.step_toward([4, 4], [9, 4]) == "EAST"
    assert w.step_toward([4, 4], [0, 4]) == "WEST"
    assert w.step_toward([4, 4], [4, 4]) is None


def test_distance_is_manhattan():
    w = World(make_obs())
    assert w.distance([0, 0], [3, 4]) == 7
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_world.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'agent.v7.world'`

- [ ] **Step 3: Write the implementation**

```python
# agent/v7/world.py
"""Typed views over one Kaggriculture observation.

Nothing here decides anything. It exists so the planner, job board and market
never touch raw observation dicts, and so their tests can be written against a
small synthetic observation.
"""
from .constants import ANIMALS, BOARD_SIZE, CROPS, PRODUCTS, SEASON_DAYS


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
        self.day = _get(obs, "day", 1) or 1
        self.hour = _get(obs, "hour", 0) or 0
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_v7_world.py -v`
Expected: 12 passed

- [ ] **Step 5: Commit**

```bash
touch tests/__init__.py
git add agent/v7/world.py tests/__init__.py tests/test_v7_world.py
git commit -m "feat: observation parser with derived plant and animal views"
```

---

### Task 5: Planner, value-driven allocation

**Files:**
- Create: `agent/v7/planner.py`
- Test: `tests/test_v7_planner.py`

**Interfaces:**
- Consumes: `World` (Task 4), `economy.market_price`, `economy.drain_per_day`, `economy.depth` (Tasks 2 and 3)
- Produces: `class Planner(world)` with
  - `drain: dict[str, int]`
  - `crop_score(crop: str) -> float` dollars per tile per day
  - `animal_score(kind: str) -> float` dollars per animal per day
  - `best_crop() -> str | None`
  - `best_animal() -> str | None`
  - `wheat_reserve() -> int` wheat to keep for feeding
  - `wanted_structure() -> str | None` `"COOP"`, `"PASTURE"` or `None`
  - `want_land() -> bool`

**Scoring.** A crop is worth its yield rate times the price its units will fetch
when they reach market, minus its seed cost amortised over the cycle. The price
lookup uses the depth expected at harvest: current depth, plus the drain over the
lead time, minus what we already have in the pipeline for that item. Pricing our
own pipeline is what stops the planner piling into a market it is about to flood.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_v7_planner.py
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.planner import Planner
from agent.v7.world import World
from tests.test_v7_world import make_obs


def planner(**kw):
    return Planner(World(make_obs(**kw)))


def test_drain_comes_from_observed_shops():
    p = planner(shops=["PET_CAFE"])
    assert p.drain["CARROT"] == 13


def test_carrot_outscores_strawberry_when_pet_cafes_dug_a_hole():
    """The 1.32.7 premise: a deep carrot market beats the meta's strawberry."""
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["CARROT"] = 10000 - 900
    p = planner(shops=["PET_CAFE", "PET_CAFE"], inventory=inv, day=10)
    assert p.crop_score("CARROT") > p.crop_score("STRAWBERRY")
    assert p.best_crop() == "CARROT"


def test_carrot_is_not_chosen_when_nobody_eats_carrots():
    """No pet cafe and no farmers market means carrot never gets deep."""
    p = planner(shops=["YARN_STORE", "SMOOTHIE_SHOP"], day=10)
    assert p.best_crop() != "CARROT"


def test_melon_never_wins():
    """Measured net contribution in the live meta is about zero."""
    p = planner(shops=["PET_CAFE", "PIZZA_SHOP", "BAKERY"], day=10)
    assert p.best_crop() != "MELON"


def test_pipeline_suppresses_a_crop_we_already_flooded():
    """Holding 400 carrots should price the next carrot tile down."""
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["CARROT"] = 10000 - 900
    bare = planner(shops=["PET_CAFE"], inventory=inv, day=10)
    loaded = planner(shops=["PET_CAFE"], inventory=inv, day=10,
                     shed={"CARROT": 400})
    assert loaded.crop_score("CARROT") < bare.crop_score("CARROT")


def test_goose_beats_sheep():
    """Goose produces daily at 300 dollars; sheep every third day at 500."""
    p = planner(shops=["BAKERY", "BRUNCH_SPOT"], day=8)
    assert p.animal_score("GOOSE") > p.animal_score("SHEEP")


def test_no_crop_scores_when_the_season_is_over():
    """A crop that cannot reach harvest before the season ends is worthless."""
    p = planner(shops=["PET_CAFE"], day=29)
    assert p.crop_score("STRAWBERRY") <= 0


def test_wheat_reserve_covers_every_animal_for_the_rest_of_the_season():
    tiles = {(1, 1): {"kind": "PASTURE", "animal": "COW", "placed_day": 1,
                      "yield_units": 0, "consecutive_unfed": 0,
                      "fed_today": False, "cared_today": False,
                      "fertilizer_available": False, "pending_care_bonus": 0}}
    w = World(make_obs(tiles, day=28))
    p = Planner(w)
    assert p.wheat_reserve() == 2      # 1 animal, 2 days left


def test_wanted_structure_follows_best_animal():
    p = planner(shops=["BAKERY", "BRUNCH_SPOT"], day=8, money=5000)
    assert p.wanted_structure() in ("COOP", "PASTURE")


def test_no_land_purchase_without_money():
    p = planner(money=100)
    assert p.want_land() is False
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_planner.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'agent.v7.planner'`

- [ ] **Step 3: Write the implementation**

```python
# agent/v7/planner.py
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
ANIMAL_CASH_BUFFER = 800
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_v7_planner.py -v`
Expected: 10 passed

- [ ] **Step 5: Commit**

```bash
git add agent/v7/planner.py tests/test_v7_planner.py
git commit -m "feat: value-driven crop and animal scoring against live prices"
```

---

### Task 6: Job board and scheduler

**Files:**
- Create: `agent/v7/jobs.py`
- Test: `tests/test_v7_jobs.py`

**Interfaces:**
- Consumes: `World` (Task 4), `Planner` (Task 5), `economy.market_price` (Task 2)
- Produces:
  - `Job = namedtuple("Job", "value pos action units")` where `action` is the action list, for example `["WATER"]` or `["PLANT", "CARROT"]`, and `units` is `None` (any unit may take it) or a `frozenset` of unit indices that may
  - `build_jobs(world, planner) -> list[Job]`
  - `assign(world, jobs) -> list[list[str]]` one action list per unit, index 0 is the farmer

**Assignment.** Every (job, unit) pair is scored `value / (1 + distance)` and taken
greedily. A unit standing on its job's tile performs the action; otherwise it
steps toward it. Unassigned units `PASS`. Assignment is recomputed each turn and
holds no state, which keeps it deterministic and free of stale-target bugs.

**Why `units` exists.** `FEED` consumes wheat from the acting unit's own
inventory and `PLACE` moves the acting unit's own produce, so those two jobs are
legal only for the units actually carrying the goods. Without the constraint the
scheduler hands `FEED` to whichever unit is nearest, the engine silently no-ops,
and the animal starves while the agent believes it fed it. Every other job is
unconstrained and passes `units=None`.

**Job values.** These are the starting heuristics and the first thing to sweep
after ladder feedback:

| Job | Value | Condition |
| --- | --- | --- |
| `FEED` | 100 | animal not fed, acting unit carries wheat |
| `PLACE <animal>` | 98 | unit carries an animal, empty matching structure exists |
| `PICKUP <animal>` | 97 | animal sits in the shed, empty matching structure exists |
| `PICKUP WHEAT` | 95 | animals still unfed, unit carries no wheat, shed has wheat |
| `CARE` | 90 | animal fed and not cared |
| `BUILD_COOP` / `BUILD_PASTURE` | 85 | planner wants one, tile empty |
| `HARVEST` animal | 80 + 6 per unit | animal has yield |
| `WATER` in window | 70 | plant unwatered and its water adds yield |
| `HARVEST` plant | 60 + 4 per unit | plant harvestable |
| `PLANT` | 55 | tile empty, seed held, planner picked the crop |
| `FERTILIZE` | 50 | unit holds fertilizer, plant in window, not already fertilized |
| `COLLECT_FERTILIZER` | 40 | available and fertilizer price above 10 |
| `PLACE <produce>` at shed | 30 | unit holds produce, shed has room |
| `WATER` other | 25 | plant unwatered outside its window |
| `DIG` | 20 | tile is a weed |

- [ ] **Step 1: Write the failing test**

```python
# tests/test_v7_jobs.py
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.jobs import assign, build_jobs
from agent.v7.planner import Planner
from agent.v7.world import World
from tests.test_v7_world import make_obs


def animal_tile(fed=False, cared=False, yield_units=0, fert=False):
    return {"kind": "PASTURE", "animal": "COW", "placed_day": 1,
            "yield_units": yield_units, "consecutive_unfed": 0,
            "fed_today": fed, "cared_today": cared,
            "fertilizer_available": fert, "pending_care_bonus": 0}


def plant_tile(crop="CARROT", planted_day=3, watered=False, yield_units=1):
    return {"kind": "PLANT", "crop": crop, "planted_day": planted_day,
            "watered_today": watered, "consecutive_unwatered": 0,
            "yield_units": yield_units, "max_lifespan_step": 500,
            "fertilized_until_day": -1}


def jobs_for(tiles=None, **kw):
    w = World(make_obs(tiles, **kw))
    return build_jobs(w, Planner(w)), w


def test_hungry_animal_produces_a_feed_job_for_a_unit_carrying_wheat():
    js, _ = jobs_for({(1, 1): animal_tile()}, inventories=[{"WHEAT": 3}])
    assert any(j.action == ["FEED"] and j.pos == [1, 1] for j in js)


def test_no_feed_job_without_wheat_in_hand():
    js, _ = jobs_for({(1, 1): animal_tile()}, inventories=[{}], shed={"WHEAT": 9})
    assert not any(j.action == ["FEED"] for j in js)
    assert any(j.action[0] == "PICKUP" for j in js)


def test_fed_animal_produces_a_care_job():
    js, _ = jobs_for({(1, 1): animal_tile(fed=True)}, inventories=[{"WHEAT": 1}])
    assert any(j.action == ["CARE"] and j.pos == [1, 1] for j in js)


def test_animal_with_yield_produces_a_harvest_job():
    js, _ = jobs_for({(1, 1): animal_tile(fed=True, cared=True, yield_units=4)})
    assert any(j.action == ["HARVEST"] and j.pos == [1, 1] for j in js)


def test_unwatered_plant_in_window_outranks_one_outside_it():
    js, _ = jobs_for({(1, 1): plant_tile(planted_day=3),
                      (2, 2): plant_tile(planted_day=0)}, day=5)
    in_window = [j for j in js if j.action == ["WATER"] and j.pos == [1, 1]]
    outside = [j for j in js if j.action == ["WATER"] and j.pos == [2, 2]]
    assert in_window and outside
    assert in_window[0].value > outside[0].value


def test_watered_plant_produces_no_water_job():
    js, _ = jobs_for({(1, 1): plant_tile(watered=True)}, day=5)
    assert not any(j.action == ["WATER"] for j in js)


def test_weed_produces_a_dig_job():
    js, _ = jobs_for({(1, 1): {"kind": "WEED"}})
    assert any(j.action == ["DIG"] and j.pos == [1, 1] for j in js)


def test_plant_job_appears_only_when_a_seed_is_held():
    js, _ = jobs_for(seeds={"CARROT": 2, "WHEAT": 0, "TOMATO": 0,
                            "STRAWBERRY": 0, "MELON": 0},
                     shops=["PET_CAFE"], day=8)
    assert any(j.action[0] == "PLANT" for j in js)


def test_collect_fertilizer_job_when_price_is_worth_it():
    js, _ = jobs_for({(1, 1): animal_tile(fed=True, cared=True, fert=True)})
    assert any(j.action == ["COLLECT_FERTILIZER"] for j in js)


def test_no_collect_fertilizer_when_market_is_at_the_floor():
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["FERTILIZER"] = 10000 + 3000
    js, _ = jobs_for({(1, 1): animal_tile(fed=True, cared=True, fert=True)},
                     inventory=inv)
    assert not any(j.action == ["COLLECT_FERTILIZER"] for j in js)


def test_unit_on_the_job_tile_performs_the_action():
    js, w = jobs_for({(4, 4): plant_tile()}, farmer=[4, 4], day=5)
    actions = assign(w, js)
    assert actions[0] == ["WATER"]


def test_unit_away_from_the_job_tile_steps_toward_it():
    js, w = jobs_for({(0, 0): plant_tile()}, farmer=[4, 4], day=5)
    actions = assign(w, js)
    assert actions[0] in (["NORTH"], ["WEST"])


def test_every_unit_gets_exactly_one_action():
    js, w = jobs_for({(0, 0): plant_tile()}, farmer=[4, 4],
                     hands=[[1, 1], [2, 2]], day=5)
    actions = assign(w, js)
    assert len(actions) == 3
    assert all(isinstance(a, list) and a for a in actions)


def test_units_with_no_job_pass():
    js, w = jobs_for(farmer=[4, 4], hands=[[1, 1]])
    actions = assign(w, js)
    assert actions[1] == ["PASS"]


def test_two_units_do_not_take_the_same_job():
    js, w = jobs_for({(0, 0): plant_tile(), (0, 1): plant_tile()},
                     farmer=[0, 0], hands=[[0, 1]], day=5)
    actions = assign(w, js)
    assert actions[0] == ["WATER"] and actions[1] == ["WATER"]


def test_feed_job_is_offered_only_to_the_unit_carrying_wheat():
    """Assigning FEED to an empty-handed unit silently no-ops in the engine."""
    js, w = jobs_for({(1, 1): animal_tile()}, farmer=[9, 9],
                     hands=[[1, 1]], inventories=[{}, {"WHEAT": 2}])
    feed = [j for j in js if j.action == ["FEED"]]
    assert feed and feed[0].units == frozenset([1])
    actions = assign(w, js)
    assert actions[1] == ["FEED"]


def test_animal_in_the_shed_gets_picked_up():
    js, _ = jobs_for({(1, 1): {"kind": "PASTURE"}}, shed={"COW": 1})
    assert any(j.action == ["PICKUP", "COW", 1] for j in js)


def test_carried_animal_gets_placed_on_its_structure():
    js, _ = jobs_for({(1, 1): {"kind": "PASTURE"}}, inventories=[{"COW": 1}])
    place = [j for j in js if j.action == ["PLACE", "COW", 1]]
    assert place and place[0].pos == [1, 1]


def test_place_carries_the_item_name():
    """Bare ["PLACE"] is rejected by the engine for want of an item argument."""
    js, _ = jobs_for(inventories=[{"MILK": 4}])
    place = [j for j in js if j.action[0] == "PLACE"]
    assert place and place[0].action == ["PLACE", "MILK", 4]
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_jobs.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'agent.v7.jobs'`

- [ ] **Step 3: Write the implementation**

```python
# agent/v7/jobs.py
"""Enumerate the work available this turn and hand it to the units.

Assignment is recomputed from scratch every turn and holds no state, so there
are no stale targets to go wrong. Units are matched to jobs greedily by value
over travel distance.
"""
from collections import namedtuple

from .constants import ANIMALS, MARKET_I0, SHED_CAPACITY
from .economy import market_price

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
                jobs.append(Job(40.0, a["pos"], ["COLLECT_FERTILIZER"], None))

    # One pickup job per unfed animal, so enough carriers get loaded.
    if unfed and world.shed.get("WHEAT", 0) > 0:
        empty_handed = frozenset(i for i in range(len(world.unit_positions))
                                 if i not in wheat_carriers)
        if empty_handed:
            for pos in world.shed_access:
                jobs.append(Job(95.0, pos, ["PICKUP", "WHEAT", WHEAT_CARRY],
                                empty_handed))

    for p in world.plants:
        if not p["watered_today"]:
            jobs.append(Job(70.0 if p["in_water_window"] else 25.0,
                            p["pos"], ["WATER"], None))
        if p["harvestable"]:
            jobs.append(Job(60.0 + 4.0 * p["yield_units"], p["pos"],
                            ["HARVEST"], None))
        if (fert_carriers and p["in_water_window"]
                and p["fertilized_until_day"] < world.day):
            jobs.append(Job(50.0, p["pos"], ["FERTILIZE"], fert_carriers))

    structure = planner.wanted_structure()
    crop = planner.best_crop()
    plantable = crop if crop and world.seeds.get(crop, 0) > 0 else None
    for pos in world.empty_tiles:
        if structure:
            jobs.append(Job(85.0, pos, ["BUILD_COOP" if structure == "COOP"
                                        else "BUILD_PASTURE"], None))
            structure = None                  # one structure at a time
        elif plantable:
            jobs.append(Job(55.0, pos, ["PLANT", plantable], None))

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

    # Produce reaches the shed at end of day anyway; running it in early is
    # only worth doing so it can be sold today.
    if world.shed_count < SHED_CAPACITY:
        for idx, inv in enumerate(world.unit_inventories):
            if idx >= len(world.unit_positions):
                break
            for item, qty in inv.items():
                if item == "WHEAT" or qty <= 0 or item in ANIMALS:
                    continue
                for pos in world.shed_access:
                    jobs.append(Job(30.0, pos, ["PLACE", item, qty],
                                    frozenset([idx])))

    return jobs


def assign(world, jobs):
    """One action list per unit, index 0 is the farmer."""
    n_units = len(world.unit_positions)
    actions = [None] * n_units
    if not jobs:
        return [["PASS"] for _ in range(n_units)]

    pairs = []
    for j_idx, job in enumerate(jobs):
        for u_idx, pos in enumerate(world.unit_positions):
            if job.units is not None and u_idx not in job.units:
                continue
            dist = world.distance(pos, job.pos)
            pairs.append((job.value / (1.0 + dist), u_idx, j_idx))
    pairs.sort(key=lambda t: (-t[0], t[1], t[2]))

    taken_units = set()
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_v7_jobs.py -v`
Expected: 19 passed

- [ ] **Step 5: Commit**

```bash
git add agent/v7/jobs.py tests/test_v7_jobs.py
git commit -m "feat: job board and distance-weighted unit scheduler"
```

---

### Task 7: Market order construction

**Files:**
- Create: `agent/v7/market.py`
- Test: `tests/test_v7_market.py`

**Interfaces:**
- Consumes: `World` (Task 4), `Planner` (Task 5), `economy.sell_quantity`, `economy.market_price`, `economy.drain_per_day` (Tasks 2 and 3)
- Produces: `build_orders(world, planner) -> list[list]`

**Order priority**, truncated to the 10-order cap in this order: `HIRE`,
`BUY_LAND`, `BUY_ANIMAL`, `BUY_SEED`, `BUY_PRODUCT`, then `SELL` ranked by
revenue. Fertilizer is special on both sides: no town eats it, so it is sold down
early and bought back once it reaches the floor, to fertilize crops.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_v7_market.py
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.market import build_orders
from agent.v7.planner import Planner
from agent.v7.world import World
from tests.test_v7_world import make_obs


def orders_for(tiles=None, **kw):
    w = World(make_obs(tiles, **kw))
    return build_orders(w, Planner(w))


def test_hires_at_the_start_of_the_day():
    o = orders_for(hour=0, money=5000, hires_today=0)
    assert ["HIRE"] in o


def test_does_not_hire_mid_day():
    o = orders_for(hour=7, money=5000, hires_today=12)
    assert ["HIRE"] not in o


def test_hiring_leaves_order_slots_for_trading():
    """12 HIRE orders in one turn would eat the whole 10-order cap."""
    o = orders_for(hour=0, money=50000, hires_today=0)
    assert sum(1 for x in o if x == ["HIRE"]) <= 6


def test_does_not_hire_without_money():
    o = orders_for(hour=0, money=20, hires_today=0)
    assert ["HIRE"] not in o


def test_never_exceeds_the_ten_order_cap():
    shed = {i: 50 for i in c.PRODUCTS}
    o = orders_for(hour=0, money=50000, shed=shed, shops=["PET_CAFE"])
    assert len(o) <= c.MAX_ORDERS


def test_sells_are_clamped_to_shed_contents():
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["CARROT"] = 10000 - 2000
    o = orders_for(shed={"CARROT": 3}, inventory=inv, shops=["PET_CAFE"])
    carrot = [x for x in o if x[0] == "SELL" and x[1] == "CARROT"]
    assert carrot and carrot[0][2] <= 3


def test_holds_a_shallow_market():
    o = orders_for(shed={"CARROT": 40}, shops=["PET_CAFE"], day=3)
    assert not any(x[0] == "SELL" and x[1] == "CARROT" for x in o)


def test_sells_into_a_deep_market():
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["CARROT"] = 10000 - 900
    o = orders_for(shed={"CARROT": 60}, inventory=inv, shops=["PET_CAFE"], day=20)
    assert any(x[0] == "SELL" and x[1] == "CARROT" for x in o)


def test_keeps_wheat_back_to_feed_the_animals():
    tiles = {(1, 1): {"kind": "PASTURE", "animal": "COW", "placed_day": 1,
                      "yield_units": 0, "consecutive_unfed": 0,
                      "fed_today": False, "cared_today": False,
                      "fertilizer_available": False, "pending_care_bonus": 0}}
    o = orders_for(tiles, shed={"WHEAT": 10}, day=25)
    assert not any(x[0] == "SELL" and x[1] == "WHEAT" for x in o)


def test_sells_surplus_wheat_above_the_reserve():
    o = orders_for(shed={"WHEAT": 80}, day=29)
    assert any(x[0] == "SELL" and x[1] == "WHEAT" for x in o)


def test_buys_fertilizer_back_at_the_floor():
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["FERTILIZER"] = 10000 + 3000
    o = orders_for(inventory=inv, money=5000, day=10)
    assert any(x[0] == "BUY_PRODUCT" and x[1] == "FERTILIZER" for x in o)


def test_does_not_buy_fertilizer_when_it_is_expensive():
    o = orders_for(money=5000, day=10)
    assert not any(x[0] == "BUY_PRODUCT" and x[1] == "FERTILIZER" for x in o)


def test_shed_pressure_forces_a_sell_regardless_of_price():
    shed = {"CARROT": 98}
    o = orders_for(shed=shed, day=3, shops=["PET_CAFE"])
    assert any(x[0] == "SELL" for x in o)


def test_never_sells_more_than_the_shed_holds_across_orders():
    shed = {"CARROT": 5, "MILK": 5}
    inv = {i: 10000 - 2000 for i in c.PRODUCTS}
    o = orders_for(shed=shed, inventory=inv, shops=["PET_CAFE"], day=20)
    for order in o:
        if order[0] == "SELL":
            assert order[2] <= shed.get(order[1], 0)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_market.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'agent.v7.market'`

- [ ] **Step 3: Write the implementation**

```python
# agent/v7/market.py
"""Build the market order list for one turn.

The governing rule for every sell is in economy.sell_quantity: sell only the
units whose current quote beats what the same unit fetches after the town has
drained the market. Fertilizer is the exception on both sides, because no shop
and no town center consumes it.
"""
from .constants import (ANIMALS, CROPS, MARKET_I0, MAX_ORDERS, PRODUCTS,
                        SHED_CAPACITY)
from .economy import market_price, sell_quantity, walk_revenue

TARGET_HANDS = 12
HIRE_PER_TURN = 6          # leave order slots free for buys and sells
HIRE_HOURS = 3             # finish hiring within the first hours of the day
HIRE_CASH_FLOOR = 400
HOLD_HORIZON_DAYS = 3.0
SHED_PRESSURE = 90
SHED_RELIEF_TARGET = 70
FERTILIZER_BUY_BELOW = 12
FERTILIZER_STOCK_TARGET = 20
SEED_STOCK_TARGET = 6


def build_orders(world, planner):
    head = []
    sells = []
    drain = planner.drain
    horizon = min(HOLD_HORIZON_DAYS, float(world.days_remaining))

    # ------------------------------------------------------------ labour
    # Spread hiring over the first few hours: 12 HIRE orders in one turn would
    # eat the whole 10-order cap and crowd out every buy and sell.
    if world.hour < HIRE_HOURS and world.hires_today < TARGET_HANDS:
        if world.money > HIRE_CASH_FLOOR:
            want = min(HIRE_PER_TURN, TARGET_HANDS - world.hires_today)
            head.extend([["HIRE"]] * want)

    # ------------------------------------------------------------- land
    if planner.want_land():
        head.append(["BUY_LAND"])

    # ---------------------------------------------------------- animals
    kind = planner.best_animal()
    if kind and any(s[1] == ANIMALS[kind]["structure"]
                    for s in world.empty_structures):
        head.append(["BUY_ANIMAL", kind, 1])

    # ------------------------------------------------------------ seeds
    crop = planner.best_crop()
    if crop and world.seeds.get(crop, 0) < SEED_STOCK_TARGET:
        want = SEED_STOCK_TARGET - world.seeds.get(crop, 0)
        afford = int(world.money // CROPS[crop]["seed"])
        want = min(want, afford, len(world.empty_tiles) + SEED_STOCK_TARGET)
        if want > 0:
            head.append(["BUY_SEED", crop, want])

    # ------------------------------------------------------- fertilizer
    fert_price = market_price("FERTILIZER",
                              world.market_inv.get("FERTILIZER", MARKET_I0))
    held_fert = world.shed.get("FERTILIZER", 0)
    if fert_price <= FERTILIZER_BUY_BELOW and held_fert < FERTILIZER_STOCK_TARGET:
        want = FERTILIZER_STOCK_TARGET - held_fert
        room = SHED_CAPACITY - world.shed_count
        want = min(want, room, int(world.money // max(1, fert_price)))
        if want > 0:
            head.append(["BUY_PRODUCT", "FERTILIZER", want])

    # ------------------------------------------------------------ sells
    reserve = {"WHEAT": planner.wheat_reserve()}
    if fert_price <= FERTILIZER_BUY_BELOW:
        reserve["FERTILIZER"] = FERTILIZER_STOCK_TARGET

    for item in PRODUCTS:
        available = world.shed.get(item, 0) - reserve.get(item, 0)
        if available <= 0:
            continue
        inv = world.market_inv.get(item, MARKET_I0)
        qty = sell_quantity(item, inv, available, drain.get(item, 0), horizon)
        if qty > 0:
            sells.append((walk_revenue(item, inv, qty), item, qty))

    # Shed overflow is destroyed at end of day, so relieve pressure at any price.
    if world.shed_count >= SHED_PRESSURE and not sells:
        surplus = []
        for item in PRODUCTS:
            available = world.shed.get(item, 0) - reserve.get(item, 0)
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_v7_market.py -v`
Expected: 14 passed

- [ ] **Step 5: Commit**

```bash
git add agent/v7/market.py tests/test_v7_market.py
git commit -m "feat: market orders with drain-matched sells and fertilizer buyback"
```

---

### Task 8: Assemble the agent and play a full game

**Files:**
- Create: `agent/v7/policy.py`
- Test: `tests/test_v7_game.py`

**Interfaces:**
- Consumes: every module from Tasks 1 through 7
- Produces: `class PolicyAgent` with `__call__(obs) -> dict`, and `agent(obs) -> dict`

The returned action is `{"farmer": [...], "hands": [[...], ...], "market": [...]}`.
The `hands` list must have exactly one entry per hand in `farm["hands"]`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_v7_game.py
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import pytest
from kaggle_environments import make

from agent.v7.policy import agent


def run(opponent, seed, steps=720):
    env = make("kaggriculture",
               configuration={"episodeSteps": steps, "seed": seed}, debug=True)
    env.run([lambda obs: agent(obs), opponent])
    final = env.steps[-1]
    return [s.reward or 0 for s in final], [s.status for s in final], env


def test_survives_a_full_season_without_erroring():
    banks, status, env = run("pass", 90288225)
    assert status == ["DONE", "DONE"], f"agent errored: {status}"
    assert banks[0] > 3000, f"agent lost money: {banks[0]}"


def test_beats_the_pass_agent_by_a_wide_margin():
    banks, _status, _env = run("pass", 90289073)
    assert banks[0] > 40_000


def test_emits_one_action_per_hand():
    """A short game is enough: hands appear from the first hire onward."""
    _banks, _status, env = run("pass", 90286817, steps=120)
    for step in env.steps:
        obs = step[0].observation
        act = step[0].action
        if not isinstance(act, dict):
            continue
        n_hands = len(obs["farms"][0].get("hands") or [])
        assert len(act.get("hands") or []) == n_hands


def test_never_exceeds_the_market_order_cap():
    _banks, _status, env = run("pass", 90285497, steps=240)
    for step in env.steps:
        act = step[0].action
        if isinstance(act, dict):
            assert len(act.get("market") or []) <= 10


def test_survives_a_malformed_observation():
    """A raised exception forfeits the episode, so the agent must not raise."""
    assert agent({}) == {"farmer": ["PASS"], "hands": [], "market": []}
    assert agent({"farms": None, "private": None}) == {
        "farmer": ["PASS"], "hands": [], "market": []}


@pytest.mark.parametrize("seed", [90288225, 90289073, 90286817])
def test_sells_the_hinge_crops(seed):
    """The whole premise: we must actually trade carrot, tomato or egg."""
    _banks, _status, env = run("pass", seed)
    sold = 0
    for step in env.steps:
        act = step[0].action
        if not isinstance(act, dict):
            continue
        for order in act.get("market") or []:
            if order and order[0] == "SELL" and order[1] in ("CARROT", "TOMATO", "EGG"):
                sold += int(order[2])
    assert sold > 50, f"only sold {sold} hinge units"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_game.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'agent.v7.policy'`

- [ ] **Step 3: Write the implementation**

```python
# agent/v7/policy.py
"""Assembly: observation in, action out.

The try/except is load-bearing. A raised exception forfeits the episode, so
every failure degrades to a legal PASS for every unit.
"""
from .jobs import assign, build_jobs
from .market import build_orders
from .planner import Planner
from .world import World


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
    def __call__(self, obs):
        try:
            world = World(obs)
            planner = Planner(world)
            unit_actions = assign(world, build_jobs(world, planner))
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_v7_game.py -v`
Expected: 8 passed

If `test_sells_the_hinge_crops` fails, the cause is almost always one of: the
planner never picks the hinge crop because `crop_score` undervalues it, no seed
is ever bought because `best_crop` is gated on money, or the sell rule holds
forever because `HOLD_HORIZON_DAYS` is too generous. Debug by printing
`Planner(World(obs)).crop_score(k)` for each crop at day 10 of a real game.

- [ ] **Step 5: Commit**

```bash
git add agent/v7/policy.py tests/test_v7_game.py
git commit -m "feat: policy agent assembly, full-season game test"
```

---

### Task 9: Single-file build and head-to-head against v6

**Files:**
- Create: `agent/build_v7_main.py`
- Create: `agent/h2h_v7.py`
- Test: `tests/test_v7_build.py`

**Interfaces:**
- Consumes: every `agent/v7/*.py` module
- Produces: `agent/candidate_v7.py`, `agent/main.py`, `agent/opponents/ours_v7_main.py`, each exposing `agent(obs)`

The build strips the relative imports between v7 modules, since concatenation
puts every name in one namespace. Module order matters: `constants`, `economy`,
`world`, `planner`, `jobs`, `market`, `policy`.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_v7_build.py
import importlib.util
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent.parent


def build():
    subprocess.run([sys.executable, str(ROOT / "agent" / "build_v7_main.py")],
                   check=True, capture_output=True)
    return ROOT / "agent" / "candidate_v7.py"


def load(path):
    spec = importlib.util.spec_from_file_location("candidate_v7", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_build_produces_a_self_contained_file():
    path = build()
    src = path.read_text()
    assert "from .constants import" not in src
    assert "from .economy import" not in src
    assert "kaggle_environments" not in src


def test_built_file_plays_a_game():
    from kaggle_environments import make
    mod = load(build())
    env = make("kaggriculture",
               configuration={"episodeSteps": 720, "seed": 90288225}, debug=True)
    env.run([lambda obs: mod.agent(obs), "pass"])
    final = env.steps[-1]
    assert [s.status for s in final] == ["DONE", "DONE"]
    assert (final[0].reward or 0) > 40_000


def test_built_file_matches_the_module_agent():
    """Concatenation must not change behaviour."""
    from kaggle_environments import make

    from agent.v7.policy import PolicyAgent
    mod = load(build())

    env_a = make("kaggriculture",
                 configuration={"episodeSteps": 240, "seed": 90285442}, debug=True)
    a = PolicyAgent()
    env_a.run([lambda obs: a(obs), "pass"])

    env_b = make("kaggriculture",
                 configuration={"episodeSteps": 240, "seed": 90285442}, debug=True)
    env_b.run([lambda obs: mod.agent(obs), "pass"])

    assert (env_a.steps[-1][0].reward or 0) == (env_b.steps[-1][0].reward or 0)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_v7_build.py -v`
Expected: FAIL, `build_v7_main.py` does not exist

- [ ] **Step 3: Write the implementation**

```python
# agent/build_v7_main.py
"""Concatenate agent/v7/ into a single stdlib-only submission file.

Writes agent/candidate_v7.py, copies it to agent/main.py for submission, and
mirrors it into agent/opponents/ours_v7_main.py so the h2h harnesses can load
it as a regression opponent.

Run: python3 agent/build_v7_main.py
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
V7 = ROOT / "v7"
ORDER = ["constants", "economy", "world", "planner", "jobs", "market", "policy"]

HEADER = '''"""Kaggriculture v7 - value-driven policy agent (no tape).

Built 2026-08-15 for kaggle-environments 1.32.7.

Premise: 1.32.7 moved carrot, tomato and egg onto a `hinge` scarcity curve, and
the field has not adapted. Measured across 27 live 1.32.7 top-team games, the
town leaves a median $43,099 in those three markets while the top teams earn
$76 a game from them. This agent scores every crop and animal in dollars per
tile per day against live prices, and sells each item at the rate the town
drains it so the price never leaves its scarcity peak.
"""
'''

# Concatenation puts every name in one namespace, so the relative imports that
# make the modules work as a package have to go.
IMPORT_RE = re.compile(r"^from \.[a-z_]* import \([^)]*\)\n|^from \.[a-z_]* import .*\n",
                       re.MULTILINE)


def main():
    parts = [HEADER]
    for name in ORDER:
        src = (V7 / f"{name}.py").read_text()
        src = IMPORT_RE.sub("", src)
        parts.append(f"\n# {'=' * 70}\n# {name}.py\n# {'=' * 70}\n")
        parts.append(src)
    parts.append('\n\ndef _kaggle_submission_entrypoint(obs):\n    return agent(obs)\n')
    out = "".join(parts)

    candidate = ROOT / "candidate_v7.py"
    candidate.write_text(out)
    (ROOT / "main.py").write_text(out)
    mirror = ROOT / "opponents" / "ours_v7_main.py"
    mirror.parent.mkdir(exist_ok=True)
    mirror.write_text(out)
    print(f"candidate_v7.py written: {candidate.stat().st_size:,} bytes")
    print("copied to agent/main.py and agent/opponents/ours_v7_main.py")


if __name__ == "__main__":
    main()
```

```python
# agent/h2h_v7.py
"""Head to head: v7 policy agent against our shipped v6 and v2.

Run: python3 agent/h2h_v7.py
"""
import importlib.util
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301]
OPPONENTS = {
    "v6": "opponents/ours_v6m20_main.py",
    "v2": "opponents/ours_v2_main.py",
}


def _load(rel):
    path = pathlib.Path(__file__).parent / rel
    spec = importlib.util.spec_from_file_location("opp_" + path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.agent


def _game(task):
    """Agents are built inside the worker: module objects do not pickle."""
    from screen import run_game

    from agent.v7.policy import PolicyAgent
    rel, seed, seat = task
    ours = PolicyAgent()
    them = _load(rel)
    if seat == 0:
        bank, status = run_game(ours, them, seed)
        us, other = bank[0], bank[1]
    else:
        bank, status = run_game(them, ours, seed)
        us, other = bank[1], bank[0]
    ok = status[0] == "DONE" and status[1] == "DONE"
    return {"opp": rel, "seed": seed, "seat": seat, "us": us, "them": other,
            "win": us > other, "ok": ok}


def main():
    tasks = [(rel, seed, seat)
             for rel in OPPONENTS.values()
             for seed in SEEDS
             for seat in (0, 1)]
    with mp.Pool(min(8, mp.cpu_count())) as pool:
        results = pool.map(_game, tasks)
    for name, rel in OPPONENTS.items():
        rows = [r for r in results if r["opp"] == rel]
        wins = sum(1 for r in rows if r["win"])
        margin = sum(r["us"] - r["them"] for r in rows) / max(1, len(rows))
        errors = sum(1 for r in rows if not r["ok"])
        print(f"vs {name}: {wins}-{len(rows) - wins}  mean margin {margin:+,.0f}  "
              f"errors {errors}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run the tests and the harness**

Run: `python3 -m pytest tests/test_v7_build.py -v`
Expected: 3 passed

Run: `python3 agent/h2h_v7.py`
Expected: `vs v6` shows more wins than losses and `errors 0`. This is the ship
gate. If v7 loses to v6, do not submit; print the per-item revenue for one game
with `python3 agent/revenue_attrib.py` on a saved replay and find which item is
underperforming before changing anything.

- [ ] **Step 5: Commit**

```bash
git add agent/build_v7_main.py agent/h2h_v7.py agent/main.py agent/candidate_v7.py agent/opponents/ours_v7_main.py tests/test_v7_build.py
git commit -m "feat: single-file build and head-to-head harness against v6"
```

---

### Task 10: Submit and measure

**Files:**
- Modify: `SUBMISSIONS.md`
- Modify: `HANDOFF.md`

- [ ] **Step 1: Confirm the shipped file is the built one**

Run: `python3 agent/build_v7_main.py && python3 -m pytest tests/ -v`
Expected: every test passes, `agent/main.py` is freshly written

- [ ] **Step 2: Check the submission budget**

Run: `kaggle competitions submissions kaggriculture`
Expected: a listing. Only the two most recent submissions are in play, and both
currently sit near 1425, so there is nothing to protect.

- [ ] **Step 3: Submit**

```bash
kaggle competitions submit kaggriculture -f agent/main.py \
  -m "v7 policy agent: value-driven allocation + drain-matched sells (1.32.7 hinge)"
```

- [ ] **Step 4: Record the submission**

Add a row to the `SUBMISSIONS.md` timeline table with the submission id, the
local evidence (h2h record against v6 and v2), and a blank ladder score to fill
in later. Update the HANDOFF status line to point at v7.

- [ ] **Step 5: Commit**

```bash
git add SUBMISSIONS.md HANDOFF.md
git commit -m "docs: record v7 submission"
```

- [ ] **Step 6: Measure once ladder games land**

Run: `python3 agent/pull_our_games.py && python3 agent/revenue_attrib.py <episode_id>`
Expected: per-item realized dollars per unit for our games. Compare the carrot,
tomato and egg lines against the median pool figures in the spec. The first
parameter to sweep is `HOLD_HORIZON_DAYS` in `agent/v7/market.py`, then the job
values in `agent/v7/jobs.py`.

---

## Notes for whoever executes this

- Run `python3 agent/build_v7_main.py` after **every** change to `agent/v7/`.
  `agent/main.py` is a build artifact; editing it directly loses the change.
- The engine's `debug=True` prints agent exceptions. Use it, because a silently
  caught exception in `PolicyAgent.__call__` looks exactly like a bad policy.
- `kaggle-environments` requires plain functions or lambdas as agents. Passing a
  callable instance directly raises. Wrap it: `lambda obs: a(obs)`.
- Multiprocessing harnesses must run as files and build their agents **inside**
  the worker, because module objects do not pickle.
