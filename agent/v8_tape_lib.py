"""v8: the v7 tape + the Market Pulse layers (from the 2883-score notebook).

The tape is the proven 139k core. On top of it, three LOCAL, money-safe
adaptive layers (reimplemented from andrewsokolovsky's "Breaking the Tie
2883 score" notebook, adapted to the kawashigi tape):

  1. WEED recovery (route-drift repair): when a unit's BUILD/PLANT action
     lands on a weed, dig it and replay the tape's next 8 steps for that
     unit, so the choreography re-syncs. Local and per-unit: no money or
     other units touched.
  2. One-turn premium sale lead: on quiet market turns (no town demand
     that step), sell MELON/MILK/STRAWBERRY/WOOL one turn before the tape's
     scheduled sale, catching the price before the town consumption dips
     it. A "due" ledger settles the advanced sale so the tape's own order
     never double-sells.
  3. Final-step cash sweep: project the shed after the units' DROP/PICKUP/
     PLACE resolve, then sell every remaining product on the last turn.

These are the measured "guaranteed improvements" in the direction you
wanted: small, local, and they never change WHAT the tape produces - only
when a blocked action is retried and when already-produced goods are sold.
"""
import json

# ------------------------------------------------------------------ state

_PREMIUM_PRODUCTS = ("MELON", "MILK", "STRAWBERRY", "WOOL")
_SELLABLE_PRODUCTS = ("WHEAT", "CARROT", "TOMATO", "STRAWBERRY", "MELON",
                      "EGG", "MILK", "WOOL", "FERTILIZER")
_WEED_REPLAY_STEPS = 8
_SHOP_PRODUCTS = {
    "BAKERY": ("EGG", "WHEAT"),
    "PIZZA_SHOP": ("MILK", "TOMATO", "WHEAT"),
    "BRUNCH_SPOT": ("EGG", "WHEAT", "STRAWBERRY"),
    "YARN_STORE": ("WOOL",),
    "ICE_CREAM_SHOP": ("STRAWBERRY", "MILK", "WHEAT"),
    "PET_CAFE": ("CARROT",),
    "SMOOTHIE_SHOP": ("STRAWBERRY", "MILK"),
    "FARMERS_MARKET": ("WHEAT", "CARROT", "TOMATO", "STRAWBERRY"),
}
_FINAL_STEP = 718


