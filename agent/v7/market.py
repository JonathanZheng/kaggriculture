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

    # ------------------------------------------------------------ animals
    kind = planner.best_animal()
    if kind and any(s[1] == ANIMALS[kind]["structure"]
                    for s in world.empty_structures):
        head.append(["BUY_ANIMAL", kind, 1])

    # ------------------------------------------------------ feed insurance
    # Animals escape after two unfed days. Buy the wheat gap when the farm
    # holds less than today's feed, bounded like any other purchase.
    hungry = sum(1 for a in world.animals if not a["fed_today"])
    if hungry:
        held_wheat = world.shed.get("WHEAT", 0)
        for inv in world.unit_inventories:
            held_wheat += inv.get("WHEAT", 0)
        if held_wheat < hungry:
            wheat_price = market_price(
                "WHEAT", world.market_inv.get("WHEAT", MARKET_I0))
            want = min(hungry - held_wheat, SHED_CAPACITY - world.shed_count,
                       int(world.money // max(1, wheat_price)))
            if want > 0:
                head.append(["BUY_PRODUCT", "WHEAT", want])

    # ------------------------------------------------------------ seeds
    crop = planner.best_crop()
    if crop and world.seeds.get(crop, 0) < SEED_STOCK_TARGET and world.empty_tiles:
        want = SEED_STOCK_TARGET - world.seeds.get(crop, 0)
        # Never spend the money the day's hires will need, never buy more
        # seeds than tiles that can take them right now, and never more than
        # the hands can plant this turn.
        afford = int(max(0, world.money - HIRE_CASH_FLOOR - 500)
                     // CROPS[crop]["seed"])
        want = min(want, afford, len(world.empty_tiles),
                   len(world.unit_positions))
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

    # Shed overflow is destroyed at end of day, so relieve pressure at any
    # price, regardless of whether other items are selling normally.
    if world.shed_count >= SHED_PRESSURE:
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
