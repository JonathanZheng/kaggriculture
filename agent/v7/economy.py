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
