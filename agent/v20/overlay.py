# v20 modifications, Jonathan Zheng / Codex, 2026-09-30.
# The inherited v19 core and its Apache-2.0 attribution are preserved above.
# Sell residual cash products from projected inventory; then consider splitting
# one existing SELL order without changing its total quantity. Production,
# wheat/fertilizer reserves, and the step-712 terminal planner stay inherited.

_V20_PARENT = agent
_V20_CASH_ITEMS = ('MILK', 'WOOL', 'STRAWBERRY', 'MELON', 'EGG', 'CARROT', 'TOMATO')
_V20_SALE_REPORT = dict(changed=0, units=0, errors=0)
_V20_SPLIT_REPORT = dict(changed=0, gain=0, errors=0)
_V20_REORDER_REPORT = dict(changed=0, gain=0, errors=0)


def _v20_sell_stock(observation, action):
    """Realize unscheduled, physically available cash products before a rival.

    This is an inventory policy, not a tape-debt policy: later inherited SELLs
    still execute against the remaining physical stock. No input is purchased,
    and no scheduled order is removed or truncated to make room.
    """
    step = int(observation['step'])
    if not 144 <= step < 712:
        return action
    stock = projected_shed(action, FarmView(observation))
    market = [list(order) for order in action.get('market', [])]
    extra = []
    for item in _V20_CASH_ITEMS:
        planned = sum(max(0, int(order[2])) for order in market
                      if len(order) >= 3 and order[:2] == ['SELL', item])
        quantity = max(0, int(stock.get(item, 0)) - planned)
        if quantity <= 0 or int(observation['market']['prices'].get(item, 0)) < 2:
            continue
        quantity = min(quantity, 100)
        existing = next((order for order in market
                         if len(order) >= 3 and order[:2] == ['SELL', item]), None)
        if existing is not None:
            existing[2] += quantity
        elif len(market) + len(extra) < 10:
            extra.append(['SELL', item, quantity])
        else:
            continue
        _V20_SALE_REPORT['units'] += quantity
    if not extra and market == action.get('market', []):
        return action
    _V20_SALE_REPORT['changed'] += 1
    return dict(action, market=extra + market)


def _v20_split_sale(observation, action):
    """Search bounded two-part SELL schedules against a fixed mirror model.

    The anchor remains the input order list throughout the search. Use the
    inherited exact per-unit price model, requiring a strict predicted margin
    improvement. The model is a forecast, not a guarantee about rival actions.
    """
    orders = [list(order) for order in action.get('market', [])]
    if not 2 <= len(orders) < 10:
        return action
    stock = {item: max(0, int(quantity)) for item, quantity
             in projected_shed(action, FarmView(observation)).items()}
    params = _v44y_params(observation)
    inventory = {item: int(quantity) for item, quantity
                 in observation['market']['inventory'].items()}
    score = _v44y_factor_margin(orders, inventory, stock, params)
    baseline = best = score(orders)
    result = orders
    for index, order in enumerate(orders):
        if (len(order) < 3 or order[0] != 'SELL'
                or order[1] in ('WHEAT', 'FERTILIZER')):
            continue
        available = min(int(order[2]), stock.get(order[1], 0))
        if available < 2:
            continue
        for quantity in sorted({1, 2, 3, 5, available // 2, available - 1}):
            if not 0 < quantity < available:
                continue
            head = [order[0], order[1], quantity]
            tail = [order[0], order[1], int(order[2]) - quantity]
            for position in range(len(orders) + 1):
                proposal = orders[:index] + [head] + orders[index + 1:]
                proposal.insert(position, tail)
                value = score(proposal)
                if value > best + 0.5:
                    best, result = value, proposal
    if result == orders:
        return action
    _V20_SPLIT_REPORT['changed'] += 1
    _V20_SPLIT_REPORT['gain'] += best - baseline
    return dict(action, market=result)


def _v20_final_reorder(observation, action):
    """Improve cash-sale order while preserving funded purchases and inventory.

    Score every swap against the same input-list mirror, for at most four
    improving passes. Preserve fixed order slots. Abstain when buys need sale
    proceeds, or when a swap would alter capacity-limited purchase fills.
    """
    if not _r97_budget(observation, action.get('market', [])):
        return action
    orders = [list(order) for order in action.get('market', [])]
    positions = [index for index, order in enumerate(orders)
                 if len(order) >= 3 and order[0] == 'SELL'
                 and order[1] in _V20_CASH_ITEMS]
    if len(positions) < 2:
        return action
    stock = {item: max(0, int(quantity)) for item, quantity
             in projected_shed(action, FarmView(observation)).items()}
    params = _v44y_params(observation)
    inventory = {item: int(quantity) for item, quantity
                 in observation['market']['inventory'].items()}
    score = _v44y_factor_margin(orders, inventory, stock, params)
    baseline = best = score(orders)
    end_stock, filled_buys, _ = _r97_market_stock(stock, orders)
    current = orders
    for _ in range(4):
        chosen = current
        for offset, first in enumerate(positions):
            for second in positions[offset + 1:]:
                proposal = list(current)
                proposal[first], proposal[second] = proposal[second], proposal[first]
                value = score(proposal)
                if value <= best + 0.5:
                    continue
                after, buys, _ = _r97_market_stock(stock, proposal)
                if after == end_stock and buys == filled_buys:
                    best, chosen = value, proposal
        if chosen is current:
            break
        current = chosen
    if current == orders:
        return action
    _V20_REORDER_REPORT['changed'] += 1
    _V20_REORDER_REPORT['gain'] += best - baseline
    return dict(action, market=current)


# Reinsert the exported function after every helper: Kaggle selects the LAST
# callable in namespace insertion order, not the value of module.agent.
del agent


def agent(observation, configuration=None):
    if int(observation['step']) == 0:
        _V20_SALE_REPORT.update(changed=0, units=0, errors=0)
        _V20_SPLIT_REPORT.update(changed=0, gain=0, errors=0)
        _V20_REORDER_REPORT.update(changed=0, gain=0, errors=0)
    action = _V20_PARENT(observation, configuration)
    if _v19_os.environ.get('V20_ENABLED', '1') == '0':
        return action
    try:
        action = _v20_sell_stock(observation, action)
    except Exception:
        _V20_SALE_REPORT['errors'] += 1
    try:
        action = _v20_split_sale(observation, action)
    except Exception:
        _V20_SPLIT_REPORT['errors'] += 1
    try:
        action = _v20_final_reorder(observation, action)
    except Exception:
        _V20_REORDER_REPORT['errors'] += 1
    state = _RACE_STATE.get(int(observation['player']))
    if state is not None and state.get('step') == int(observation['step']):
        state['prev_action'] = action
    return action
