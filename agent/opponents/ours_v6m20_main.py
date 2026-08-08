"""Regression opponent — v6m20 responsive market policy (built 2026-08-08)."""
"""Kaggriculture candidate v6 — RESPONSIVE market policy (non-tape).

Provenance:
- Production plan: v22 719-step tape (kaitofukami "44/46 Strict-Future Top-30 |
  v22 Price Impact"; team roma episode 90473746 seat 0).
- Market layer: ResponsiveAgent (agent/responsive_lib.py) — every SELL is a
  forecast-driven decision (exact price function + town consumption + opponent
  sell model observed from market inventory deltas + hazard prior). Built
  2026-08-08 after analysis of 229 ladder replays: the top field runs fixed
  schedules (step-jaccard ~1.0) and does NOT time sells; this agent's edge is
  dump-aware timing + shed-overflow safety + emergency feed insurance.
- Engine target: kaggle-environments 1.32.6.
"""
"""Route-replay agent library for Kaggriculture.

Core design (validated against the 2026-08-07 top-meta notebooks):
- A 719-step action TAPE transcribed from a strong public replay.
- Tiny reactive wrappers: weed repair, hand alignment, shed-safe SELL clamping,
  price-impact SELL slot ranking (order-slot safety: never move non-SELL orders),
  terminal liquidation.
Everything is stdlib-only so it ships in the 100 MiB single-file submission.
"""
import copy
import math

# ---------------------------------------------------------------------------
# Market price function (transcribed from kaggriculture.py MARKET_PARAMS).
# ---------------------------------------------------------------------------
PRICE_FLOOR = 1
MARKET_I0 = 10_000

MARKET_PARAMS = {
    "WHEAT":      {"base":  25, "I0": MARKET_I0, "T": 400, "below_func": "sqrt",   "below_target": 0.80, "above_func": "log",    "above_target": 0.20},
    "CARROT":     {"base":  35, "I0": MARKET_I0, "T": 450, "below_func": "log",    "below_target": 0.20, "above_func": "sqrt",   "above_target": 0.70},
    "TOMATO":     {"base":  60, "I0": MARKET_I0, "T": 200, "below_func": "linear", "below_target": 0.40, "above_func": "sqrt",   "above_target": 0.60},
    "STRAWBERRY": {"base": 120, "I0": MARKET_I0, "T": 100, "below_func": "sqrt",   "below_target": 0.70, "above_func": "linear", "above_target": 1.60},
    "MELON":      {"base": 250, "I0": MARKET_I0, "T": 300, "below_func": "log",    "below_target": 0.20, "above_func": "sq",     "above_target": 3.60},
    "EGG":        {"base":  50, "I0": MARKET_I0, "T": 332, "below_func": "linear", "below_target": 0.40, "above_func": "log",    "above_target": 0.20},
    "MILK":       {"base": 160, "I0": MARKET_I0, "T": 122, "below_func": "sqrt",   "below_target": 0.60, "above_func": "linear", "above_target": 1.60},
    "WOOL":       {"base": 200, "I0": MARKET_I0, "T": 105, "below_func": "log",    "below_target": 0.20, "above_func": "sq",     "above_target": 3.20},
    "FERTILIZER": {"base": 100, "I0": MARKET_I0, "T": 200, "below_func": "linear", "below_target": 0.40, "above_func": "linear", "above_target": 0.40},
}


def _shape(f, x):
    x = max(0.0, x)
    if f == "linear":
        return x
    if f == "sq":
        return x * x
    if f == "sqrt":
        return math.sqrt(x)
    if f == "log":
        return math.log(1.0 + x)
    return x


def market_price(item, inventory, params=None):
    """Exact quote (both sides of equilibrium), matching the engine's function."""
    p = (params or MARKET_PARAMS)[item]
    base, I0, T = p["base"], p["I0"], p["T"]
    if inventory < I0:
        f = p["below_func"]
        amp = p["below_target"] * base / _shape(f, T)
        price = base + amp * _shape(f, I0 - inventory)
    else:
        f = p["above_func"]
        amp = p["above_target"] * base / _shape(f, T)
        price = base - amp * _shape(f, inventory - I0)
    return max(PRICE_FLOOR, int(round(price)))


def sell_impact(item, quantity, inventory):
    """I = q * max(0, p(s) - p(s+q)) — self-induced quote damage of one order."""
    p0 = market_price(item, inventory)
    p1 = market_price(item, inventory + max(0, quantity))
    return quantity * max(0, p0 - p1)


# Item unit costs (from kaggriculture.py CROPS / ANIMALS tables)
_ITEM_COST = {
    "WHEAT": 10, "CARROT": 20, "TOMATO": 50, "STRAWBERRY": 100, "MELON": 80,
    "COW": 400, "SHEEP": 500, "GOOSE": 300,
}


def _item_cost(item, qty):
    return max(0, int(qty or 0)) * _ITEM_COST.get(item, 10 ** 9)


# ---------------------------------------------------------------------------
# Tape extraction
# ---------------------------------------------------------------------------
def extract_tape(steps, seat):
    """steps: list of [seat0_state, seat1_state]; returns 719-entry action tape."""
    tape = []
    for t in range(min(len(steps), 719)):
        state = steps[t][seat]
        action = (state or {}).get("action") or {}
        tape.append({
            "farmer": list(action.get("farmer") or ["PASS"]),
            "hands": [list(h or ["PASS"]) for h in (action.get("hands") or [])],
            "market": [list(o) for o in (action.get("market") or [])],
        })
    return tape


# ---------------------------------------------------------------------------
# Reactive wrappers
# ---------------------------------------------------------------------------
def _get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _step(obs):
    value = _get(obs, "step", 0)
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _farm(obs):
    seat = 1 if int(_get(obs, "player", 0) or 0) == 1 else 0
    farms = _get(obs, "farms", []) or []
    return seat, farms[seat] if seat < len(farms) else {}


def _tile_at(farm, position):
    try:
        x, y = int(position[0]), int(position[1])
        return (_get(farm, "tiles", []) or [])[y][x]
    except (IndexError, TypeError, ValueError):
        return "LOCKED"


def _shed_access(size):
    half = size // 2
    return {(half - 1, half - 1), (half, half - 1), (half - 1, half), (half, half)}


def _projected_shed(obs, action):
    """Shed contents after this turn's DROP/PLACE actions (best-effort)."""
    _seat, farm = _farm(obs)
    private = _get(obs, "private", {}) or {}
    projected = {
        key: max(0, int(value or 0))
        for key, value in dict(_get(private, "shed", {}) or {}).items()
    }
    inventories = list(_get(private, "inventories", []) or [])
    positions = [_get(farm, "farmer", [0, 0])] + [h for h in (_get(farm, "hands", []) or [])]
    actions = [action.get("farmer", ["PASS"])] + [h for h in (action.get("hands") or [])]
    tiles = list(_get(farm, "tiles", []) or [])
    access = _shed_access(len(tiles) or 10)
    for index, unit_action in enumerate(actions):
        if index >= len(positions) or index >= len(inventories):
            continue
        position = positions[index]
        if not isinstance(position, (list, tuple)) or len(position) < 2:
            continue
        x, y = int(position[0]), int(position[1])
        if (x, y) not in access or not (0 <= y < len(tiles) and 0 <= x < len(tiles[y])):
            continue
        inventory = {
            key: max(0, int(value or 0))
            for key, value in dict(inventories[index] or {}).items()
        }
        if unit_action and unit_action[0] == "DROP":
            deposits = inventory.items()
        elif unit_action and unit_action[0] == "PLACE" and len(unit_action) >= 2:
            item = unit_action[1]
            tile = tiles[y][x]
            structure = {"COW": "PASTURE", "SHEEP": "PASTURE", "GOOSE": "COOP"}.get(item)
            if structure and isinstance(tile, dict) and tile.get("kind") == structure and not tile.get("animal"):
                continue
            try:
                requested = int(unit_action[2]) if len(unit_action) >= 3 else 1
            except (TypeError, ValueError):
                continue
            deposits = ((item, min(max(0, requested), inventory.get(item, 0))),)
        else:
            continue
        for item, quantity in deposits:
            room = max(0, 100 - sum(projected.values()))
            amount = min(max(0, int(quantity or 0)), room)
            if amount:
                projected[item] = projected.get(item, 0) + amount
    return projected


def _align_hands(action, obs):
    action = copy.deepcopy(action)
    _seat, farm = _farm(obs)
    expected = len(_get(farm, "hands", []) or [])
    hands = list(action.get("hands") or [])
    if len(hands) < expected:
        hands.extend([["PASS"] for _ in range(expected - len(hands))])
    action["hands"] = [list(h or ["PASS"]) for h in hands[:expected]]
    return action


def _safe_market(obs, action):
    """Clamp every SELL quantity to what the shed can actually cover."""
    action = _align_hands(action, obs)
    remaining = _projected_shed(obs, action)
    market = []
    for raw in action.get("market", []) or []:
        order = list(raw)
        if len(order) >= 3 and order[0] == "SELL":
            item = order[1]
            try:
                requested = max(0, int(order[2]))
            except (TypeError, ValueError):
                requested = 0
            quantity = min(requested, max(0, int(remaining.get(item, 0) or 0)))
            if quantity <= 0:
                continue
            order[2] = quantity
            remaining[item] = max(0, int(remaining.get(item, 0) or 0) - quantity)
        market.append(order)
    action["market"] = market[:10]
    return action


