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


from .constants import (PRODUCTS, SHOP_SELL_INTERVAL, SHOPS,
                        TOWN_CENTER_PRODUCTS, TURNS_PER_DAY)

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
