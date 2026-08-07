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
CENTER_DEMAND_SCHEDULE = [(20, 4), (10, 2), (0, 1)]  # (day_threshold, multiplier)
TURNS_PER_DAY = 24
SHOP_INTERVAL = 4
CENTER_INTERVAL = 12


def _town_consumption_per_step(obs, step, horizon):
    """Expected town inventory consumption per item over steps (step, step+horizon).
    Shops consume every SHOP_INTERVAL, town center every CENTER_INTERVAL;
    center multiplier depends on the day."""
    town = _get(obs, "town", {}) or {}
    shops = list(_get(town, "unlocked_shops", []) or [])
    day0 = step // TURNS_PER_DAY
    per_item = {}
    for s in range(1, horizon + 1):
        day = (step + s) // TURNS_PER_DAY
        if (step + s) % SHOP_INTERVAL == 0:
            for shop in shops:
                products = SHOPS.get(shop, [])
                mult = 2 if len(products) == 1 else 1
                for item in products:
                    per_item[item] = per_item.get(item, 0) + mult
        if (step + s) % CENTER_INTERVAL == 0:
            mult = next(m for threshold, m in CENTER_DEMAND_SCHEDULE if day >= threshold)
            for item in TOWN_CENTER_PRODUCTS:
                per_item[item] = per_item.get(item, 0) + mult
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
