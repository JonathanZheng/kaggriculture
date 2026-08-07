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
                 safe_market=True, weed_sweep=True):
        self.tape = tape
        self.impact = impact
        self.terminal = terminal
        self.retry_buys = retry_buys
        self.safe_market = safe_market
        self.weed_sweep = weed_sweep
        self._weed = {0: {"last": -1, "active": {}}, 1: {"last": -1, "active": {}}}
        self._pending = {0: {}, 1: {}}  # seat -> {item: qty}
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
            # zero-movement weed sweep: PASS on a weed tile becomes DIG
            if intended[0] == "PASS" and self.weed_sweep:
                tile = _tile_at(farm, position)
                if isinstance(tile, dict) and tile.get("kind") == "WEED":
                    unit_actions[index] = ["DIG"]

        action["farmer"] = unit_actions[0] if unit_actions else ["PASS"]
        action["hands"] = unit_actions[1:]
        return _align_hands(action, obs)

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

    def __call__(self, obs):
        try:
            step = _step(obs)
            t = min(max(0, step), len(self.tape) - 1)
            action = copy.deepcopy(self.tape[t])
            action = self._weed_repair(obs, action, step)
            if self.safe_market:
                action = _safe_market(obs, action)
            action = self._retry_buys(obs, action, step)
            if self.impact:
                action = _impact_rank(obs, action)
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
