"""v14 overlay: config knobs + route edits on the kaitofukami v43 base.

Appended to the v43's main.py. Variant selection via V14_VARIANT.
"""
import os

import copy

_V14_VARIANT = os.environ.get("V14_VARIANT", "C1")

_V14_TWEAKS = {
    "C1": {},                                          # stock v43 (sanity)
    "C2": {"yarn_first_start": 112, "yarn_second_start": 177},  # switch later
    "C3": {"yarn_first_start": 64, "yarn_second_start": 129},   # switch earlier
    "C4": {"shed_headroom": 25},
    "C5": {"shed_headroom": 5},
    "C6": {"egg_cash_reserve": 5000.0, "egg_batch": 20},
}


def _v14_route_edits(routes, variant):
    """In-place route table edits per variant. Returns True if any applied."""
    if variant not in ("C7", "C8", "C9"):
        return False
    r = routes["default"]
    if variant == "C7":
        # first cow buy @96 -> @48 (milk ~2 days earlier)
        for i in (96, 48):
            assert isinstance(r[i], dict) and r[i].get("market") is not None
        cow = None
        for o in r[96]["market"]:
            if isinstance(o, list) and o and o[0] == "BUY_ANIMAL" and o[1] == "COW":
                cow = o
                break
        if cow is None:
            return False
        r[96]["market"] = [o for o in r[96]["market"] if o is not cow]
        r[48]["market"] = list(r[48]["market"]) + [cow]
        return True
    if variant == "C8":
        # second+third cow buys @154/@157 -> @120 (ramp earlier)
        moves = ((154, 120), (157, 120))
        moved = 0
        for src, dst in moves:
            for o in list(r[src]["market"]):
                if isinstance(o, list) and o and o[0] == "BUY_ANIMAL" and o[1] == "COW":
                    r[src]["market"].remove(o)
                    r[dst]["market"] = list(r[dst]["market"]) + [o]
                    moved += 1
        return moved > 0
    if variant == "C9":
        # milk cows on both main routes: same edit as C7 for yarn_second too
        ok = False
        for route in ("default", "yarn_second"):
            rr = routes[route]
            for i in (96, 48):
                assert isinstance(rr[i], dict)
            cow = None
            for o in rr[96]["market"]:
                if isinstance(o, list) and o and o[0] == "BUY_ANIMAL" and o[1] == "COW":
                    cow = o
                    break
            if cow is not None:
                rr[96]["market"] = [o for o in rr[96]["market"] if o is not cow]
                rr[48]["market"] = list(rr[48]["market"]) + [cow]
                ok = True
        return ok
    return False


_V14_ROUTES = copy.deepcopy(_V43_ROUTES)
_edited = _v14_route_edits(_V14_ROUTES, _V14_VARIANT)

_V14_PARAMS = dict(_V43_CONFIG.__dict__)
_V14_PARAMS.pop("_V14_VARIANT", None)
_V14_CONFIG = _V43Config(**{**_V14_PARAMS, **_V14_TWEAKS.get(_V14_VARIANT, {})})
_V14_POLICY = _v43_build(_V14_ROUTES, _V14_CONFIG)


if _V14_VARIANT in ("C10", "C11", "C12", "C13", "C14", "C15", "C16", "C17", "C18"):
    from v24.market_maker import MarketMakerConfig, MarketMakerExpert
    _V14_MM_PARAMS = {
        "C10": {"start_step": 260, "max_batch": 10, "minimum_cash_reserve": 2500.0},
        "C11": {"start_step": 260, "max_batch": 20, "minimum_cash_reserve": 5000.0},
        "C12": {"start_step": 180, "max_batch": 10, "minimum_cash_reserve": 2500.0},
        "C13": {"start_step": 260, "max_batch": 30, "minimum_cash_reserve": 5000.0},
        "C14": {"start_step": 260, "max_batch": 20, "minimum_cash_reserve": 10000.0},
        "C15": {"start_step": 320, "max_batch": 20, "minimum_cash_reserve": 5000.0},
        "C16": {"start_step": 260, "max_batch": 40, "minimum_cash_reserve": 5000.0},
        "C17": {"start_step": 260, "max_batch": 40, "minimum_cash_reserve": 7500.0},
        "C18": {"start_step": 260, "max_batch": 60, "minimum_cash_reserve": 5000.0},
    }[_V14_VARIANT]
    _V14_MM = MarketMakerExpert(
        _V14_ROUTES["default"],
        MarketMakerConfig(
            enabled=True,
            item="WHEAT",
            feed_item="WHEAT",
            start_step=int(_V14_MM_PARAMS["start_step"]),
            stop_entry_step=716,
            max_batch=int(_V14_MM_PARAMS["max_batch"]),
            minimum_expected_profit=1.0,
            minimum_cash_reserve=float(_V14_MM_PARAMS["minimum_cash_reserve"]),
            feed_days_reserve=2.0,
            investment_horizon=2,
            shed_headroom=15,
        ),
    )


def _v14_agent(obs, configuration=None):
    action = _V14_POLICY(obs, configuration)
    if _V14_VARIANT in ("C10", "C11", "C12", "C13", "C14", "C15", "C16", "C17", "C18"):
        action = _V14_MM.apply(obs, action, configuration)
    return action


agent = _v14_agent


def _kaggle_submission_entrypoint(obs, configuration=None):
    return _v14_agent(obs, configuration)
