"""v12 overlay section. Appended to the v21-r1 public-state route portfolio
base to build candidate_v12.py (see agent/build_v12_main.py).

Deltas (ours, all measured):
  1. _v12_trim_late_seed_buys   - late-season seed trim (x544 lineage, ported
     from v11): never buy WHEAT/CARROT seeds that cannot reach first yield by
     day 29. Uses the selected sub-agent's tape via _MOON._kawa_actions.
  2. _v12_preempt               - the moon's conservative preempt + the
     HERD-GATED fertilizer arm (v6's observed-opponent-market idea): pull the
     next scheduled FERTILIZER sells one step early when the opponent is
     filling fertilizer AND is not the same family (the mirror double-dump
     loses to equal preempters - v11's measured negative).
  3. _v12_opp_dumps             - the market-manipulation layer: classify the
     opponent's family from the public herd (learned profiles over the
     279-game replay corpus) and pull our premium sells one step before their
     predicted dumps (cross-family only - their tape-loyal schedule is
     predictable, ours leads or matches it).
"""
import math as _v12_math  # noqa: F401  (parity with the base import set)

_V12_ONE_SHOT_FIRST_YIELD_DAY = {"WHEAT": 2, "CARROT": 2}
_V12_LAST_SEASON_DAY = 29
_V12_SAME_FAMILY_HERD_DIST = 2
_V12_OPP_WINDOW = 2
_V12_OPP_MIN_STEP = 150
_V12_FERT_DUMP_THRESHOLD = 20
_V12_TRIM = True
_V12_ARM = False
_V12_MANIP = False


def _v12_step(obs):
    value = (obs or {}).get("step")
    if value is not None:
        return int(value or 0)
    return int((obs or {}).get("day", 0) or 0) * 24 + \
        int((obs or {}).get("hour", 0) or 0)


def _v12_plant_count(entry, crop):
    count = 0
    for key in ("farmer", "hands"):
        for a in entry.get(key, []) or []:
            if isinstance(a, list) and len(a) >= 2 and a[0] == "PLANT" and \
                    a[1] == crop:
                count += 1
    return count


def _v12_herd(obs, seat):
    farms = list((obs or {}).get("farms") or [])
    if seat >= len(farms):
        return 0, 0
    cows = sheep = 0
    for row in farms[seat].get("tiles", []) or []:
        for tile in row if isinstance(row, list) else [row]:
            if isinstance(tile, dict):
                a = tile.get("animal")
                cows += int(a == "COW")
                sheep += int(a == "SHEEP")
    return cows, sheep


def _v12_same_family(obs, step):
    """The opponent is the same tape family: compare the opponent's herd to
    the CURRENT route tape's expected herd AT THE CURRENT STEP (the tape's
    BUY_ANIMALs up to `step` plus the starting cow). The true mirror test."""
    seat = _seat(obs)
    oc, os_ = _v12_herd(obs, 1 - seat)
    try:
        tape = _MOON._kawa_actions(obs)
        tc = 1
        ts = 0
        for i, entry in enumerate(tape):
            if i > step:
                break
            for key in ("farmer", "hands"):
                for a in entry.get(key, []) or []:
                    if isinstance(a, list) and len(a) >= 2 and a[0] == "BUY_ANIMAL":
                        if a[1] == "COW":
                            tc += max(0, int(a[2] or 0))
                        elif a[1] == "SHEEP":
                            ts += max(0, int(a[2] or 0))
            for o in entry.get("market", []) or []:
                if isinstance(o, list) and len(o) >= 3 and o[0] == "BUY_ANIMAL":
                    if o[1] == "COW":
                        tc += max(0, int(o[2] or 0))
                    elif o[1] == "SHEEP":
                        ts += max(0, int(o[2] or 0))
        return abs(tc - oc) + abs(ts - os_) <= _V12_SAME_FAMILY_HERD_DIST + 1
    except Exception:  # noqa: BLE001
        mc, ms = _v12_herd(obs, seat)
        return abs(mc - oc) + abs(ms - os_) <= _V12_SAME_FAMILY_HERD_DIST


