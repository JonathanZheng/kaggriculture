"""v15 overlay: the market-maker fix matrix + the market-aware strategy.

Appended to the kaitofukami v43 base. Variant selection via V15_VARIANT.

MM variants (the wheat-flood fix from the v14 loss analysis):
  F0  MM off (plain v43)
  F1-F5  price gate 28/30/32/35/40, batch 10
  F6-F7  batch 5/20 at gate 32
  F8  gate 28, batch 40
  F9  gate 32, batch 10, entry only when the town demand >= 2
Market-aware variants (live prices + shops + strawberry-glut):
  M1  yarn_second -> yarn_first route override when the strawberry price
      is glutted or the opponent's strawberry fields >= 2 (layout-safe)
Combined:
  C1 = F3 + M1,  C2 = F9 + M1
"""
import os

import copy

_V15_VARIANT = os.environ.get("V15_VARIANT", "F0")

_V15_MM_SPECS = {
    "F0": None,
    "F1": {"gate": 28, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "F2": {"gate": 30, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "F3": {"gate": 32, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "F4": {"gate": 35, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "F5": {"gate": 40, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "F6": {"gate": 32, "batch": 5, "reserve": 2500.0, "demand_min": 0},
    "F7": {"gate": 32, "batch": 20, "reserve": 2500.0, "demand_min": 0},
    "F8": {"gate": 28, "batch": 40, "reserve": 5000.0, "demand_min": 0},
    "F9": {"gate": 32, "batch": 10, "reserve": 2500.0, "demand_min": 2},
    "F10": {"gate": 45, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "F11": {"gate": 48, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "F12": {"gate": 50, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "F13": {"gate": "adaptive", "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "C1": {"gate": 40, "batch": 10, "reserve": 2500.0, "demand_min": 0},
    "C2": {"gate": 40, "batch": 10, "reserve": 2500.0, "demand_min": 2},
    "G1": {"gate": 50, "batch": 40, "reserve": 2500.0, "demand_min": 0},
    "G2": {"gate": 48, "batch": 40, "reserve": 2500.0, "demand_min": 0},
    "G3": {"gate": 50, "batch": 20, "reserve": 2500.0, "demand_min": 0},
    "G4": {"gate": 52, "batch": 40, "reserve": 2500.0, "demand_min": 0},
    "G5": {"gate": 50, "batch": 40, "reserve": 5000.0, "demand_min": 0},
    "G10": {"gate": 52, "batch": 40, "reserve": 2500.0, "demand_min": 0, "start": 150},
    "G11": {"gate": 52, "batch": 40, "reserve": 2500.0, "demand_min": 0, "start": 200},
    "G12": {"gate": 52, "batch": 40, "reserve": 2500.0, "demand_min": 0, "start": 220},
    "G13": {"gate": 52, "batch": 40, "reserve": 2500.0, "demand_min": 0, "start": 260},
    "G14": {"gate": 55, "batch": 40, "reserve": 2500.0, "demand_min": 0, "start": 180},
    "H1": {"gate": 99, "batch": 40, "reserve": 2500.0, "demand_min": 0, "start": 260},
    "H2": {"gate": 52, "batch": 40, "reserve": 2500.0, "demand_min": 0, "start": 260, "peak_on": 0, "liq_day": 99},
    "H3": {"gate": 52, "batch": 40, "reserve": 2500.0, "demand_min": 0, "start": 260, "liq_day": 99},
    "H4": {"gate": 52, "batch": 40, "reserve": 5000.0, "demand_min": 0, "start": 260},
    "H5": {"gate": 99, "batch": 40, "reserve": 5000.0, "demand_min": 0, "start": 260},
    "H6": {"gate": 48, "batch": 40, "reserve": 5000.0, "demand_min": 0, "start": 260},
    "H7": {"gate": 45, "batch": 40, "reserve": 5000.0, "demand_min": 0, "start": 260},
    "H8": {"gate": 40, "batch": 40, "reserve": 5000.0, "demand_min": 0, "start": 260},
    "AD": {"gate": "adaptive", "batch": 40, "reserve": 5000.0, "demand_min": 0, "start": 260},
}

_V15_MM_SPEC = _V15_MM_SPECS.get(_V15_VARIANT)
_V15_MM_GATE = None if _V15_MM_SPEC is None else _V15_MM_SPEC["gate"]
_V15_MM_ADAPTIVE = _V15_MM_GATE == "adaptive"
_V15_MM_GATE = None if _V15_MM_ADAPTIVE else _V15_MM_GATE
_V15_FLOOD_WIN = int(os.environ.get("V15_FLOOD_WIN", "96"))
_V15_FLOOD_MIN = float(os.environ.get("V15_FLOOD_MIN", "450"))
_V15_FLOOD_GATE = float(os.environ.get("V15_FLOOD_GATE", "40"))
_V15_OPP_WHEAT_ACC = {0: 0.0, 1: 0.0}
_V15_OPP_WHEAT_TS = {0: -1, 1: -1}
_V15_ADAPTIVE_TIGHT = 42.0
_V15_ADAPTIVE_LOOSE = 60.0
_V15_ADAPTIVE_THRESHOLD = 200.0
_V15_MM_DEMAND_MIN = 0 if _V15_MM_SPEC is None else _V15_MM_SPEC["demand_min"]
_V15_MM_START = int(os.environ.get("V15_START_STEP", str(180 if _V15_MM_SPEC is None else _V15_MM_SPEC.get("start", 180))))
_V15_SB_PRICE_GATE = 95.0
_V15_OPP_WHEAT_ACC_LAST = {0: 10000.0, 1: 10000.0}
_V15_FLOOD_ACTIVE = {0: False, 1: False}
_V15_FLOOD_LASTINV = {0: None, 1: None}
_V15_FLOOD_TS = {0: -1, 1: -1}
_V15_FLOOD_PREVNET = {0: 0.0, 1: 0.0}
_V15_FLOOD_PREVTOWN = {0: 0.0, 1: 0.0}

_V15_TOWN_WHEAT_SHOPS = ("BAKERY", "PIZZA_SHOP", "BRUNCH_SPOT", "ICE_CREAM_SHOP", "FARMERS_MARKET")


def _v15_town_wheat(obs):
    step = _v15_step(obs)
    town = (obs.get("town") or {}) or {}
    n = 0
    if step % 4 == 0:
        for shop in list(town.get("unlocked_shops") or []):
            if shop in _V15_TOWN_WHEAT_SHOPS:
                n += 1
    if step % 24 == 0:
        n += 1
    return float(n)
from collections import deque as _V15_DEQUE
_V15_FLOOD_WINDOW = {0: _V15_DEQUE(maxlen=_V15_FLOOD_WIN), 1: _V15_DEQUE(maxlen=_V15_FLOOD_WIN)}
_V15_FLOOD_WINSUM = {0: 0.0, 1: 0.0}
_V15_SB_FIELDS_GATE = 2

_V15_MARKET_MODE = _V15_VARIANT in ("M1", "C1", "C2")
_V15_POLICY = _V43_POLICY


def _v15_step(obs):
    return int(obs.get("step", 0) or 0)


def _v15_opp_strawberry_fields(obs):
    seat = 1 if int((obs.get("player") or 0) or 0) == 1 else 0
    farms = list(obs.get("farms") or [])
    if len(farms) < 2:
        return 0
    farm = farms[1 - seat]
    count = 0
    for row in farm.get("tiles") or []:
        for tile in row:
            if isinstance(tile, dict) and tile.get("kind") == "PLANT" and tile.get("crop") == "STRAWBERRY":
                count += 1
    return count


def _v15_strawberry_signal(obs):
    prices = (obs.get("market") or {}).get("prices") or {}
    sp = prices.get("STRAWBERRY")
    if isinstance(sp, (int, float)) and sp < _V15_SB_PRICE_GATE:
        return True
    return _v15_opp_strawberry_fields(obs) >= _V15_SB_FIELDS_GATE


if _V15_MM_SPEC is not None:
    from v24.market_maker import MarketMakerConfig, MarketMakerExpert
    _V15_MM = MarketMakerExpert(
        _V43_ROUTES["default"],
        MarketMakerConfig(
            enabled=True,
            item="WHEAT",
            feed_item="WHEAT",
            start_step=_V15_MM_START,
            stop_entry_step=716,
            max_batch=int(_V15_MM_SPEC["batch"]),
            minimum_expected_profit=1.0,
            minimum_cash_reserve=float(_V15_MM_SPEC["reserve"]),
            feed_days_reserve=2.0,
            investment_horizon=2,
            shed_headroom=15,
        ),
    )
else:
    _V15_MM = None


def _v15_demand(obs, configuration, item):
    from v24.market_maker import demand_on_step
    return demand_on_step(obs, configuration, item)


def _v15_track_opp_wheat(obs, action, configuration):
    seat = 1 if int((obs.get("player") or 0) or 0) == 1 else 0
    step = _v15_step(obs)
    if step == 0 or step < _V15_OPP_WHEAT_TS.get(seat, -1):
        _V15_OPP_WHEAT_ACC[seat] = 0.0
    _V15_OPP_WHEAT_TS[seat] = step
    market = (obs.get("market") or {}) or {}
    inv = float((market.get("inventory") or {}).get("WHEAT", 10000) or 10000)
    prev = _V15_OPP_WHEAT_ACC_LAST.get(seat, inv)
    delta = inv - prev
    _V15_OPP_WHEAT_ACC_LAST[seat] = inv
    town = 0.0
    try:
        town = float(_v15_demand(obs, configuration, "WHEAT") or 0)
    except Exception:  # noqa: BLE001
        town = 0.0
    our_net = 0
    for o in (action.get("market") or []):
        if isinstance(o, list) and len(o) >= 3 and o[1] == "WHEAT":
            if o[0] == "BUY_PRODUCT":
                our_net += int(o[2] or 0)
            elif o[0] == "SELL":
                our_net -= int(o[2] or 0)
    opp_net = -(delta + town) - our_net
    acc = _V15_OPP_WHEAT_ACC.get(seat, 0.0)
    if step - _V15_OPP_WHEAT_TS.get(seat, -1) > 2:
        acc = 0.0
    acc += opp_net
    _V15_OPP_WHEAT_ACC[seat] = acc


def _v15_wheat_net(action):
    net = 0.0
    for o in (action or {}).get("market") or []:
        if isinstance(o, list) and len(o) >= 3 and o[1] == "WHEAT":
            if o[0] == "BUY_PRODUCT":
                net += float(int(o[2]))
            elif o[0] == "SELL":
                net -= float(int(o[2]))
    return net


def _v15_flood_update(obs, action):
    seat = 1 if int((obs.get("player") or 0) or 0) == 1 else 0
    step = _v15_step(obs)
    market = (obs.get("market") or {}) or {}
    inv = (market.get("inventory") or {}).get("WHEAT")
    if not isinstance(inv, (int, float)):
        return False
    if step == 0 or step < _V15_FLOOD_TS[seat]:
        _V15_FLOOD_ACTIVE[seat] = False
        _V15_FLOOD_WINSUM[seat] = 0.0
        _V15_FLOOD_LASTINV[seat] = None
        _V15_FLOOD_PREVNET[seat] = 0.0
        _V15_FLOOD_WINDOW[seat].clear()
    _V15_FLOOD_TS[seat] = step
    last = _V15_FLOOD_LASTINV[seat]
    if last is not None:
        d = abs((float(inv) - float(last)) + _V15_FLOOD_PREVNET[seat] + _V15_FLOOD_PREVTOWN[seat])
        if d > 0.5:
            _V15_FLOOD_WINDOW[seat].append(d)
            _V15_FLOOD_WINSUM[seat] += d
            if len(_V15_FLOOD_WINDOW[seat]) > _V15_FLOOD_WIN:
                _V15_FLOOD_WINSUM[seat] -= _V15_FLOOD_WINDOW[seat][0]
    _V15_FLOOD_LASTINV[seat] = float(inv)
    _V15_FLOOD_PREVNET[seat] = _v15_wheat_net(action)
    _V15_FLOOD_PREVTOWN[seat] = _v15_town_wheat(obs)
    if step >= 240 and _V15_FLOOD_WINSUM[seat] >= _V15_FLOOD_MIN:
        _V15_FLOOD_ACTIVE[seat] = True
        return True
    return _V15_FLOOD_ACTIVE[seat]


def _v15_mm_apply(obs, action, configuration):
    seat = 1 if int((obs.get("player") or 0) or 0) == 1 else 0
    state = _V15_MM.states[seat]
    gate = _V15_MM_GATE
    if _V15_MM_ADAPTIVE:
        gate = None if _V15_FLOOD_ACTIVE[seat] else _V15_FLOOD_GATE
    if int(state.get("open_units", 0) or 0) == 0 and gate is not None:
        prices = (obs.get("market") or {}).get("prices") or {}
        wheat = prices.get("WHEAT")
        if isinstance(wheat, (int, float)) and wheat > gate:
            return action
        if _V15_MM_DEMAND_MIN > 0:
            d = _v15_demand(obs, configuration, "WHEAT")
            if int(d or 0) < _V15_MM_DEMAND_MIN:
                return action
    return _V15_MM.apply(obs, action, configuration)


_V15_PEAK_ON = (os.environ.get("V15_PEAK_ON", str(1 if _V15_MM_SPEC is None else _V15_MM_SPEC.get("peak_on", 1))) != "0")
_V15_PEAK_MIN_PRICE = float(os.environ.get("V15_PEAK_PRICE", "46.0"))
_V15_PEAK_FEED_DAYS = float(os.environ.get("V15_FEED_DAYS", "3.0"))
_V15_PEAK_MAX = int(os.environ.get("V15_PEAK_MAX", "15"))


def _v15_herd_size(obs):
    seat = 1 if int((obs.get("player") or 0) or 0) == 1 else 0
    farms = list(obs.get("farms") or [])
    if len(farms) < 2:
        return 0
    farm = farms[seat]
    n = 0
    for row in farm.get("tiles") or []:
        for tile in row:
            if isinstance(tile, dict) and tile.get("animal"):
                n += 1
    return n


def _v15_shed_wheat(obs):
    invs = (obs.get("private") or {}).get("inventories") or []
    total = 0
    for t in invs:
        if isinstance(t, dict):
            v = t.get("WHEAT", 0)
            if isinstance(v, (int, float)):
                total += v
    return total


def _v15_wheat_peak_sell(obs, action):
    prices = (obs.get("market") or {}).get("prices") or {}
    wheat = prices.get("WHEAT")
    if not isinstance(wheat, (int, float)) or wheat < _V15_PEAK_MIN_PRICE:
        return action
    m = action.get("market") or []
    if len(m) >= _V15_HEDGE_ORDER_SLOTS_OR_10:
        return action
    herd = _v15_herd_size(obs)
    feed_reserve = herd * _V15_PEAK_FEED_DAYS
    shed = _v15_shed_wheat(obs)
    excess = shed - feed_reserve
    if excess <= 0:
        return action
    sell = min(_V15_PEAK_MAX, int(excess))
    out = dict(action)
    out["market"] = list(m) + [["SELL", "WHEAT", sell]]
    return out


_V15_HEDGE_ORDER_SLOTS_OR_10 = 10

_V15_LIQ_DAY = int(os.environ.get("V15_LIQ_DAY", str(27 if _V15_MM_SPEC is None else _V15_MM_SPEC.get("liq_day", 27))))
_V15_LIQ_MIN = float(os.environ.get("V15_LIQ_MIN", "2.0"))


def _v15_liquidation(obs, action):
    step = _v15_step(obs)
    if step // 24 < _V15_LIQ_DAY:
        return action
    prices = (obs.get("market") or {}).get("prices") or {}
    shed = (obs.get("private") or {}).get("shed") or {}
    m = list(action.get("market") or [])
    if len(m) >= 10:
        return action
    already = {}
    for o in m:
        if isinstance(o, list) and len(o) >= 3 and o[0] == "SELL":
            already[o[1]] = already.get(o[1], 0) + int(o[2] or 0)
    herd = _v15_herd_size(obs)
    feed_reserve = herd * _V15_PEAK_FEED_DAYS
    for item in ("MILK", "WOOL", "STRAWBERRY", "MELON", "CARROT", "TOMATO", "EGG"):
        stock = int((shed.get(item) or 0) or 0)
        sell = stock - already.get(item, 0)
        if sell <= 0:
            continue
        p = prices.get(item)
        if isinstance(p, (int, float)) and p >= _V15_LIQ_MIN:
            m.append(["SELL", item, sell])
            if len(m) >= 10:
                break
    wheat = int((shed.get("WHEAT") or 0) or 0)
    extra_w = wheat - feed_reserve - already.get("WHEAT", 0)
    if extra_w > 0:
        m.append(["SELL", "WHEAT", int(extra_w)])
    out = dict(action)
    out["market"] = m[:10]
    return out


def _v15_agent(obs, configuration=None):
    action = _V15_POLICY(obs, configuration)
    step = _v15_step(obs)
    if _V15_MARKET_MODE and 88 <= step <= 216 and _v15_strawberry_signal(obs):
        route = _V15_POLICY.router_config
        current = _v15_selected_route(obs, route)
        if current == "yarn_second":
            action = _V15_POLICY.children["yarn_first"](obs, configuration)
    if _V15_MM is not None:
        if _V15_MM_ADAPTIVE:
            _v15_track_opp_wheat(obs, action, configuration)
        action = _v15_mm_apply(obs, action, configuration)
    if _V15_PEAK_ON:
        action = _v15_wheat_peak_sell(obs, action)
    if _V15_MM_ADAPTIVE:
        _v15_flood_update(obs, action)
    return action


def _v15_selected_route(obs, config):
    from v43.sparse_router import selected_route as _sr
    return _sr(obs, config)


agent = _v15_agent


def _kaggle_submission_entrypoint(obs, configuration=None):
    return _v15_agent(obs, configuration)


def _kaggle_entry_v15(obs, configuration=None):
    """Last def in the module = what the kaggle loader executes
    (get_last_callable takes the final namespace callable)."""
    return _v15_agent(obs, configuration)
