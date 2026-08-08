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

from route_lib import (
    MARKET_PARAMS, SHOPS, CENTER_INTERVAL, SHOP_INTERVAL,
    TOWN_CENTER_PRODUCTS, RouteAgent, market_price, sell_impact,
    _align_hands, _farm, _get, _impact_rank, _projected_shed, _safe_market,
    _step, _terminal_liquidate,
)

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