def _impact_rank(obs, action):
    """Reorder ONLY the SELL slots by self-induced price impact, descending.

    Order-slot safety contract: non-SELL orders keep their exact positions;
    no order is created, resized, or removed. Market orders resolve
    index-by-index across both players, so slot order is worth real money.
    p0 uses the OBSERVED price (scarcity-side premium included) — matches the
    v22 artifact's key; recomputing from inventory alone understates impact
    when inventory sits below I0.
    """
    action = _align_hands(action, obs)
    market = list(action.get("market") or [])
    inventory = dict(_get(_get(obs, "market", {}) or {}, "inventory", {}) or {})
    prices = dict(_get(_get(obs, "market", {}) or {}, "prices", {}) or {})
    sell_indexes = [i for i, o in enumerate(market) if len(o) >= 3 and o[0] == "SELL"]
    if len(sell_indexes) < 2:
        return action
    sells = []
    for i in sell_indexes:
        order = market[i]
        item = order[1]
        try:
            qty = max(0, int(order[2]))
        except (TypeError, ValueError):
            qty = 0
        inv = max(0, int(inventory.get(item, MARKET_I0) or MARKET_I0))
        p0 = float(prices.get(item, market_price(item, inv)) or 0)
        p1 = market_price(item, inv + qty)
        sells.append((qty * max(0, p0 - p1), i, order))
    sells.sort(key=lambda t: (-t[0], t[1]))
    for new_pos, (impact, old_i, order) in enumerate(sells):
        market[sell_indexes[new_pos]] = order
    action["market"] = market[:10]
    return action


def _terminal_liquidate(obs, action):
    """Last step: sell everything left in the shed, price-sorted, capped at 10 orders."""
    action = _align_hands(action, obs)
    shed = _projected_shed(obs, action)
    existing = [list(o) for o in (action.get("market") or []) if o]
    existing_sell = {o[1] for o in existing if len(o) >= 3 and o[0] == "SELL"}
    prices = _get(_get(obs, "market", {}) or {}, "prices", {}) or {}
    rows = []
    for item, quantity in shed.items():
        quantity = max(0, int(quantity or 0))
        if quantity > 0 and item not in existing_sell:
            rows.append((float(prices.get(item, 1) or 1), -len(rows), item, quantity))
    rows.sort(reverse=True)
    action["market"] = existing + [["SELL", item, quantity] for _, _, item, quantity in rows]
    action["market"] = action["market"][:10]
    return action


# ---------------------------------------------------------------------------
# Premium-SELL hazard preemption (boatlee's v13-r3 mechanism, reimplemented)
# ---------------------------------------------------------------------------
PREMIUM = ("STRAWBERRY", "MELON", "MILK", "WOOL")

# Engine constants (from kaggriculture.py) for the day-plan price forecast.
SHOPS = {
    "BAKERY":         ["EGG", "WHEAT"],
    "PIZZA_SHOP":     ["MILK", "TOMATO", "WHEAT"],
    "BRUNCH_SPOT":    ["EGG", "WHEAT", "STRAWBERRY"],
    "YARN_STORE":     ["WOOL"],
    "ICE_CREAM_SHOP": ["STRAWBERRY", "MILK", "WHEAT"],
    "PET_CAFE":       ["CARROT"],
    "SMOOTHIE_SHOP":  ["STRAWBERRY", "MILK"],
    "FARMERS_MARKET": ["WHEAT", "CARROT", "TOMATO", "STRAWBERRY"],
}
TOWN_CENTER_PRODUCTS = [p for p in MARKET_PARAMS if p != "FERTILIZER"]
TURNS_PER_DAY = 24
SHOP_INTERVAL = 4
CENTER_INTERVAL = 24  # 1.32.6: town center consumes 1/item every 24 steps (was 12)


def _town_consumption_per_step(obs, step, horizon):
    """Expected town inventory consumption per item over steps (step, step+horizon).
    Shops consume every SHOP_INTERVAL, town center 1/item every CENTER_INTERVAL
    (1.32.6 — no day-scaled multiplier). unlocked_shops may list a shop more
    than once (drawn with replacement); each instance consumes independently."""
    town = _get(obs, "town", {}) or {}
    shops = list(_get(town, "unlocked_shops", []) or [])
    per_item = {}
    for s in range(1, horizon + 1):
        if (step + s) % SHOP_INTERVAL == 0:
            for shop in shops:
                products = SHOPS.get(shop, [])
                mult = 2 if len(products) == 1 else 1
                for item in products:
                    per_item[item] = per_item.get(item, 0) + mult
        if (step + s) % CENTER_INTERVAL == 0:
            for item in TOWN_CENTER_PRODUCTS:
                per_item[item] = per_item.get(item, 0) + 1
    return per_item


def _public_signature(farm):
    counts = {key: 0 for key in (
        "WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON",
        "COW", "SHEEP", "GOOSE", "PASTURE", "COOP", "WEED",
    )}
    for row in (_get(farm, "tiles", []) or []):
        for tile in row if isinstance(row, list) else [row]:
            if not isinstance(tile, dict):
                continue
            for field in ("crop", "animal", "kind"):
                value = str(tile.get(field, "")).upper()
                if value in counts:
                    counts[value] += 1
                    break
    return (
        len(_get(farm, "hands", []) or []),
        len(_get(farm, "unlocked_quadrants", []) or []),
        tuple(counts[key] for key in sorted(counts)),
    )


def _clone_distance(obs):
    farms = list(_get(obs, "farms", []) or [])
    if len(farms) < 2:
        return 10 ** 9
    left, right = _public_signature(farms[0]), _public_signature(farms[1])
    return (
        abs(left[0] - right[0])
        + 3 * abs(left[1] - right[1])
        + sum(abs(a - b) for a, b in zip(left[2], right[2]))
    )


def _preempt_defaults():
    return {
        "preempt": False, "hazard": None,
        "preempt_threshold": 0.5, "preempt_fraction": 2.0,
        "preempt_max_batch": 30, "preempt_cooldown": 1,
        "preempt_start": 120, "preempt_stop": 680,
        "preempt_max_clone_distance": 6,
    }