def _v12_trim_late_seed_buys(obs, action, step):
    """Drop BUY_SEED orders whose crop can no longer reach first yield by d29."""
    private = (obs or {}).get("private") or {}
    seeds = {
        str(key): max(0, int(value or 0))
        for key, value in dict(private.get("seeds") or {}).items()
    }
    try:
        tape = _MOON._kawa_actions(obs)
    except Exception:  # noqa: BLE001
        tape = []
    if not tape:
        return action
    action = _MOON._copy_action(action)
    market = []
    for raw in action.get("market") or []:
        order = list(raw)
        if len(order) >= 3 and order[0] == "BUY_SEED" and \
                order[1] in _V12_ONE_SHOT_FIRST_YIELD_DAY:
            crop = str(order[1])
            last_plant_day = _V12_LAST_SEASON_DAY - \
                _V12_ONE_SHOT_FIRST_YIELD_DAY[crop]
            later = 0
            for ahead in range(step + 1, len(tape)):
                if ahead // 24 > last_plant_day:
                    break
                later += _v12_plant_count(tape[ahead], crop)
            need = _v12_plant_count(action, crop) + later
            have = seeds.get(crop, 0)
            allowed = max(0, need - have)
            quantity = min(max(0, int(order[2] or 0)), allowed)
            if quantity <= 0:
                continue
            order[2] = quantity
            seeds[crop] = have + quantity
        market.append(order)
    action["market"] = market[:10]
    return action


# ---- fert-arm state (per seat; the market inventory delta signal) -----------
_V12_FERT_PREV_INV = {0: None, 1: None}
_V12_FERT_WINDOW_ACC = {0: 0.0, 1: 0.0}
_V12_FERT_WINDOW_ACC_TS = {0: -1000, 1: -1000}


def _v12_opp_fert_dump(obs, step):
    """True when the opponent filled >= threshold fert units in the last 24
    steps (fert has no town demand, so the inventory delta is clean)."""
    seat = _seat(obs)
    if step == 0 or step < _V12_FERT_WINDOW_ACC_TS.get(seat, -1000):
        _V12_FERT_PREV_INV[seat] = None
        _V12_FERT_WINDOW_ACC[seat] = 0.0
        _V12_FERT_WINDOW_ACC_TS[seat] = step
    market = (obs or {}).get("market") or {}
    fert_inv = float((market.get("inventory") or {}).get("FERTILIZER", 0) or 0)
    prev = _V12_FERT_PREV_INV.get(seat)
    _V12_FERT_PREV_INV[seat] = fert_inv
    if prev is None:
        return False
    opp_fill = max(0.0, float(prev) - fert_inv)
    acc = _V12_FERT_WINDOW_ACC.get(seat, 0.0)
    if step - _V12_FERT_WINDOW_ACC_TS.get(seat, -1000) > 24:
        acc = 0.0
        _V12_FERT_WINDOW_ACC_TS[seat] = step
    acc += opp_fill
    _V12_FERT_WINDOW_ACC[seat] = acc
    return acc >= _V12_FERT_DUMP_THRESHOLD


# ---- family profiles (learned from the 279-game ladder corpus) --------------
# {item: (median first-sell step, daily cadence)} per family class.
_V12_PROFILES = {
    "cow-lead": {  # C11S4 premium-lead (cows >= 9, sheep <= 4)
        "STRAWBERRY": (338, 24), "MILK": (310, 24), "WOOL": (154, 24),
        "MELON": (248, 24), "FERTILIZER": (42, 24),
    },
    "sheep-ranch": {  # sheep >= 9
        "STRAWBERRY": (332, 24), "MILK": (212, 24), "WOOL": (155, 24),
        "MELON": (256, 24), "FERTILIZER": (42, 24),
    },
    "balanced": {  # the tape families (E279/kawashigi/3Q/elzandi)
        "STRAWBERRY": (385, 24), "MILK": (198, 24), "WOOL": (149, 24),
        "MELON": (257, 24), "FERTILIZER": (43, 24),
    },
}


def _v12_classify(obs, step):
    seat = _seat(obs)
    oc, os_ = _v12_herd(obs, 1 - seat)
    if step < _V12_OPP_MIN_STEP or oc + os_ < 6:
        return None
    if oc >= 9 and os_ <= 4:
        return "cow-lead"
    if os_ >= 9:
        return "sheep-ranch"
    return "balanced"


