"""v13 overlay: the wheat-buy hedge (post-wrapper on the v12's agent).

The market's WHEAT inventory is drained by every player's feed buys and never
refills, so the wheat price ratchets from its 25 base up to 45-54 late-game
(corpus: 44,968 buy orders paid 40.75 avg; late-game buys 45.69). The tapes
buy wheat at fixed feed-need steps regardless of the price.

The hedge: when the tape's action buys wheat AND the current wheat price is
cheap (inventory near/above equilibrium), buy EXTRA wheat now. The extra fills
the shed; the tape's later expensive buys then fail cleanly (shed-full) and
the herd eats the cheap stock instead. Saving = (dear - cheap) x hedge volume.

Safety:
  - the hedge only fires when the action already buys wheat (a feed-need step)
  - the extra order is appended only if the action has order-slot headroom
    (max_orders = 10; a failed hedge order aborts alone, never the tape's)
  - the volume is bounded by the shed's free space and a barn-wheat cap; the
    animal products live on the animals' tiles (max_held), not the shed, so
    the hedge cannot stall milk/wool harvesting
"""

_V13_HEDGE_ON = True
_V13_HEDGE_MAX = 18        # max extra wheat units per hedge fire
_V13_HEDGE_PRICE_CAP = 31  # only hedge while wheat price <= this
_V13_HEDGE_BARN_CAP = 55   # never hold more wheat than this in the shed
_V13_HEDGE_SHED_RESERVE = 20  # keep this much shed headroom free
_V13_SHED_CAP = 100        # ladder default shedCapacity


def _v13_step(obs):
    return int(obs.get("step", 0) or 0)


def _v13_shed_usage(obs):
    invs = (obs.get("private") or {}).get("inventories") or []
    total = 0
    wheat = 0
    for t in invs:
        if isinstance(t, dict):
            for k, v in t.items():
                if isinstance(v, (int, float)):
                    total += v
                    if k == "WHEAT":
                        wheat += v
    return total, wheat


def _v13_wheat_hedge(obs, action):
    m = action.get("market") or []
    if not m or len(m) >= _V13_HEDGE_ORDER_SLOTS:
        return action
    has_wheat_buy = False
    for o in m:
        if (
            isinstance(o, list)
            and len(o) >= 3
            and o[0] == "BUY_PRODUCT"
            and o[1] == "WHEAT"
        ):
            has_wheat_buy = True
            break
    if not has_wheat_buy:
        return action
    prices = (obs.get("market") or {}).get("prices") or {}
    wprice = prices.get("WHEAT")
    if not isinstance(wprice, (int, float)) or wprice > _V13_HEDGE_PRICE_CAP:
        return action
    total, wheat = _v13_shed_usage(obs)
    headroom = max(0, _V13_SHED_CAP - total - _V13_HEDGE_SHED_RESERVE)
    barn_room = max(0, _V13_HEDGE_BARN_CAP - wheat)
    extra = min(_V13_HEDGE_MAX, int(headroom), int(barn_room))
    if extra <= 0:
        return action
    out = dict(action)
    out["market"] = list(m) + [["BUY_PRODUCT", "WHEAT", extra]]
    return out


_V13_HEDGE_ORDER_SLOTS = 10

_V13_BASE_AGENT = agent  # the v12's agent (v21-r1 base + seed-trim)


def _v13_agent(obs, configuration=None):
    action = _V13_BASE_AGENT(obs, configuration)
    if _V13_HEDGE_ON and isinstance(action, dict):
        action = _v13_wheat_hedge(obs, action)
    return action


agent = _v13_agent


def _kaggle_submission_entrypoint(obs, configuration=None):
    return _v13_agent(obs, configuration)