# ---------------------------------------------------------------------------
# Route agent factory
# ---------------------------------------------------------------------------
class RouteAgent:
    """Replays a tape with the reactive wrappers applied in the field-proven order.

    Upgrades over the raw notebook wrappers:
    - buy-retry: failed scheduled BUY_ANIMAL/BUY_SEED orders are re-issued on
      later steps when cash allows (fixes the cash-cascade failure mode).
    - weed-under-actor repair: PASS slots on a weed tile become DIG (zero
      movement — moving actors invalidates the tape, per boatlee's negative
      result).
    """

    def __init__(self, tape, impact=True, terminal=True, retry_buys=False,
                 safe_market=True, weed_sweep=True, water_repair=True,
                 feed_repair=True, feed_insurance=True, preempt=False,
                 hazard=None, preempt_threshold=0.5, preempt_fraction=2.0,
                 preempt_max_batch=30, preempt_cooldown=1, preempt_start=120,
                 preempt_stop=680, preempt_max_clone_distance=6,
                 dayplan=False, dayplan_horizon=12, dayplan_margin=0.05):
        self.tape = tape
        self.impact = impact
        self.terminal = terminal
        self.retry_buys = retry_buys
        self.safe_market = safe_market
        self.weed_sweep = weed_sweep
        self.water_repair = water_repair
        self.feed_repair = feed_repair
        self.feed_insurance = feed_insurance
        self.preempt = preempt
        self.hazard = hazard or {}
        self.preempt_threshold = preempt_threshold
        self.preempt_fraction = preempt_fraction
        self.preempt_max_batch = preempt_max_batch
        self.preempt_cooldown = preempt_cooldown
        self.preempt_start = preempt_start
        self.preempt_stop = preempt_stop
        self.preempt_max_clone_distance = preempt_max_clone_distance
        self.dayplan = dayplan
        self.dayplan_horizon = dayplan_horizon
        self.dayplan_margin = dayplan_margin
        self._weed = {0: {"last": -1, "active": {}}, 1: {"last": -1, "active": {}}}
        self._pending = {0: {}, 1: {}}  # seat -> {item: qty}
        self._shift = {0: {"due_step": -1, "due": {}, "last_preempt": -10 ** 9},
                       1: {"due_step": -1, "due": {}, "last_preempt": -10 ** 9}}
        self._name = "route"

    def _trace(self, step, actor):
        t = min(max(0, step), len(self.tape) - 1)
        action = self.tape[t] or {}
        if actor == "farmer":
            return list(action.get("farmer") or ["PASS"])
        hands = action.get("hands") or []
        return list(hands[actor] if actor < len(hands) else ["PASS"])

    def _weed_repair(self, obs, action, step):
        action = _align_hands(action, obs)
        seat, farm = _farm(obs)
        game = self._weed[seat]
        if step == 0 or step < int(game.get("last", -1)):
            game = {"last": step, "active": {}}
            self._weed[seat] = game
        game["last"] = step
        positions = [_get(farm, "farmer")] + [h for h in (_get(farm, "hands", []) or [])]
        unit_actions = [action.get("farmer", ["PASS"])] + [h for h in (action.get("hands") or [])]
        active = game["active"]

        for actor, tx in list(active.items()):
            index = 0 if actor == "farmer" else int(actor) + 1
            if index >= len(unit_actions):
                active.pop(actor, None)
                continue
            age = step - int(tx["start"])
            if age == 1:
                unit_actions[index] = list(tx["intended"])
            elif 2 <= age <= 3:
                unit_actions[index] = self._trace(step - 1, actor)
            else:
                active.pop(actor, None)

        for index, (position, intended) in enumerate(zip(positions, unit_actions)):
            actor = "farmer" if index == 0 else index - 1
            if actor in active or not isinstance(intended, list) or not intended:
                continue
            if intended[0] in ("BUILD_PASTURE", "BUILD_COOP", "PLANT"):
                tile = _tile_at(farm, position)
                if isinstance(tile, dict) and tile.get("kind") == "WEED":
                    active[actor] = {"start": step, "intended": list(intended)}
                    unit_actions[index] = ["DIG"]
                    continue
            # zero-movement idle-slot repair: WATER > FEED > DIG (priority order)
            if intended[0] == "PASS":
                tile = _tile_at(farm, position)
                if isinstance(tile, dict):
                    if self.water_repair and tile.get("kind") == "PLANT" and not tile.get("watered_today"):
                        unit_actions[index] = ["WATER"]
                        continue
                    if self.feed_repair and tile.get("animal") and not tile.get("fed_today"):
                        unit_actions[index] = ["FEED"]
                        continue
                    if self.weed_sweep and tile.get("kind") == "WEED":
                        unit_actions[index] = ["DIG"]
                        continue

        action["farmer"] = unit_actions[0] if unit_actions else ["PASS"]
        action["hands"] = unit_actions[1:]
        return _align_hands(action, obs)

    def _feed_insurance(self, obs, action, step):
        """Market-side insurance: if any animal is going hungry and wheat is
        short, buy feed now (bounded, respects the 10-order cap and money)."""
        if not self.feed_insurance:
            return action
        _seat, farm = _farm(obs)
        money = int(_get(farm, "money", 0) or 0)
        tiles = list(_get(farm, "tiles", []) or [])
        hungry = 0
        for row in tiles:
            for tile in row if isinstance(row, list) else [row]:
                if isinstance(tile, dict) and tile.get("animal") and int(tile.get("consecutive_unfed") or 0) >= 1:
                    hungry += 1
        if hungry <= 0:
            return action
        private = _get(obs, "private", {}) or {}
        shed_wheat = int(_get(_get(private, "shed", {}) or {}, "WHEAT", 0) or 0)
        inv_wheat = 0
        for inv in (_get(private, "inventories", []) or []):
            inv_wheat += int(_get(inv or {}, "WHEAT", 0) or 0)
        shortage = max(0, hungry - shed_wheat - inv_wheat)
        if shortage <= 0:
            return action
        cost = shortage * MARKET_PARAMS["WHEAT"]["base"]
        if money < cost:
            return action
        market = list(action.get("market") or [])
        if len(market) >= 10:
            return action
        market.append(["BUY_PRODUCT", "WHEAT", shortage])
        action["market"] = market[:10]
        return action

    def _retry_buys(self, obs, action, step):
        """Re-issue failed scheduled buys when cash allows."""
        if not self.retry_buys:
            return action
        seat, farm = _farm(obs)
        money = int(_get(farm, "money", 0) or 0)
        market = list(action.get("market") or [])
        pending = self._pending[seat]
        # collect this step's buy orders (they are issued fresh each step)
        this_step_buys = {}
        for o in market:
            if len(o) >= 3 and o[0] in ("BUY_ANIMAL", "BUY_SEED"):
                this_step_buys[o[1]] = this_step_buys.get(o[1], 0) + max(0, int(o[2]))
        # if tape orders are unaffordable, queue them for retry
        for item, qty in this_step_buys.items():
            cost = _item_cost(item, qty)
            if cost > money:
                pending[item] = max(pending.get(item, 0), qty)
        # re-issue queued buys if affordable (only items not already ordered this step)
        if pending and len(market) < 10:
            to_issue = []
            for item, qty in list(pending.items()):
                if item in this_step_buys:
                    continue
                cost = _item_cost(item, qty)
                if cost <= money:
                    to_issue.append((item, qty))
            for item, qty in to_issue:
                market.append(["BUY_ANIMAL" if item in ("COW", "SHEEP", "GOOSE") else "BUY_SEED", item, qty])
                money -= _item_cost(item, qty)
                del pending[item]
        if len(market) > 10:
            market = market[:10]
        action["market"] = market
        return action

    def _shift_state(self, obs, step):
        seat = 1 if int(_get(obs, "player", 0) or 0) == 1 else 0
        state = self._shift[seat]
        if step == 0 or step < int(state.get("last_step", -1)):
            state = {"last_step": step, "due_step": -1, "due": {},
                     "last_preempt": -10 ** 9}
            self._shift[seat] = state
        state["last_step"] = step
        return state

    def _future_base_sells(self, step):
        if step + 1 >= len(self.tape):
            return {}
        result = {}
        for raw in (self.tape[step + 1].get("market") or []):
            if len(raw) >= 3 and raw[0] == "SELL" and raw[1] in PREMIUM:
                result[raw[1]] = result.get(raw[1], 0) + max(0, int(raw[2]))
        return result

    def _repay_shift(self, obs, action, step):
        """Remove quantities sold one turn early from the scheduled SELL tape."""
        state = self._shift_state(obs, step)
        if int(state.get("due_step", -1)) != step:
            if int(state.get("due_step", -1)) < step:
                state["due_step"], state["due"] = -1, {}
            return action
        due = {item: max(0, int(q)) for item, q in dict(state.get("due") or {}).items()}
        market = []
        for raw in action.get("market", []) or []:
            order = list(raw)
            if len(order) >= 3 and order[0] == "SELL" and due.get(order[1], 0) > 0:
                item = order[1]
                try:
                    requested = max(0, int(order[2]))
                except (TypeError, ValueError):
                    requested = 0
                reduction = min(requested, due[item])
                requested -= reduction
                due[item] -= reduction
                if requested <= 0:
                    continue
                order[2] = requested
            market.append(order)
        action["market"] = market
        state["due_step"], state["due"] = -1, {}
        return action

    def _remaining_shed(self, obs, action):
        remaining = _projected_shed(obs, action)
        for raw in action.get("market", []) or []:
            if len(raw) >= 3 and raw[0] == "SELL":
                item = raw[1]
                try:
                    qty = max(0, int(raw[2]))
                except (TypeError, ValueError):
                    qty = 0
                remaining[item] = max(0, int(remaining.get(item, 0) or 0) - qty)
        return remaining

    def _preempt_shift(self, obs, action, step):
        """Shift a bounded part of the next scheduled premium SELL one turn
        earlier, when the hazard table predicts an opponent premium dump at
        step+1 and the farms look clone-like (same production basin)."""
        if not self.preempt:
            return action
        if not (self.preempt_start <= step < self.preempt_stop):
            return action
        state = self._shift_state(obs, step)
        if state.get("due") or step - int(state.get("last_preempt", -10 ** 9)) < self.preempt_cooldown:
            return action
        if _clone_distance(obs) > self.preempt_max_clone_distance:
            return action
        future_base = self._future_base_sells(step)
        if not future_base:
            return action
        hazards = {
            row[0]: row for row in (self.hazard.get(str(step + 1), []) or [])
            if row[0] in PREMIUM and float(row[1]) >= self.preempt_threshold
        }
        if not hazards:
            return action

        action = _safe_market(obs, action)
        market = list(action.get("market") or [])
        remaining = self._remaining_shed(obs, action)
        shifted = {}
        for item in PREMIUM:
            row = hazards.get(item)
            if row is None:
                continue
            target = min(
                max(0, int(remaining.get(item, 0) or 0)),
                max(0, int(future_base.get(item, 0) or 0)),
                self.preempt_max_batch,
                max(1, int(round(float(row[2]) * self.preempt_fraction))),
            )
            if target <= 0:
                continue
            existing_index = next(
                (index for index, order in enumerate(market)
                 if len(order) >= 3 and order[0] == "SELL" and order[1] == item),
                None,
            )
            if existing_index is not None:
                market[existing_index][2] = int(market[existing_index][2]) + target
            elif len(market) < 10:
                # target is an opponent SELL on the *next* turn: appending keeps
                # the tape's same-turn SELL priority (prepending could let the
                # opponent beat an existing high-value order even when totals
                # are unchanged).
                market.append(["SELL", item, target])
            else:
                continue
            remaining[item] = max(0, int(remaining.get(item, 0) or 0) - target)
            shifted[item] = target
        if shifted:
            action["market"] = market[:10]
            state["due_step"] = step + 1
            state["due"] = shifted
            state["last_preempt"] = step
        return action

    def _future_opp_sells(self, step, horizon):
        """Expected opponent premium sells over (step, step+horizon] from the
        hazard prior (probability * median quantity per step)."""
        opp = {}
        for s in range(1, horizon + 1):
            for row in (self.hazard.get(str(step + s), []) or []):
                if row[0] in PREMIUM:
                    opp[row[0]] = opp.get(row[0], 0) + float(row[1]) * float(row[2])
        return opp

    def _dayplan_shift(self, obs, action, step):
        """Generalized preemption over a multi-step horizon: when the price
        trajectory (exact price fn + town demand + our planned sells + hazard
        prior) says the first planned premium SELL would clear at a
        meaningfully worse price than now, shift a bounded quantity of it to
        the current step (repayed at the planned slot)."""
        if not self.dayplan:
            return action
        if not (self.preempt_start <= step < self.preempt_stop):
            return action
        state = self._shift_state(obs, step)
        if state.get("due") or step - int(state.get("last_preempt", -10 ** 9)) < self.preempt_cooldown:
            return action
        horizon = max(1, min(int(self.dayplan_horizon), 719 - step - 1))
        market_state = _get(obs, "market", {}) or {}
        inventory = {k: max(0, int(v or 0)) for k, v in
                     dict(_get(market_state, "inventory", {}) or {}).items()}
        prices = _get(market_state, "prices", {}) or {}
        consumption = _town_consumption_per_step(obs, step, horizon)
        opp_expected = self._future_opp_sells(step, horizon)

        planned = {}   # item -> {"qty_at_first": qty on first planned step, "first": step}
        for s in range(1, horizon + 1):
            t = min(step + s, len(self.tape) - 1)
            for order in (self.tape[t].get("market") or []):
                if len(order) >= 3 and order[0] == "SELL" and order[1] in PREMIUM:
                    qty = max(0, int(order[2]))
                    if qty <= 0:
                        continue
                    if order[1] in planned:
                        planned[order[1]]["qty_at_first"] += qty
                    else:
                        planned[order[1]] = {"qty_at_first": qty, "first": step + s}
        if not planned:
            return action
        if _clone_distance(obs) > self.preempt_max_clone_distance:
            return action

        # shift only items whose first planned step is the earliest one —
        # the repay bookkeeping is a single (due_step, due) pair, so shifting
        # items at different future steps would oversell (repay only hits the
        # earliest step and the rest would never be repaid).
        due_step = min(plan["first"] for plan in planned.values())
        due_items = {item: plan for item, plan in planned.items()
                     if plan["first"] == due_step}
        if not due_items:
            return action

        action = _safe_market(obs, action)
        market = list(action.get("market") or [])
        remaining = self._remaining_shed(obs, action)
        shifted = {}
        for item, plan in due_items.items():
            inv_now = int(inventory.get(item, MARKET_I0) or MARKET_I0)
            p_now = float(prices.get(item, market_price(item, inv_now)) or 0)
            if p_now <= 1:
                continue
            first = plan["first"]
            inv_future = inv_now + consumption.get(item, 0) + opp_expected.get(item, 0)
            for s in range(1, min(first, horizon) + 1):
                t = min(step + s, len(self.tape) - 1)
                for order in (self.tape[t].get("market") or []):
                    if (len(order) >= 3 and order[0] == "SELL"
                            and order[1] == item and s < first):
                        inv_future += max(0, int(order[2]))
            p_future = market_price(item, inv_future)
            if p_now - p_future < self.dayplan_margin * p_now:
                continue
            target = min(
                max(0, int(remaining.get(item, 0) or 0)),
                plan["qty_at_first"],
                self.preempt_max_batch,
            )
            if target <= 0:
                continue
            existing_index = next(
                (index for index, order in enumerate(market)
                 if len(order) >= 3 and order[0] == "SELL" and order[1] == item),
                None,
            )
            if existing_index is not None:
                market[existing_index][2] = int(market[existing_index][2]) + target
            elif len(market) < 10:
                market.append(["SELL", item, target])
            else:
                continue
            remaining[item] = max(0, int(remaining.get(item, 0) or 0) - target)
            shifted[item] = target
        if shifted:
            action["market"] = market[:10]
            state["due_step"] = due_step
            state["due"] = shifted
            state["last_preempt"] = step
        return action

    def __call__(self, obs):
        try:
            step = _step(obs)
            t = min(max(0, step), len(self.tape) - 1)
            action = copy.deepcopy(self.tape[t])
            action = self._weed_repair(obs, action, step)
            action = self._feed_insurance(obs, action, step)
            if self.safe_market:
                action = _safe_market(obs, action)
            action = self._retry_buys(obs, action, step)
            action = self._repay_shift(obs, action, step)
            if self.impact:
                action = _impact_rank(obs, action)
                if self.safe_market:
                    action = _safe_market(obs, action)
            action = self._preempt_shift(obs, action, step)
            action = self._dayplan_shift(obs, action, step)
            if self.safe_market:
                action = _safe_market(obs, action)
            if self.terminal and step >= len(self.tape) - 1:
                action = _terminal_liquidate(obs, action)
            return _align_hands(action, obs)
        except Exception:
            _seat, farm = _farm(obs)
            return {
                "farmer": ["PASS"],
                "hands": [["PASS"] for _ in (_get(farm, "hands", []) or [])],
                "market": [],
            }


