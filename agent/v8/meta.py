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

from ..v7.economy import drain_per_day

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
