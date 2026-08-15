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
from ..v7.constants import (ANIMALS, CROPS, MARKET_I0, MARKET_PARAMS,
                            MAX_ORDERS, PRODUCTS, SHED_CAPACITY)
from ..v7.economy import market_price, sell_quantity, walk_revenue
from ..v7.meta import (FEED_BUY_BELOW_FRACTION, FEED_BUY_MAX_PER_DAY,
                       FERT_STOCK_TARGET, HIRE_HOURS,
                       HIRE_PER_TURN, HIRE_SCHEDULE, LAND_CASH_BUFFER,
                       LAND_DAYS, MELON_TILES, SEED_STOCK_TARGET,
                       SELL_FERT_FROM_DAY, SELL_MELON_FROM_DAY,
                       SELL_MILK_FROM_DAY, SELL_STRAW_FROM_DAY,
                       SELL_WOOL_FROM_DAY)
from .meta import (HIRE_CASH_FLOOR, milk_holds, wheat_round_trip_price,
                   wool_holds)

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