class ReplayAgent:
    """Plays a recorded tape verbatim (no wrappers) — strict-future opponents."""

    def __init__(self, tape):
        self.tape = tape
        self._name = "replay"

    def __call__(self, obs):
        step = _step(obs)
        t = min(max(0, step), len(self.tape) - 1)
        return copy.deepcopy(self.tape[t])
"""ResponsiveAgent — the non-tape market policy.

Field analysis (2026-08-08, 229 ladder replays) showed the top-20 runs
fixed-schedule tape agents: identical sell schedules every game (step-jaccard
~1.0), identical quantities regardless of unlocked-shop demand, sells hit
whatever price exists, zero dump avoidance. The only reactive elements in the
field are state-driven (drip feed buying, Seb's state-conditioned production).

ResponsiveAgent keeps the proven v22 production plan (farmer/hands actions,
seed/animal/hire buys AND the scheduled sells) and adds a responsive market
overlay that never suppresses the plan:

1. EARLY-SHIFT ONLY, ADDITIVE: a scheduled sell always fires (floor == tape).
   On top of it, when the forecast says the price after our sale now is >=
   the best future price * (1 + margin), we sell part of a scheduled sell one
   turn (or several) early. The early quantity is repaid at the scheduled
   step (per-item due bookkeeping), so we never oversell.
2. OPPONENT MODEL (observed): opponent sells per step are estimated from
   market inventory deltas (opp_sold = -dInv - town consumption - our sells)
   and feed the forecast — an opponent dump (hazard table OR learned in-game)
   lowers expected future prices, so we sell before their dump.
3. SHED-OVERFLOW SAFETY: if the shed approaches capacity, force-sell the
   excess (lowest value first) regardless of forecast — the plan's drip sells
   normally guarantee this; our early shifts must not break it.
4. Feed: tape's drip wheat buys + emergency insurance (unchanged).

Stdlib-only; ships in the 100 MiB single-file submission.
"""
import copy


DEFAULT_MARGIN = 0.05
DEFAULT_HORIZON = 24
DEFAULT_OPP_WINDOW = 6
DEFAULT_OPP_DUMP_UNITS = 10
EARLY_COOLDOWN = 3
SHED_ALERT = 90
SHED_TARGET = 80
ALL_ITEMS = tuple(MARKET_PARAMS.keys())


