"""Build the market order list for one turn.

Follows the converged top-field meta plan (agent/v7/meta.py): hires per the
field's schedule, the two scheduled land buys, herd purchases toward 10 cows
/ 4 sheep, drip feed-buying, and drip sells of milk / strawberry / wool /
fertilizer / surplus wheat from the field's start days. The drain-matched
sell rule from economy still governs the hinge items (carrot, tomato, egg)
if any are ever produced.
"""
from .constants import (ANIMALS, CROPS, MARKET_I0, MARKET_PARAMS,
                        MAX_ORDERS, PRODUCTS, SHED_CAPACITY)
from .economy import market_price, sell_quantity, walk_revenue
from .meta import (FEED_BUY_BELOW_FRACTION, FEED_BUY_MAX_PER_DAY,
                   FERT_STOCK_TARGET, HIRE_CASH_FLOOR, HIRE_HOURS,
                   HIRE_PER_TURN, HIRE_SCHEDULE, LAND_CASH_BUFFER, LAND_DAYS,
                   MELON_TILES, SEED_STOCK_TARGET, SELL_FERT_FROM_DAY,
                   SELL_MELON_FROM_DAY, SELL_MILK_FROM_DAY,
                   SELL_STRAW_FROM_DAY, SELL_WOOL_FROM_DAY)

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
