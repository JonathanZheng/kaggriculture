"""v15-v2 overlay: the smart market layer (price-gated premium sells + wheat
churn guards + endgame liquidation) wrapping a base production policy.

Variant selection via V15V2_VARIANT / tunables via env:
  V15V2_BASE      path to the base module (default: harvestforge_2900)
  V15V2_GATE      sell gate as fraction of base price (default 0.80)
  V15V2_LIQ_DAY   liquidation day (default 27)
  V15V2_WHEAT     wheat peak-sell min price (default 47)
  V15V2_WHEATBUY  wheat feed-buy max price (default 40)
"""

import importlib.util
import os

_BASE_PATH = os.environ.get("V15V2_BASE", "harvestforge_2900")

_BASE_NAME = _BASE_PATH.split("/")[-1].split(".")[0]


def _load_base():
    import sys
    path = _BASE_PATH
    if "/" not in path:
        path = f"agent/opponents/notebooks/2026-09-02/{path}.py"
    spec = importlib.util.spec_from_file_location(f"v15v2_base_{_BASE_NAME}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_BASE = _load_base()

_GATE = float(os.environ.get("V15V2_GATE", "0.80"))
_LIQ_DAY = int(os.environ.get("V15V2_LIQ_DAY", "27"))
_WHEAT_SELL_MIN = float(os.environ.get("V15V2_WHEAT", "47"))
_WHEAT_BUY_MAX = float(os.environ.get("V15V2_WHEATBUY", "40"))
_ON = os.environ.get("V15V2_ON", "1") != "0"

_BASE_PRICES = {
    "WHEAT": 25,
    "CARROT": 35,
    "TOMATO": 60,
    "STRAWBERRY": 120,
    "MELON": 250,
    "EGG": 50,
    "MILK": 160,
    "WOOL": 200,
    "FERTILIZER": 100,
}

_FLOORS = {item: max(2.0, base * _GATE) for item, base in _BASE_PRICES.items()}
# fertilizer has a tight 95-105 band; always allow its sales
_FLOORS["FERTILIZER"] = 1.0

_WHEAT_FEED_DAYS = 3.0


def _seat(obs):
    return 1 if int((obs.get("player") or 0) or 0) == 1 else 0


def _herd_size(obs):
    farms = list(obs.get("farms") or [])
    if len(farms) < 2:
        return 0
    farm = farms[_seat(obs)]
    n = 0
    for row in farm.get("tiles") or []:
        for tile in row:
            if isinstance(tile, dict) and tile.get("animal"):
                n += 1
    return n


def _shed_of(obs, item):
    priv = (obs.get("private") or {}) or {}
    shed = (priv.get("shed") or {}) or {}
    v = shed.get(item, 0)
    return int(v or 0) if isinstance(v, (int, float)) else 0


def _inv_wheat(obs):
    invs = (obs.get("private") or {}).get("inventories") or []
    total = 0
    for t in invs:
        if isinstance(t, dict):
            v = t.get("WHEAT", 0)
            if isinstance(v, (int, float)):
                total += int(v)
    return total


def _filter_market(obs, action):
    if not _ON:
        return action
    step = int(obs.get("step", 0) or 0)
    day = step // 24
    prices = (obs.get("market") or {}).get("prices") or {}
    out = dict(action)
    mkt = list(out.get("market") or [])
    herd = _herd_size(obs)
    shed_wheat = _shed_of(obs, "WHEAT") + _inv_wheat(obs)
    feed_reserve = herd * _WHEAT_FEED_DAYS
    liquidate = day >= _LIQ_DAY
    kept = []
    for o in mkt:
        if not isinstance(o, list) or len(o) < 3:
            kept.append(o)
            continue
        op, item = o[0], o[1]
        if op == "SELL" and item in _FLOORS:
            price = prices.get(item)
            if not isinstance(price, (int, float)):
                kept.append(o)
                continue
            floor = 1.0 if liquidate else _FLOORS[item]
            if item == "WHEAT":
                floor = 1.0 if liquidate else _WHEAT_SELL_MIN
            qty = int(o[2] or 0)
            if qty <= 0:
                continue
            if item == "WHEAT":
                excess = shed_wheat - feed_reserve
                qty = min(qty, max(0, int(excess)))
                if qty <= 0:
                    continue
            if price >= floor:
                kept.append([op, item, qty])
            continue
        if op == "BUY_PRODUCT" and item == "WHEAT":
            price = prices.get(item)
            if isinstance(price, (int, float)) and price > _WHEAT_BUY_MAX and shed_wheat >= feed_reserve:
                continue
            kept.append(o)
            continue
        kept.append(o)
    out["market"] = kept[:10]
    return out


def _v15v2_agent(obs, configuration=None):
    action = _BASE.agent(obs)
    if action is None:
        action = {}
    return _filter_market(obs, action)


agent = _v15v2_agent


def _kaggle_submission_entrypoint(obs, configuration=None):
    return _v15v2_agent(obs, configuration)