class ResponsiveAgent(RouteAgent):
    """Tape production skeleton + forecast-driven responsive sell overlay."""

    def __init__(self, tape, hazard=None, impact=True, terminal=True,
                 feed_insurance=True, sell_margin=DEFAULT_MARGIN,
                 sell_horizon=DEFAULT_HORIZON, opp_window=DEFAULT_OPP_WINDOW,
                 opp_dump_units=DEFAULT_OPP_DUMP_UNITS, shift_window=None):
        super().__init__(tape, impact=impact, terminal=terminal,
                         safe_market=True, weed_sweep=True, water_repair=True,
                         feed_repair=True, feed_insurance=feed_insurance,
                         retry_buys=False, preempt=False, dayplan=False,
                         hazard=hazard)
        self.sell_margin = sell_margin
        self.sell_horizon = sell_horizon
        self.opp_window = opp_window
        self.opp_dump_units = opp_dump_units
        self.shift_window = shift_window  # None=forecast mode; N=dump-window mode
        self._opp = {0: self._fresh_opp(), 1: self._fresh_opp()}
        self._early = {0: {}, 1: {}}   # seat -> item -> {qty, due_step, last}
        self._last_action = {0: None, 1: None}
        self._last_shed = {0: None, 1: None}

    @staticmethod
    def _fresh_opp():
        return {
            "last_step": -1,
            "sold": {},       # item -> {step: estimated opponent units sold}
            "prev_inv": {},   # item -> market inventory at previous step
        }

    # ------------------------------------------------------------------
    # Opponent sell model (observed, from market inventory deltas)
    # ------------------------------------------------------------------
    def _seat(self, obs):
        return 1 if int(_get(obs, "player", 0) or 0) == 1 else 0

    def _consumption_at(self, obs, step):
        """Deterministic town consumption during exactly `step` (engine order:
        actions at s, then market, then town consume at s)."""
        per_item = {}
        if step % SHOP_INTERVAL == 0:
            for shop in (_get(_get(obs, "town", {}) or {}, "unlocked_shops", []) or []):
                products = SHOPS.get(shop, [])
                mult = 2 if len(products) == 1 else 1
                for item in products:
                    per_item[item] = per_item.get(item, 0) + mult
        if step % CENTER_INTERVAL == 0:
            for item in TOWN_CENTER_PRODUCTS:
                per_item[item] = per_item.get(item, 0) + 1
        return per_item

    def _our_sold_last_step(self, obs, step, seat):
        """Units we actually sold during step-1 (best effort, clamped)."""
        if step <= 0:
            return {}
        action = self._last_action[seat]
        remaining = self._last_shed[seat]
        if not action or remaining is None:
            return {}
        sold = {}
        for order in action.get("market", []) or []:
            if len(order) >= 3 and order[0] == "SELL":
                item = order[1]
                try:
                    qty = max(0, int(order[2]))
                except (TypeError, ValueError):
                    continue
                capped = min(qty, max(0, int(remaining.get(item, 0) or 0)))
                if capped > 0:
                    sold[item] = sold.get(item, 0) + capped
                    remaining[item] = max(0, int(remaining.get(item, 0) or 0) - capped)
        return sold

    def _update_opp(self, obs, step):
        """Estimate opponent sells at step-1 from the inventory delta."""
        seat = self._seat(obs)
        state = self._opp[seat]
        if step == 0 or step < int(state.get("last_step", -1)):
            self._opp[seat] = self._fresh_opp()
            state = self._opp[seat]
            state["last_step"] = 0
            return
        market_state = _get(obs, "market", {}) or {}
        inv_now = {k: max(0, int(v or 0)) for k, v in
                   dict(_get(market_state, "inventory", {}) or {}).items()}
        prev = state.get("prev_inv") or {}
        last_step = int(state.get("last_step", -1))
        our_sold = self._our_sold_last_step(obs, step, seat)
        consumption = self._consumption_at(obs, last_step)
        for item, prev_qty in prev.items():
            now_qty = inv_now.get(item, 0)
            if now_qty >= prev_qty:
                continue
            opp = max(0, prev_qty - now_qty - consumption.get(item, 0)
                      - our_sold.get(item, 0))
            if opp > 0:
                state["sold"].setdefault(item, {})[last_step] = opp
        state["prev_inv"] = inv_now
        state["last_step"] = step

    def _opp_recent_sells(self, obs, step, item, window=None):
        state = self._opp[self._seat(obs)]
        window = window or self.opp_window
        sold = state.get("sold", {}).get(item, {})
        total = count = 0
        for s, qty in sold.items():
            if step - window < s <= step:
                total += qty
                count += 1
        return total, count

    def _opp_dumping(self, obs, step, item):
        total, _count = self._opp_recent_sells(obs, step, item, window=2)
        return total >= self.opp_dump_units

    def _opp_expected_inc(self, obs, step, item, horizon):
        """Per-step expected opponent sells of item: observed-model mean rate
        + hazard prior rows (prob * median qty) at each future step."""
        state = self._opp[self._seat(obs)]
        sold = state.get("sold", {}).get(item, {})
        recent = [q for s, q in sold.items() if step - self.opp_window < s <= step]
        mean_rate = sum(recent) / len(recent) if recent else 0.0
        out = {}
        for s in range(1, horizon + 1):
            inc = mean_rate
            for row in (self.hazard.get(str(step + s), []) or []):
                if row[0] == item:
                    inc += float(row[1]) * float(row[2])
            out[s] = inc
        return out

    # ------------------------------------------------------------------
    # Planned future sells from the tape
    # ------------------------------------------------------------------
    def _next_planned_sells(self, step, horizon):
        """item -> {qty, step} of the tape's FIRST upcoming sell per item."""
        planned = {}
        for s in range(1, horizon + 1):
            t = min(step + s, len(self.tape) - 1)
            for order in (self.tape[t].get("market") or []):
                if len(order) >= 3 and order[0] == "SELL":
                    item = order[1]
                    try:
                        qty = max(0, int(order[2]))
                    except (TypeError, ValueError):
                        qty = 0
                    if qty <= 0 or item in planned:
                        continue
                    planned[item] = {"qty": qty, "step": t}
        return planned

    # ------------------------------------------------------------------
    # Forecast and early-shift decisions
    # ------------------------------------------------------------------
    def _forecast(self, obs, step, item, horizon):
        """Expected market inventory per future step (before our own sale):
        inv_now + town consumption + opponent sells - our planned sells."""
        market_state = _get(obs, "market", {}) or {}
        inv_now = max(0, int(_get(_get(market_state, "inventory", {}) or {},
                                  item, MARKET_PARAMS[item]["I0"]) or 0))
        opp_inc = self._opp_expected_inc(obs, step, item, horizon)
        our_cum = {}
        for s in range(1, horizon + 1):
            t = min(step + s, len(self.tape) - 1)
            for order in (self.tape[t].get("market") or []):
                if len(order) >= 3 and order[0] == "SELL" and order[1] == item:
                    try:
                        qty = max(0, int(order[2]))
                    except (TypeError, ValueError):
                        qty = 0
                    our_cum[s] = our_cum.get(s, 0) + qty
        walk = {}
        inv = inv_now
        our_total = 0
        for s in range(1, horizon + 1):
            for k, v in self._consumption_at(obs, step + s).items():
                if k == item:
                    inv += v
            inv += opp_inc.get(s, 0)
            our_total += our_cum.get(s, 0)
            walk[s] = max(1, int(inv + our_total))
        return walk, inv_now

    def _best_future_price(self, item, qty, walk):
        best = None
        for _s, inv_future in walk.items():
            p = market_price(item, inv_future + qty)
            if best is None or p > best:
                best = p
        return best

    def _next_dump(self, obs, step, item, horizon):
        """Earliest future step within horizon where an opponent dump of item
        is expected (hazard prior prob >= 0.5 OR observed model rate), else None."""
        dump_step = None
        state = self._opp[self._seat(obs)]
        sold = state.get("sold", {}).get(item, {})
        recent = [q for s, q in sold.items() if step - self.opp_window < s <= step]
        mean_rate = sum(recent) / len(recent) if recent else 0.0
        for s in range(1, horizon + 1):
            hazard_dump = any(
                float(r[1]) >= 0.5 for r in (self.hazard.get(str(step + s), []) or [])
                if r[0] == item)
            if hazard_dump or mean_rate >= self.opp_dump_units / max(1, self.opp_window):
                dump_step = step + s
                break
        return dump_step

    def _early_sells(self, obs, action, step):
        """Early-shift sells: sell a bounded part of a scheduled premium sell
        now when the forecast says the price will be >= margin worse later.
        Quantities are repaid at the scheduled step (never oversell)."""
        seat = self._seat(obs)
        early = self._early[seat]
        for item, record in list(early.items()):
            if int(record.get("due_step", -1)) <= step:
                del early[item]
        market_state = _get(obs, "market", {}) or {}
        inventory = {k: max(0, int(v or 0)) for k, v in
                     dict(_get(market_state, "inventory", {}) or {}).items()}
        horizon = max(1, min(int(self.sell_horizon), 719 - step - 1))
        planned = self._next_planned_sells(step, horizon)
        remaining = _projected_shed(obs, action)
        orders = []
        shed_total = sum(max(0, int(v or 0)) for v in remaining.values())

        for item in ALL_ITEMS:
            qty_shed = max(0, int(remaining.get(item, 0) or 0))
            plan = planned.get(item)
            if qty_shed <= 0 or plan is None:
                continue
            if plan["step"] <= step + 1:
                continue  # due tomorrow — the plan sells it; no early move needed
            record = early.get(item)
            already = int(record["qty"]) if record else 0
            if already >= plan["qty"]:
                continue
            if record and step - int(record.get("last", -10 ** 9)) < EARLY_COOLDOWN:
                continue
            target = min(qty_shed, plan["qty"] - already)
            if target <= 0:
                continue
            inv_now = int(inventory.get(item, MARKET_PARAMS[item]["I0"]) or MARKET_PARAMS[item]["I0"])
            p_now = market_price(item, inv_now + target)
            if p_now <= 1:
                continue
            if self._opp_dumping(obs, step, item):
                continue  # opponent is crashing the price right now — don't sell into it
            walk, _inv = self._forecast(obs, step, item, horizon)
            if self.shift_window is not None:
                # dump-window mode: only shift when a dump is predicted soon
                dump_step = self._next_dump(obs, step, item, horizon)
                if dump_step is None or dump_step - step > self.shift_window:
                    continue
                p_future = market_price(item, walk.get(dump_step - step, 1) + target)
            else:
                p_future = self._best_future_price(item, target, walk)
            if p_now < p_future * (1.0 + self.sell_margin):
                continue
            orders.append(["SELL", item, target])
            early[item] = {"qty": already + target, "due_step": plan["step"],
                           "last": step}
            remaining[item] = max(0, qty_shed - target)
            shed_total -= target

        # shed-overflow safety: force-sell excess (lowest value first)
        if shed_total >= SHED_ALERT:
            excess = shed_total - SHED_TARGET
            for item in sorted(ALL_ITEMS, key=lambda it: MARKET_PARAMS[it]["base"]):
                if excess <= 0:
                    break
                qty_shed = max(0, int(remaining.get(item, 0) or 0))
                if qty_shed <= 0 or any(o[1] == item for o in orders):
                    continue
                take = min(qty_shed, excess)
                orders.append(["SELL", item, take])
                remaining[item] = max(0, qty_shed - take)
                shed_total -= take
                excess -= take

        orders.sort(key=lambda o: -sell_impact(o[1], o[2], inventory.get(o[1], MARKET_PARAMS[o[1]]["I0"])))
        return orders

    def _repay_early(self, obs, action, step):
        """Reduce scheduled tape sells due today by quantities sold early."""
        seat = self._seat(obs)
        early = self._early[seat]
        due = {item: rec for item, rec in early.items()
               if int(rec.get("due_step", -1)) == step}
        if not due:
            return action
        market = []
        for raw in action.get("market", []) or []:
            order = list(raw)
            if len(order) >= 3 and order[0] == "SELL" and order[1] in due:
                item = order[1]
                try:
                    requested = max(0, int(order[2]))
                except (TypeError, ValueError):
                    requested = 0
                reduction = min(requested, int(due[item]["qty"]))
                due[item]["qty"] = int(due[item]["qty"]) - reduction
                requested -= reduction
                if requested <= 0:
                    continue
                order[2] = requested
            market.append(order)
        action = dict(action)
        action["market"] = market
        for item, rec in list(early.items()):
            if int(rec.get("due_step", -1)) <= step:
                del early[item]
        return action

    # ------------------------------------------------------------------
    def __call__(self, obs):
        try:
            step = _step(obs)
            seat = self._seat(obs)
            t = min(max(0, step), len(self.tape) - 1)
            base = copy.deepcopy(self.tape[t])
            base = self._weed_repair(obs, base, step)
            # production orders + scheduled sells (minus early-shift repayments)
            base = self._repay_early(obs, base, step)
            market = list(base.get("market") or [])
            probe = {"farmer": base.get("farmer", ["PASS"]),
                     "hands": base.get("hands", []),
                     "market": market}
            if self.feed_insurance:
                probe = self._feed_insurance(obs, probe, step)
                market = list(probe.get("market") or [])
            early = self._early_sells(obs, probe, step)
            market.extend(early)
            action = {"farmer": probe.get("farmer", ["PASS"]),
                      "hands": probe.get("hands", []),
                      "market": market[:10]}
            action = _safe_market(obs, action)
            if self.impact:
                action = _impact_rank(obs, action)
                action = _safe_market(obs, action)
            if self.terminal and step >= len(self.tape) - 1:
                action = _terminal_liquidate(obs, action)
            self._last_action[seat] = copy.deepcopy(action)
            self._last_shed[seat] = _projected_shed(obs, action)
            self._update_opp(obs, step)
            return _align_hands(action, obs)
        except Exception:
            _seat, farm = _farm(obs)
            return {
                "farmer": ["PASS"],
                "hands": [["PASS"] for _ in (_get(farm, "hands", []) or [])],
                "market": [],
            }