def _v12_opp_dumps(obs, step):
    """Predicted next dump step per premium item for the opponent's family
    (their tape-loyal schedule; first-sell + daily cadence)."""
    fam = _v12_classify(obs, step)
    if not fam:
        return {}
    out = {}
    for item, (first, cadence) in _V12_PROFILES[fam].items():
        if step < first - _V12_OPP_WINDOW - 1:
            continue
        nxt = first + max(0, (step - first) // cadence + 1) * cadence
        out[item] = nxt
    return out


def _v12_preempt(obs, action, step):
    """The moon's conservative preempt + herd-gated fert arm + the opponent-
    schedule manipulation (cross-family only)."""
    g = _MOON
    if not g._PREEMPT_ENABLED or not (g._PREEMPT_START <= step < g._PREEMPT_STOP):
        return action
    state = g._shift_state(obs, step)
    if state.get("due") or g._clone_distance(obs) > g._PREEMPT_MAX_CLONE_DISTANCE:
        return action
    future = g._future_sells(obs, step)
    same_fam = _v12_same_family(obs, step)
    if _V12_ARM and not same_fam and _v12_opp_fert_dump(obs, step):
        future["FERTILIZER"] = max(
            0, int(future.get("FERTILIZER", 0) or 0))
    if _V12_MANIP and not same_fam:
        for item, nxt in _v12_opp_dumps(obs, step).items():
            if nxt - step <= _V12_OPP_WINDOW:
                future[item] = max(
                    0, int(future.get(item, 0) or 0) + g._PREEMPT_MAX_BATCH)
    if not future:
        return action
    market = list(action.get("market") or [])
    if len(market) >= 10:
        return action
    remaining = g._projected_shed(obs, action)
    for raw in market:
        if len(raw) >= 3 and raw[0] == "SELL":
            item = raw[1]
            remaining[item] = max(0, int(remaining.get(item, 0) or 0) -
                                  max(0, int(raw[2])))
    prices = g._get(g._get(obs, "market", {}) or {}, "prices", {}) or {}
    shifted = {}
    items = list(g._PREMIUM)
    if _V12_ARM and not same_fam and _v12_opp_fert_dump(obs, step):
        items.append("FERTILIZER")
    for item in items:
        future_quantity = max(0, int(future.get(item, 0) or 0))
        if future_quantity < g._PREEMPT_MIN_FUTURE_QUANTITY:
            continue
        base_price = float(g._MARKET_PARAMS[item][0])
        if float(g._get(prices, item, 0) or 0) < base_price * g._PREEMPT_MIN_PRICE_RATIO:
            continue
        target = min(
            max(0, int(remaining.get(item, 0) or 0)),
            future_quantity,
            g._PREEMPT_MAX_BATCH,
            max(1, int(round(future_quantity * g._PREEMPT_FRACTION))),
        )
        if target <= 0 or len(market) >= 10:
            continue
        market.append(["SELL", item, target])
        remaining[item] = max(0, int(remaining.get(item, 0) or 0) - target)
        shifted[item] = target
    if shifted:
        action["market"] = market[:10]
        state["due_step"] = step + 1
        state["due"] = shifted
    return action


# ---- wiring ----------------------------------------------------------------
# NOTE: the preempt patch (_MOON._preempt_shift = _v12_preempt) is DISABLED:
# the patched preempt's extra market orders make moon_action != munib_action
# fire earlier and the portfolio switches to the munib route at step ~120
# instead of the moon at ~216 - a ~-7k/game regression measured on
# seed 90274697. The deltas are kept OFF by default; re-enable per delta
# (trim/arm/manip) after re-isolation in the clean (unpatched) context.
# _MOON._preempt_shift = _v12_preempt

_V12_BASE_AGENT = agent  # the v21-r1 base's agent (before the rebind below)


def _v12_agent(obs, configuration=None):
    action = _V12_BASE_AGENT(obs, configuration)
    if _V12_TRIM:
        action = _v12_trim_late_seed_buys(obs, action, _v12_step(obs))
    return action


agent = _v12_agent


def _kaggle_submission_entrypoint(obs, configuration=None):
    return _v12_agent(obs, configuration)