class AdaptiveTapeAgent:
    def __init__(self, tape):
        self.tape = tape
        self.step = 0
        self.weed_state = {}
        self.lead_state = {}

    # ------------------------------------------------------------- helpers

    def _trace_unit_action(self, step, actor):
        trace = self.tape[min(max(int(step), 0), len(self.tape) - 1)] or {}
        if actor == "farmer":
            return list(trace.get("farmer") or ["PASS"])
        hands = trace.get("hands", []) or []
        return list(hands[actor] if actor < len(hands) else ["PASS"])

    def _tile_at(self, w, position):
        try:
            x, y = int(position[0]), int(position[1])
            return w.tiles[y][x]
        except (IndexError, TypeError, ValueError):
            return "LOCKED"

    # ---------------------------------------------------- 1. weed recovery

    def _weed_repair(self, w, act):
        seat = w.seat
        game = self.weed_state.get(seat)
        step = self.step
        if game is None or step == 0 or step < int(game.get("last_step", -1)):
            game = {"last_step": step, "active": {}}
            self.weed_state[seat] = game
        game["last_step"] = step

        positions = w.unit_positions
        unit_actions = [list(a) for a in
                        [act.get("farmer") or ["PASS"]] + list(act.get("hands") or [])]
        while len(unit_actions) < len(positions):
            unit_actions.append(["PASS"])
        active = game.setdefault("active", {})

        for actor, transaction in list(active.items()):
            index = 0 if actor == "farmer" else int(actor) + 1
            if index >= len(unit_actions):
                active.pop(actor, None)
                continue
            age = step - int(transaction["start"])
            if age == 1:
                unit_actions[index] = list(transaction["intended"])
            elif 2 <= age <= 1 + _WEED_REPLAY_STEPS:
                unit_actions[index] = self._trace_unit_action(step - 1, actor)
            else:
                active.pop(actor, None)

        for index, (position, intended) in enumerate(zip(positions, unit_actions)):
            actor = "farmer" if index == 0 else index - 1
            if actor in active or not isinstance(intended, list) or not intended:
                continue
            if intended[0] not in ("BUILD_PASTURE", "PLANT"):
                continue
            tile = self._tile_at(w, position)
            if not isinstance(tile, dict) or tile.get("kind") != "WEED":
                continue
            active[actor] = {"start": step, "intended": list(intended)}
            unit_actions[index] = ["DIG"]

        return {"farmer": unit_actions[0], "hands": unit_actions[1:],
                "market": act.get("market") or []}

    # ------------------------------------------- 2. one-turn premium lead

    def _town_demand(self, obs, item, step):
        demand = 1 if item != "FERTILIZER" and step % 24 == 0 else 0
        if step % 4 != 0:
            return demand
        town = obs.get("town") if isinstance(obs, dict) else getattr(obs, "town", {})
        for shop in list((town or {}).get("unlocked_shops", []) or []):
            products = _SHOP_PRODUCTS.get(shop, ())
            if item in products:
                demand += 2 if len(products) == 1 else 1
        return demand

    def _next_sale_quantity(self, step, item):
        future = step + 1
        if not 0 <= future < len(self.tape):
            return 0
        return sum(
            max(0, int(order[2]))
            for order in (self.tape[future].get("market") or [])
            if len(order) >= 3 and order[0] == "SELL" and order[1] == item
        )

    def _lead(self, obs, step):
        seat = 1 if int((obs.get("player", 0) if isinstance(obs, dict)
                         else getattr(obs, "player", 0)) or 0) == 1 else 0
        state = self.lead_state.get(seat)
        if state is None or step == 0 or step < int(state.get("last_step", -1)):
            state = {"last_step": step, "due_step": -1, "due": {}}
            self.lead_state[seat] = state
        state["last_step"] = step
        if 0 <= int(state.get("due_step", -1)) < step:
            state["due_step"], state["due"] = -1, {}
        return state

    def _settle_advanced_sale(self, act, state, step):
        if int(state.get("due_step", -1)) != step:
            return act
        due = {str(k): max(0, int(v)) for k, v in dict(state.get("due", {})).items()}
        market = []
        for raw in act.get("market") or []:
            order = list(raw)
            if (len(order) >= 3 and order[0] == "SELL"
                    and order[1] in due and due[order[1]] > 0):
                requested = max(0, int(order[2]))
                reduction = min(requested, due[order[1]])
                requested -= reduction
                due[order[1]] -= reduction
                if requested <= 0:
                    continue
                order[2] = requested
            market.append(order)
        act["market"] = market[:10]
        state["due_step"], state["due"] = -1, {}
        return act

    def _apply_premium_lead(self, act, obs, state, step):
        shed = (obs.get("private") if isinstance(obs, dict)
                else getattr(obs, "private", {}) or {})
        shed = dict(shed.get("shed", {}) or {})
        moved = {}
        act = dict(act)
        market = [list(o) for o in (act.get("market") or [])]
        for item in _PREMIUM_PRODUCTS:
            target = self._next_sale_quantity(step, item)
            if target <= 0 or self._town_demand(obs, item, step) > 0:
                continue
            stock = max(0, int(shed.get(item, 0) or 0))
            reserve = sum(
                max(0, int(o[2])) for o in market
                if len(o) >= 3 and o[0] == "SELL" and o[1] == item)
            quantity = min(target, max(0, stock - reserve))
            if quantity <= 0:
                continue
            existing = next((o for o in market if len(o) >= 3
                             and o[0] == "SELL" and o[1] == item), None)
            if existing is not None:
                existing[2] = max(0, int(existing[2])) + quantity
            elif len(market) < 10:
                market.append(["SELL", item, quantity])
            else:
                continue
            moved[item] = moved.get(item, 0) + quantity
        if moved:
            act["market"] = market[:10]
            state["due_step"] = step + 1
            state["due"] = moved
        return act

    # -------------------------------------------------- 3. final cash sweep

    def _project_shed_after_units(self, w, act):
        shed = dict((str(k), max(0, int(v))) for k, v in w.shed.items())
        inventories = [dict((str(k), max(0, int(v)))
                            for k, v in inv.items())
                       for inv in w.unit_inventories]
        positions = w.unit_positions
        orders = [act.get("farmer") or ["PASS"]] + list(act.get("hands") or [])
        access = {(p[0], p[1]) for p in w.shed_access}

        def room():
            return max(0, 100 - sum(shed.values()))

        structures = {"COW": "PASTURE", "SHEEP": "PASTURE", "GOOSE": "COOP"}
        for actor, order in enumerate(orders):
            if actor >= len(positions) or actor >= len(inventories):
                continue
            if not isinstance(order, list) or not order:
                continue
            pos = positions[actor]
            if not isinstance(pos, (list, tuple)) or len(pos) < 2:
                continue
            x, y = int(pos[0]), int(pos[1])
            at_shed = (x, y) in access
            inventory = inventories[actor]
            op = order[0]
            if op == "PICKUP" and at_shed and len(order) >= 2:
                item = str(order[1])
                requested = max(0, int(order[2])) if len(order) >= 3 else 1
                qty = min(requested, shed.get(item, 0))
                if qty:
                    shed[item] = shed.get(item, 0) - qty
                    inventory[item] = inventory.get(item, 0) + qty
                continue
            if op == "DROP" and at_shed:
                for item, available in list(inventory.items()):
                    qty = min(max(0, int(available or 0)), room())
                    if qty:
                        shed[item] = shed.get(item, 0) + qty
                    inventory.pop(item, None)
                continue
            if op != "PLACE" or len(order) < 2:
                continue
            item = str(order[1])
            structure = structures.get(item)
            tile = self._tile_at(w, pos)
            placed = (structure is not None and isinstance(tile, dict)
                      and tile.get("kind") == structure
                      and "animal" not in tile)
            if placed or not at_shed:
                continue
            qty = min(max(0, int(order[2])) if len(order) >= 3 else 1,
                      inventory.get(item, 0), room())
            if qty:
                inventory[item] = inventory.get(item, 0) - qty
                shed[item] = shed.get(item, 0) + qty
        return shed

    def _final_cash_sweep(self, w, act, step):
        if step < _FINAL_STEP:
            return act
        projected = self._project_shed_after_units(w, act)
        market = [list(o) for o in (act.get("market") or [])]
        sell_orders = {}
        committed = {}
        for index, order in enumerate(market):
            if len(order) >= 3 and order[0] == "SELL":
                item = str(order[1])
                sell_orders.setdefault(item, index)
                committed[item] = committed.get(item, 0) + max(0, int(order[2]))
        prices = dict(w.market_prices if hasattr(w, "market_prices") else {}) or {}
        if not prices:
            try:
                m = (w.obs.get("market") if isinstance(w.obs, dict)
                     else getattr(w.obs, "market", {}))
                prices = dict(m.get("prices", {}) or {})
            except Exception:
                prices = {}
        remaining = []
        for item in _SELLABLE_PRODUCTS:
            available = max(0, int(projected.get(item, 0) or 0))
            extra = max(0, available - committed.get(item, 0))
            if extra:
                remaining.append((float(prices.get(item, 0) or 0), item, extra))
        for _, item, extra in sorted(remaining, reverse=True):
            if item in sell_orders:
                market[sell_orders[item]][2] = (max(0, int(market[sell_orders[item]][2]))
                                                + extra)
        for _, item, extra in sorted(remaining, reverse=True):
            if item in sell_orders or len(market) >= 10:
                continue
            market.append(["SELL", item, extra])
        act["market"] = market[:10]
        return act

    # ------------------------------------------------------------- entry

    def __call__(self, obs):
        act = self.tape[self.step] if self.step < len(self.tape) else None
        self.step += 1
        if act is None:
            n_hands = 0
            try:
                farms = obs.get("farms") if isinstance(obs, dict) else getattr(obs, "farms", None)
                seat = obs.get("player", 0) if isinstance(obs, dict) else getattr(obs, "player", 0)
                n_hands = len(farms[seat or 0].get("hands") or [])
            except Exception:
                n_hands = 0
            return {"farmer": ["PASS"], "hands": [["PASS"]] * n_hands, "market": []}
        try:
            w = World(obs)
            step = self.step - 1
            # Every layer is fail-safe: a layer failure must return the
            # action UNCHANGED, never fall back to PASS (the platform's obs
            # shape differs subtly from the local runner's in ways we cannot
            # reproduce locally - a broken layer silently costs the game).
            act = dict(act)
            try:
                act = self._weed_repair(w, dict(act))
            except Exception:
                pass
            state = self._lead(obs, step)
            try:
                act = self._settle_advanced_sale(act, state, step)
            except Exception:
                pass
            try:
                act = self._apply_premium_lead(act, obs, state, step)
            except Exception:
                pass
            try:
                act = self._final_cash_sweep(w, act, step)
            except Exception:
                pass
            n_hands = max(0, len(w.unit_positions) - 1)
            hands = list(act.get("hands") or [])[:n_hands]
            while len(hands) < n_hands:
                hands.append(["PASS"])
            return {"farmer": act.get("farmer") or ["PASS"],
                    "hands": hands,
                    "market": act.get("market") or []}
        except Exception:
            n_hands = 0
            try:
                farms = obs.get("farms") if isinstance(obs, dict) else getattr(obs, "farms", None)
                seat = obs.get("player", 0) if isinstance(obs, dict) else getattr(obs, "player", 0)
                n_hands = len(farms[seat or 0].get("hands") or [])
            except Exception:
                n_hands = 0
            return {"farmer": ["PASS"], "hands": [["PASS"]] * n_hands, "market": []}


_TAPE = json.loads("""%TAPE%""")
_AGENT = AdaptiveTapeAgent(_TAPE)


def agent(obs):
    return _AGENT(obs)


def _kaggle_submission_entrypoint(obs):
    return agent(obs)