import base64
import json
import zlib

_ACTIONS = json.loads(zlib.decompress(base64.b85decode("c-rk<U2hymlKd-%p7%lXK}xzeS(;r7OG}16me?~0!@%w0fWzK{@7@mk-%nbaoSx~(jEJo4rey1l5;@aVSy|PUk&%%<{@<g&|NP58{`SkGfBWXgM?XA&_wLcnAHI3?pFjWifBes<|N8WgfBgK*fBo%$KmF^+N8i1Ad-(Jh`cL0}`0G#4U%&eP`PHM3-}Uah!{LXIKWxG8Uc9+J`OUk-;pM0Qzy9v<{Qbutp3Hvp{o(4(>yJNdwl_Eb{KGe=b9wdR&mVp`{odoeetdL&c=!Hxgs<PcegEC<k9P)`e*AREw;ww<%cnv8@b=Bi4=>(NM+}Db?T1%aFMs;@ocAAYEi@g|WF%xz$0tnw_;gfri(EZ_akw*x`Q-WU$;0l<JAKG(?!m+2zatM#jeA`1kA`?XS*LR&-<j!l;hPM6|IAyTz4fK%?+<U!AOFWszI{5(Uq4c?_~Z$b>EA!=#q&G+{`!Z__MOc2_|W6up}izc3oRftCh(;5&+;`rdz4{c<Vu>Q@4vWW;iC(UTbQ})(S=NRoj<`a?8Jv!%^4jCb6Y5eoxe^E!%qLxv@CdRvpwO=QiFltPB(AaoX}pW5ygF<&k+37Y(w-@XxIM9oLjShGG{+M^aJh=viR;BT=I6=-ShZIg>MGe$GfAw<GbeP{^v2S@=Ad3y1!rkmM3|5-nWpQ<9hMt>gw>~{ZD^9ynX-b>eauWzk=)E{O-+%zGYo*m@nVH`C+}?`tES`uQ+-#k7+o)urEo+;HK%DKih51R%y`r{Eg84Kny{YoYFy%%5Fh{9xb$=`^d@HO`;(4i|6O<=@-M*nqNC3vrji(Xvxiu6cbK{1!D+w>m45nvi#(BiY&j3Nyb-7Gmv{?7jPfVK=wfLAbY@Px=jK@#jiGbD;;5r8zqTHyGJs=?F5!M{&f41RR;3Awg|hYhzQ0S_Q?nGyE0D|rulNlvCyNw^sk+T1$#d%*jr%%4G{KWj#<5Cswv{TZ<V2Ja+idUn~g?{QvKU~<?$^BJ<Fet#85LdelcU>pp#s{&wpKiJhC&IC(PvsZ-KF(D1Ul&>h`;s+*(E-p4(kX6?KBN#<Ls3^j-gb#C;LF;{!n1Ll5b5HyPvwe6^U1KYle?nj>h=>wXy{`VHpKmw$knR8K;T@P5-8e_SL?*53HzG)i790%0W3r9+S-udO2l$qA9e6NEvDgh8)iUo`m%ZBV@<y4e~+LLJZBh?iwKIutFjTOnt2{PlOw-~PpkAa)`Ie-}?ttC(E6`|(DP!+^tVvkVfT(VQkjQ`xe}awlICVH*);nLH3*D#6zs?I}mwVrqsMappHZX<_o8CqKf6C=<yODwxU~WN<|~XHFEqfAoo~py>s>+g_@i)EuU(y{(PRe7dKQr6&ul8CQs6z-*x(-Ep$+e_e5;<D}p-W;4~^9|2dUU=6mJqSe<-QU&|(Ux*j+ba!d_SP0)EEPlTK%J;=G09|-x-F{hNsAy3O1DAra1nDS@yhzX%KN!Qrg`uKst~Aub>eP*#Ria5VNZ``pqq<;;7>XQ!ag2c*Uq9Fb%v|&VGr^Z!E(E&l7KB<J0$=IR>!LT>I#5cl{m3-y<|A{#_FIC_nxkV&(E$r_`!b}e0$UR;`oow+^OBvL1VknwK%#ee?Fy6%b;sMdm&(U=!^A8M9viYsIqYD1R&H)+^p&95Mv>4rtJsPaVK-R{tw+Ah*F96oAEKHJ4WHLU3|VY`7rW4Kh&OMpZdGGK7~=BeSM_`7)$`Xct2#JZ=nQ0TqMIJR6B$?NXS0mvyZ3LOUw?ae`}VIN|MgV6WDpscG^@Er8gfoUoV*rNS)h_qPK+{yUpzUc?Z=5LGI<30?fs~Z*}JnpTX9Wdm6Z(ZlwOi#agI-!<)(v-*<`~strRRn#8;1nNdNG<2CW2Ben%^<S6c(u<7`~{u9(fLd)P*#7%NttAFkXD8%k4v-yRqK_|uGUAmkFq0~*U4V4*2Kh{a6LKCf7Cy#U!2za2_T?~ay0U6Y$;WN|nR(G@OoHr7a1F>wt1<0L*1VH0=sF#btz2B-F&j8Hqk`pt`Xl4A5(_|-l5ocugbV2?3E7w}v()(-OOh^;zgnv9v}1+?aa3Aft`bsvKGdO5&t<wC3{Vc_14Tu<LN!Og{yJ{`^#Z60gywux9L)VhggQ}|Jgr=H#zB!l>&$BDr!d&fwh-I&o9e&}%~>@UmgTH6_bhU@HIc9>t>;8;6HoqGa|9+4xU!SUOgF;1qolScG`Drvj`ka)Yai?ExyKuA=U!ped^u3R)I=0E_fWCqQi9&j+Hcew+NPa<+-r_o`~1e__D>KM{5L)}%WKvaL<1axocDAUVf%2$<%+~T;wH8yAPMw<~I+KHM@$R8L;2SOhvbOlxeQRdvM)MD)@hc1AA-I7hED#EyOpgtZaZH9JhKqr?K((9uPg7<U?a&`U^Sw~V;BS)-Fx!uYj$jGFW#$1$?J|S`MXehT&i9*xwUtRqfQ}TkBNB;nGw1ZLb3r6G!L7s@u2OL|poF%`zq3i~r1K!=`1Uh&UXXH0kRAFnO3Y!j8;r6EyA}Ev=8pjgm-&=UUpSPC?gIFIr7|WWUSCR_prv8ED*)No}yH9EBP)3;Dn|$NY%EAk!6_2thlq)dMD(5Sor5Dp+uUwacuoA_3umspbFzQ$~8wU;Kb1$f0G@&P<6<3n_Iy<9y)zj1VrbBoMGD1&~yckyzW{9eF$8Wkv<K2Dm_jyygCI_)~X4k^qO(a(oTvWNV76u%|0k|e7>y@+UT61_*UeKjhzCrk`eN1`uw8oHTWZ?bs(pl|h92aPNfDQ50W{Y);s)gw)<Ux{hYJj~9{{O;^wxfK?){eUoyE{zc!wlZijC67dKaPo|^@m5NN@|e={W4^JS?LKO80i0K?Zn`+qKN5eF0`x`uX~JZOzREM!U8>|G&{F!5o?g6fm_GOpD)6f$2Nu+ZR`%IjMX@A8r~z>NZD!Wb9~)l3paG;E(mG}J|z3OOROe=F9Tf(u(uF*-6=i92OB(XF!^>F4zsaUNe(_ZBbOPrBg=(<M7%FVGFfBf^z||s7`y=y6mmZ5OH)Wh7YW0IrYwl_pZEj{yOGnPFd{fPDuaoTZ1BI@8P5uG<H+0)5ajqf(L&Q4UpqLUOFD}`6R*>ads@-_Yr0r{&!e&M%(nag$JvowH=fe{|GEW=ikLz_1}9^verdr%b@O)?-aU?igJ%O|0lirMjyy0qIW&+ls5#(8=h0u_<9Mvj;)D{hl^W~rg~EhWGvbVn7NSd3>CqAlQLig3Ku@y(<a$FaLJ*IoF^!Wl%Cz*I;0E$Ev1!Wl6cvw9K?O88TSF2s*JfvWr%;jr87fk3GG#o%$!68fz0HXjNtzW`W2x{v%iO*Nbi>grp&Z?G=z1MjJr~-ria}U-m-ApI1_dSCzy5X&y@QiYGdt;o6;{e@&_$4)j3e?IHiVU8ocW<K-5R=gppRQ6Rk>LEII;vU^bjwXYIUrN17_yMWeXtZ-JwHy+k@4z2rr)uFYAV4RAuY}k%}FqK~)B-agw-v3t7k#w<A<Qxts_dDHZ|F7S(@}+2zU2P%V?N%g~IA{3KQ&qL-76TWLP6Ff?)YmP~~52%PyMXjrQ4N2tV1@O4cUlM>!0GZi3zwPNSg7#NAuO+=H4!pe@4{s?b0#^k#FC90Plcxe>~h7;>gaM<GEX4q+lNPEV!^kC$@mMh1wV=J+=XA?%r%F7B_6PV(@kqht^qz=O5Q^Dz%noGVgJwKVcN{h=4-B%#SF9=-N_qbJ>s8}U<F_;HH)WHFz-OawPIitdvi_sMk=s6h_7D4eUF~?vf^uC82f{ee^i|LbvMEt-iJ8@fIMFF}_M2wbNMB#2tw2c}lbM`tTC*%yY28i)uOy<YFmnzFM3dCQU0HWR=M=x&8TPK>Jr{A4~sE3URt8Pu}1`!R>5<~GAYOLCASEBoq(${^lCBAjtg|{~(5s<PQ@1oo8gn&RoB#aIZ3BVlRS1F$d0-EL~-i*id>KNT+8E#@i9bU_ek9GzLNT2E!lZZhz29^$Blb~t0h!-&lA^LW$sNm$5Jg4{(4LDM?`BdaI)_PJFgK@Ir%%)Xx9*U`Fht<9iY8M0QT{)oMh>aE-Rd`Babcy@bp~=b$JGx0sBwR*$_omUPYXu`c))C>_e2>X11zuKco$Qypx=w-g2y&}93o^7yx|mFQ2h~jj$svpqlK*Ey3~JMxWaFxkkL)&u`50KomV+nuBR5wfoWUN`5Q!A*oG=jqjYHaP3`lNf^>C8za{0hv{3yDiQ=?Ya>!50W!G%lD=1wUXLOJYK)nfHhdWWv0ZC7JQN?F7WMWaJwvp7I;W8y40T-$_@9HjS3ASi94JspA6dRd<<eH_H$IZ@=qFKe-7OFz`TlevAC<Y-}K=15N&G3U92#Oqd6plQ)>Jq>DSQPT<y>Jy=uUL6=F_HZ7V^(IiI44-ZI?MUh<mU8LMgp%qgX7?pDSXkv5-3X&a6Ii$*&5O+#0IP_2<N==FMzFcTBr()7<sGbqjNI)tkLu_M2=Op<xz`-ZW%3hIDUPR%=hiQ8><%SNs6kskcT}>jL88jF3R4_I3XZ6jJ^)!50X@G-zgOV#$i*?*stbxA@I^`(^0$}b?O-ERH=ZFMrK5EkE?{JpTNAR(%P5#2oFf;iEfi4!NepQC-&H1Vjhvj3o~tr;gDG_7@o+xGX#?TrwVG0X>kqssJ4l5t**ZN;BGE~lkz7fypRgg2tCovEuaum0?$r!PT{(}LU*p&k9y|cOE#KLvYq4%>luQ<0GUeEMxg2WA+@!#CiHvKki71>XOvz9(Id4tD@{E+3Lh^rE)_IvUWi8X2@#9X}fU-iTDO^a-L%8oqaUrWBb(6DEf+-)bS5MB?Bx)agKL1X}F=I*SeTLvNAf~C*LUHFpe{e$tq-D7$uP^^tb2BTs?dXij^INj{j_fxs>H-gj&dE^)XYLkIEH*E59-%=uRsoFap^mb-ySl^<mQruFG$a4ORnuFwZHoTUeN!Kp{Y`8Bek)Zmuh$5M!4s!_!SAPY;zJklv`_wSw+2xFK}zU;$W06d3A)nRxyW1uzRLVzC&isR2n6QP=vCTx->OH)b3VHJzn+KQ_rF+|+Q7O~FqlazzU}Y2A>8>exTw`utebd`AP5-6o%ztoXAL*9XOI{0qDn>>66IQ-(>h31d9o0V(jS?a@AY^msGVEI9T9~I5&O(v@Nc>*y5oXY0pl8A_A}r!2a*dNwA@;U5M_i-)8ZX&<;U&%ZXkUa)Yq5P1H_^T2i{{aqrzYZh{tGT8$h!GdGKVp=O3+fqE(kq5y6F{CLLScnsC->2%dK`3{tQlp)d({%VbV{yE%=>IL3u_D#Z$rg<7+mRd_?lV8!C^eLLl3`z26L=#N2iV_`~37}jg7jKz2Y;0{6f8L3s1scsgfl92l(qZ9O!MiNSG)~c1U^w*_`@J@7k09t2+=r2>&$5H?*n&}^DyUDo2g`2{Mfs9yi9F9lnRB4u)7fLVSe_92n{@s{V_vkHxtJW-BS#pew-r!H_HUfl?RoT~lpxRXjPasPA*8Mg=P#F~i-(8#~ks_5#?RLe(cy?k+b1F3Jw0H};tW4w?x!im;IJ8O~DA6@<c1Panl~bga%(ptKsxxWO46t6hU|1;gRp}9P(n=D_rCoMr5Q1rA+%P!o;UQp>4M=Lt=(t<$+p#Qb2f2r|CKmZ+gc@<$!&KDitMVmI9+pVWKfxPd<w~4Uoq|=WZ`48Vio6Idl|M-M=+H>eC=y$lO2JB#mX`*ope+pj6s)qC+ylr0<>@JXUghPn=^8MKgJcsu2uv?|4@BwVBHH;yfa!8AE@uI}4QJ?84XZ4QSf3k0i{T(0#EOCA^xZ-YGf9;@-1#JhMXvNovc7wAFzm~ZeOkX3huowpVa)}E-baK@v3H}~UC0>{Nlva51nY>$@A(Xa=4A?XIdgrUqq3IxBsyCoSpFX?-1jNKRTL~Val@p!*)rf(j!&?1DPs3>#Q=O*)#?gGusnLgi(qLcQX7ifQQJ}aNz=u1g^I0AKnXn6>+fsa4E>2_Q6gF?4v8=YYe%cH=yN^P7r0f6YBNH$ZNXn%Ehp06H1A7s{AtABP7ta6(j6(J)AsbIu4ArBSUNLMt(Hlx!}>~EvWYYgg3Sd45JNJjR7pGx?c`ZnbfV<Y2z%v^Pr~k27&(235S735J2BA$YwD~h1Qygq{G<oL-U`WBVY!%ojNL@A1Ba8lq(=M~0cuQ8$DuxnTN~G4BDyxkaI_|;L-1DS7(^&VaS0cywuADyx_}O|2K>tbbg@H;S5Bz}P)4wTGCimpUCdiZT9t2B!HiVf)h&aI{FQ2z5HNy&eqc2(5jL^eo709#9Sfe2jw80v0rIXlVSEbv`aQWBL;ct*R8R_v{y!(osu!WX2$(Be*Q6qgQ^UqPekNR%ponLQzLpTF6_z<NaH<+5z;n0Tdf!X%plJi>0IV}qVRk}s)~0RA5jQN+7j((N1G-w;3@wrAqDq>jS&bd0U93t^DIYZLsRF}~fqlRJIb)+c&~QG7*xO7D_HrS%;pP&%b*DH}Qqj4(B>46rq0W?MM(Z6fEsh=|K!UH<f#FTrT7xggT)xQQZt|MTT^9*-i~*U;X(M5$0ye(R^w5?-WWkVH4<SEE?qsy>^(babn2@x-6$fUp!dFr4>;-U1@h<XFsa*|MleZDh4*V#PHac-V4q68h$JzH-g&eZ#`8W*2uY;7XcTjb(8Sq$At6!#h71;?4SS7_=WTgR&wMxUMpobY^#&QAl_;XSmZ-|NM=}|}FS{IjB+yG4{m)R;5ZRg5ktVWjvd%Ai8-RI}ytd#bf6}rM|o_$!lf}~RUh0;K!77@8kGI6DqMxVR^5g23ubb$XH_<NeQuyAYiA^4*xe`eYyg4<o|N+<~S9$X%Bim^43nEL^WRaTng_`A-F)Y@`L6Pg*YQ4}JMltf~u06Y4hV0bms6EO8rI6*%b>!I}P;4(j^Ojlf51U|;6MUJ~Vkf^O)n6Ft*heb*QbzOZ21Gd)GN}KI(+WI%1l!gl>?e}QL<4z{)#rjOv?dQg19jv$BN|~-o`SJp-Az2l@P6pNfv%fDSf~u(W4Q=!jY5FbNDH4ji8~SR@=ay;}2|Y*QU+F_{XiSH1Y{-2ale4RPy)7M~o1T_YVvLfST>z|ANP-Yc1M3UywSyrr7yXIrNwtzui-i~z3t&wKUb618L`#&VYmbye|A=yP%#DK2j;Q5=ygo5Nr1yxCo1;mc43xSPXKyPq7h~#gOz}Vn<Au$gD)kjwQ=oI8Q45h$#Ekh!HKyL%fz>k+u3Bj^K({Dd)xpn-V23Fs*m5<LZUPryMazdmXxQ6S6&sX6GTfahja|P#T)lZ6v8hY-sln@q$f}^KI7NbyqYt72qIAPX)xg0u0{!V^=Hx$<UrY1ZZQv?zODigAfpCBaLTL_>CJ96e(Gsq{j0iFm0+T7havzDdHXtt9)w}v1XC~gva@bK@&=!j3K4xf!Y=u?mo4fVto4YRr-`ltZw3LKM8kBZ(F)x}SK(UiY`pYkdugR*JbE6dro2D1`QaI(JX7M&(<7@gwSvRd{C7gR06ObCzV3kt>%p#7PGBRVX7E`n%?MONbWp_9A#wptHtbBluD-KauZJr`gaAj={Vl>O?Krzl$ycppslH@}e&NGR|yf136yFU>N(b%$Z2^-q^LZ>%s3;)!0czNL+^h|Py6ak|P9!&A+job2+vg8ES0`_CVw3W!nYE)>5MAJHcsZ_+>)kExB{m>ODT51ka#PJ8ZXmKSJ^W{PcOgRTji`ii&g7DY5n1rJdOSTr+yqyxN@g@-pa*4t;yG~^ZHFMvo>@xZ~$TEK13<PCk$^9AD{j?@(>fq7A2cx7~>?CBuV#(H~ResWHk86=0^J_pLG3)PTndvH@hjOF%3_L|ss^_NM)f3i?-u0|j&Xt+7Y?jkkNE0c&d(Q50+&E}<zQmN#$BnS^#roLsQYxnoKHesPs#8J-A>$4x7^<E!v@gXpOGVrr3{h0b&6}!@mY;X{QQpHw;rg_UywDU}Q8XoRPN^5q04J1QvJe6ntwCM`Z*zHcekf)WE7wLI1(7mV4?7@yQRc*C&s%iecwU8z9p8!)U6S#Zvv_2PFfI8C+?y|7{VBO&Q@J)cV>5!xwI8ge9mpw6L1xa(u!-W-<Ct;-K}Bk-RDX5f`wZFICZk%%e(L=Eq>eQoCnv9Q*OJ5B@gB%b4|u-+mDxszU`C@HYtaz`eq@5Q#M_O02|22Uxks-ZK7VPo#2U|Xn<4^28WNI(1NvZ%ZXoZnOn^sB;ND(LqPiOg8{yhP?bGN4Y-<X=c{WT^C8DiDiO(Wku(j*;{Ru7HM<%psaId2d+AxLrOIPDw!j{|5h?HR;Ot#rt>Y0phx{j7+dxP)1V{ZTy?XzEAH1RXHyu<i|X=S2n)EYl?`x%N!=2#4AuG-1H?3mxK-nrtsP<6#xUW)somuMNFd`#|AZzs+aQfWtnE|tu@8#m$RvC4C;Bg?uvnRZWfk7t)}23{as?7QM<U{cbY*>%MF4C4)3hS;<)ObJFW#ME;0CDG%z9V|nkREh0hU5cupkvhb&)hoHk&Uc%3N8UhEFL5<yz5RDVD>E$C!x8vhd}MS6lf7PZViKYW3*!^m%6Pd)v54UagoTr7g!Dv~Zh`V^Y{tYo?is&%Y_p2P`4aG&9)5ZvE&cp3zc^++QAviljFdyxBf1P0YA85tk@3d<vqiC!rmF-6hP*=G7GI|to^=Y`{VA-8#0sxbxv`SCnj^)_>h8=-Xne8JYavr%CT3^<$zv-mi=k9maTh)NEOLT8*Di~)0)pWf6TRLC3o4p$U>zApZnY(ChwV~roVEhP^Z4pVEh!sO>&wqa7+}W;_0@T+ki6QK9FQElv;|T$vjR>p1wYpcz}Mh{Lckbdc113zC@M3=>?6p+Fe_Bcn-9@LWl!RxH9LXY;YL$_g0hwXU_fr$y<WxG6ucrO4}z^yRkuZm+`=cX_~+SshT$ZLSz!(YC8ryPMFr8C9(~d5V!(Q}z-gfEqEP!tPtttHm>z~}@DDnPR1!hHw>y!O)Qi2zrRh>s8{mhjSGnc!Xi;TWf*DtQ)D28xT*>NT3<5Un5bh*#@$<o;l>%S9c39~Lp|rBIwF^7zBs9R8mpK`y3&^#HVUP<Urr_eEIOU#EEc(W*auv!zi^{o7j`{kaHBWEqdydD;*q?;8DiQ1Wnn7ON2x!art(J~E{Dv~A^>VC{z2L7_q~)v2cC(dHC-vs;I!5INswgQlMbXrp7DCslwl2AejLam02KNZ=+bsk{?zb_x7?S(e;mclp&Zy+W%9SoghyAT6lx`$m<rgkKTAN;m`YbOrD$`#_C$}*Bm6X5}>MIr6Gbwb-dnJL<<$C~=-836w@ADVcfTSpGUCve$F~cN$k<EE$@?J@?y%fPq0w9(`fFuQM^?cupq))nt>bd1`J8S4&Q9@RbW)vlZ^YtS%&ah|KGBTn$u@#FQ3k{0~g*ELDRbWl{vQ&iL5?M`B%n%{Be)Bj&WAwmhD>Il=B2^f4NKlkios-uk;auvjN&a%6?Ks{_A`=WHsA@gya=#cu+0nwu$~n5M4W44mxEn_}f%PT%S|KN&8ZX(bg|mcY2%|F%tGdYFMS>diZtRrn2#<Ki8`Wj?3Hz|TUR<1)&EfbuQr>~g3=(&8r;$X3`hSf-9K3!lO*5FHu-n2ro%T?#`+6@Zr+XGOk<$?V9v^rbBbJ+mK-y;rqkR&$nZmVlJ&5ho&$)@zl3da4+UlT#O@bC6h6c1r8<&m5P8ULH%b?d$GNn(6KrG;I(i6?^p0x%~dd__@g;BD}40X(w84&I$Wq%O&Vlb;8&~`MY55i-Lmh$Rgv&YFmvy$LIL!2l(c7+0D3ca_Wr|OB3-OUb-=D5D3eFyD?(z0$js7Fu>E>0{<UI<*Xk=82=#}Jgoc(oMPnmAGvszSIhzrbtw1`s^5EY~?M*|SiL)K7`l!kS(m{DvF_c4c}X<S!Do0Qv&8sNw2a8j3iwjYFnm;viIDDe@Lp&T(DXKWG;9H4)H<c&18%Ml7xI(Sj(tJPivUYf%)xE_t0$u16TY5f&p6?yf7%izd~}Da+1m3g4y<x`)8Yeo#lKQnVh>V$mU!%fHr0-hdy5)6r#(01|)l8gVpjTQhcCDi>NKGoK}9bDX5~9)K^>iKpDZ;@2>Z(;2A%hwe6d@qC8X?&F3^3kab8rg^GG<gTgGeJOHjVbE(qlWJKdOHQua-bih@J38tzwt$Q|QTCb7i0H1kqL>c=G?H3rrfO+7Ws=L&QG1Y(QpR*jbsd3WsI5S)%&9+&EsO$+itn?KINb=ujVLVahMKHvIIt~EWO=36MD(<VNCTB8v=4;1*aE0zd8~o1^_1RjP_Bi-<^eatro;8MJZ&MIS%i*MbERv!A%_4uGY4Yb<c7dJY<U4obsFueDi4i|f#=1cb4Po?-VqQlc4|cpOqe!W%5BlqQryB;4e3nCuOj64JB$FuvO9};6gZ+PD99wE^j1w)%PSLzY7!#IQF5p4k6H&&(ff5eZ<BUWyk;Fvnqrfzkv2k$&IA`Bf$g%x^*J;OU@{J*TSQC9Y9yZ<j7aK>vB&sjxD?OuF1_f0)R6O=Eo_OXJ|L<Y@DhTjRivn?MVk<sn({|dj;<bY=Bc3JHQaVJK)9}ld1i+>#iI+x$0eYqGtjubdM9(*Pq;9FY5(Z4>7~6fDNcp&Y<j*$4dZ(M2e0^z=;<lN4f*S}5$B?4|JZ996N=IVc^X#mT4|XDNi(i;^#re%;kO9+t`8$snEqsq#ueHFd|IA?M{6pjQ=et3IJm+?D}_rlz42s9iSY~V61Pf58g!ZzOqfecjSTm<`6!frzxn6Q{{v$I@4^")).decode("utf-8"))
_HAZARD = json.loads(zlib.decompress(base64.b85decode("c-oa%+iDy!4E>d1pO;`umSpv<g*=od4WxxoLcXN*-@EIX@r=iob_2<iE<TcuF0+46k?8bgdVfE?y}Ue~&Qo~c^K||D_&86esCkw?e}DQhkm^C2i!>K0gy7f$YX5Gk(iPS7<I~H}-k9Vl#v;a9%;6|rft{xv9=#ZxCtYl?M~n4APDhV&o+6wlS>!yx8?UdnPc}{koz#OK)3*;11N2heq;gjR_GmC<ryv;9;XNr1=kO7{Qe%ovoS4v+CRa)h0g-}7A|w|UB`^Iw!&>p;`q%H*uW#QTUtj+;87)QFTgqk$1`V$^6=^PxmN0WPlHZs#)y&-I4OfRLfYS<T<yIdXY&z<&GsWO~XehcbXo~94EJ3u&Z6+eYkzQD&3s4|en){Z(wIvebFvv?hxyFOZD8mtO+@eh2<sfN~7%F1Id&t!!h<F%=6dh>|o9vKS@n6U0k^qigFg#d3x=D5Tzy(CCAS8MP6uiU3=#}^o3eFg2r5r7#YphiZoMDxed#HJZL1El7T0CgiGPRc}pj*FLCw-O{6lm!7q7X0tX;EUg1%|80W<J4SAy#e^fGZ_y<m~*LREL%7<IyraC<w$#5!MW?Bcv}YbY*R^>K*w<bIy)06Y^`GlGCh|vbSt0sY~FZv+nER@FFsID%DpAEXLJ!Np!q7QsLv0vvuwFulUCt@qm9=!LxU$5L=t%Sd6?qXHLH@V-hTq6pl2pth6)-I*FOvEf5(TO>qZ^To>kvL&8=hP%9^54Pnqagh{e@By`uUU4T5i_`xTMx)&)am_BDY-kxGA7BNaG8*B|lHM@pa9k$mHtX<5(UWU2WfdkxgwC>jw*Q0WnJdVM+IXOZ<TXs@2cJ7ka%vg?k^FF#kwLL)?f(vBUiPn?#gN(sk`%+<z0i>H<&c>n~^IuAy7g&hS7-W?GgRC|jCv?NMc|+zJ)Dc>L@G=eVw0bTwWrKvrxmt%JbMPFpd86h{Ct1@`D^Hp3@T0eNB-|b^<Nh@E$8AcAS@;-gktN+V*LCKo+Gh@D^KOHBxUrfa!4XH_uv$s3-lwsI<XjOFkEcuXH6`6|H2cqkVXzX(`P7#vpFbdG!~7{jE{6a910K_LKm")).decode("utf-8"))
_CONFIG = json.loads(r'''{"impact": true, "terminal": true, "feed_insurance": true, "sell_margin": 0.2, "sell_horizon": 24, "opp_window": 6, "opp_dump_units": 10, "shift_window": null}''')
_AGENT = ResponsiveAgent(_ACTIONS, hazard=_HAZARD, **_CONFIG)


def agent(obs):
    return _AGENT(obs)


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
