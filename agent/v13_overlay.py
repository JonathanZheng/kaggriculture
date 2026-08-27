"""v13 overlay: fert-sell-at-collection (post-wrapper on the v12's agent).

The FERTILIZER market is a pure-seller ratchet: everyone's animals collect
fert daily (COLLECT_FERTILIZER) and no one buys it, so the price slides
monotonically from ~100 down toward the floor as the game floods it
(corpus: end inventory excess +477, prices hitting 1). Measured on the v12
itself: its fert sells at 99 -> 53, but in ~24-step batches (18 units at a
time) because the tape sells on a fixed grid while collections are daily.
Every unit sold a few steps later is sold cheaper, and the held fert clogs
the shed.

The layer: when the action's farmer collects fertilizer AND the shed holds
fert AND the current price is still good, add a SELL FERTILIZER order for
the held amount at the same step. The tape's later scheduled fert sells then
fail cleanly (empty shed) and the net effect is the same total sold, earlier
= the higher prices.

Safety:
  - fires only on the collector steps (fert is present in the shed)
  - the order is appended only with slot headroom (max_orders = 10)
  - the quantity is exactly the shed's held fert (never oversells; a failed
    order aborts alone, never the tape's orders)
"""

_V13_FERT_ON = True
_V13_FERT_MIN_PRICE = 40   # only pull the fert sell while the price is decent
_V13_ORDER_SLOTS = 10


def _v13_shed_fert(obs):
    invs = (obs.get("private") or {}).get("inventories") or []
    held = 0
    for t in invs:
        if isinstance(t, dict):
            v = t.get("FERTILIZER", 0)
            if isinstance(v, (int, float)):
                held += v
    return held


def _v13_fert_sell_at_collect(obs, action):
    farmer = action.get("farmer") or []
    if not (isinstance(farmer, list) and "COLLECT_FERTILIZER" in farmer):
        return action
    m = action.get("market") or []
    if len(m) >= _V13_ORDER_SLOTS:
        return action
    prices = (obs.get("market") or {}).get("prices") or {}
    fert_price = prices.get("FERTILIZER")
    if not isinstance(fert_price, (int, float)) or fert_price < _V13_FERT_MIN_PRICE:
        return action
    held = _v13_shed_fert(obs)
    if held <= 0:
        return action
    out = dict(action)
    out["market"] = list(m) + [["SELL", "FERTILIZER", held]]
    return out


_V13_BASE_AGENT = agent  # the v12's agent (v21-r1 base + seed-trim)


def _v13_agent(obs, configuration=None):
    action = _V13_BASE_AGENT(obs, configuration)
    if isinstance(action, dict):
        if _V13_FERT_ON:
            action = _v13_fert_sell_at_collect(obs, action)
    return action


agent = _v13_agent


def _kaggle_submission_entrypoint(obs, configuration=None):
    return _v13_agent(obs, configuration)
