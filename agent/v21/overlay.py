# v21 modifications, Jonathan Zheng / Codex, 2026-09-30.
# The unchanged v20 core and its Apache-2.0 attribution precede this overlay.
# Use otherwise idle actions to deposit cash cargo, commute a scheduled in-shed
# move and next-turn deposit, then consolidate duplicate sales before reordering.

_V21_PARENT = agent
_V21_COURIER_STATE = {}
_V21_MARKET_REPORT = dict(changed=0, errors=0)
_V21_DELIVERY_REPORT = dict(changed=0, units=0, errors=0)
_V21_COURIER_REPORT = dict(changed=0, units=0, repairs=0, errors=0)

def _v21_delivery(obs, action):
    """Deposit cash during a modeled no-op; preserve fields, seeds and inputs."""
    if not 144 <= int(obs['step']) < 712:
        return action
    view = FarmView(obs)
    commands = [list(action.get('farmer') or ['PASS'])] + [list(c) for c in action.get('hands', [])]
    candidates = []
    for i, pos in enumerate(view.positions[:len(commands)]):
        if not _shed_adjacent(pos, view.board):
            continue
        cmd = commands[i]
        inv = view.inv(i)
        tile = _tile_at(view.tiles, pos)
        if cmd[0] not in ('PASS', 'CARE', 'COLLECT_FERTILIZER', 'HARVEST', 'PLACE'):
            continue
        if not _is_noop(cmd, tile, inv, view.seeds, pos, view.board):
            continue
        items = [it for it in _V20_CASH_ITEMS if int(inv.get(it, 0)) > 0 and view.prices.get(it, 0) > 1]
        if not items:
            continue
        item = max(items, key=lambda it: int(inv[it]) * view.prices[it])
        if len(action.get('market', [])) >= 10 and (not any((o[:2] == ['SELL', item] for o in action['market']))):
            continue
        candidates.append((i, item, int(inv[item])))
    if not candidates:
        return action
    farm_before, private_before = _r127_fields(obs, action)

    def totals(private):
        out = dict(private['shed'])
        for inv in private['inventories']:
            for item, q in inv.items():
                out[item] = out.get(item, 0) + q
        return {k: v for k, v in out.items() if v}
    expected = totals(private_before)
    changed = False
    for actor, item, q in candidates:
        revised = [list(c) for c in commands]
        revised[actor] = ['PLACE', item, q]
        proposed = dict(action, farmer=revised[0], hands=revised[1:])
        farm_after, private_after = _r127_fields(obs, proposed)
        if farm_after != farm_before or private_after['seeds'] != private_before['seeds'] or totals(private_after) != expected:
            continue
        if any(({k: v for k, v in a.items() if k not in _V20_CASH_ITEMS and v} != {k: v for k, v in b.items() if k not in _V20_CASH_ITEMS and v} for a, b in zip([private_before['shed']] + private_before['inventories'], [private_after['shed']] + private_after['inventories']))):
            continue
        if private_after['shed'].get(item, 0) <= private_before['shed'].get(item, 0):
            continue
        deposited = private_after['shed'].get(item, 0) - private_before['shed'].get(item, 0)
        commands = revised
        private_before = private_after
        changed = True
        _V21_DELIVERY_REPORT['units'] += deposited
    if not changed:
        return action
    _V21_DELIVERY_REPORT['changed'] += 1
    return _v20_sell_stock(obs, dict(action, farmer=commands[0], hands=commands[1:]))


def _v21_courier(obs, action, state):
    """Deposit before an in-shed move, restoring the planned position next turn."""
    step = int(obs['step'])
    commands = [list(action.get('farmer') or ['PASS'])] + [list(c) for c in action.get('hands', [])]
    due = state.pop('pending', {})
    if due:
        for actor, command in due.items():
            if actor < len(commands):
                commands[actor] = command
                _V21_COURIER_REPORT['repairs'] += 1
        action = dict(action, farmer=commands[0], hands=commands[1:])
        return action
    if not 144 <= step < 696 or step % 24 >= 22:
        return action
    player = int(obs['player'])
    native = _IMPL.chassis.players.get(player)
    if not native:
        return action
    tape = _IMPL.chassis.routes[2 if step + 1 >= 648 else native['route']]
    future = tape[step + 1]
    next_commands = [future.get('farmer') or ['PASS']] + list(future.get('hands', []))
    view = FarmView(obs)
    for actor, pos in enumerate(view.positions[:len(commands)]):
        command = commands[actor]
        inv = view.inv(actor)
        if not command or command[0] not in MOVES or actor >= len(next_commands) or (next_commands[actor] != ['DROP']):
            continue
        dx, dy = MOVES[command[0]]
        target = (pos[0] + dx, pos[1] + dy)
        if not _shed_adjacent(pos, view.board) or not _shed_adjacent(target, view.board):
            continue
        held = [(item, int(q)) for item, q in inv.items() if int(q) > 0]
        if len(held) != 1 or held[0][0] not in _V20_CASH_ITEMS:
            continue
        item, q = held[0]
        if view.prices.get(item, 0) <= 1:
            continue
        orders = action.get('market', [])
        if len(orders) >= 10 and (not any((o[:2] == ['SELL', item] for o in orders))):
            continue
        projected = projected_shed(action, view)
        if sum(projected.values()) + q > 100:
            continue
        revised = [list(c) for c in commands]
        revised[actor] = ['PLACE', item, q]
        result = dict(action, farmer=revised[0], hands=revised[1:])
        state['pending'] = {actor: list(command)}
        _V21_COURIER_REPORT['changed'] += 1
        _V21_COURIER_REPORT['units'] += q
        return _v20_sell_stock(obs, result)
    return action


def _v21_consolidate(obs, action):
    """Consolidate cash sales at their first slot, keeping later slots as zeroes."""
    orders = [list(o) for o in action.get('market', [])]
    first = {}
    changes = False
    for i, o in enumerate(orders):
        if len(o) < 3 or o[0] != 'SELL' or o[1] not in _V20_CASH_ITEMS or (int(o[2]) <= 0):
            continue
        if o[1] in first:
            orders[first[o[1]]][2] += int(o[2])
            o[2] = 0
            changes = True
        else:
            first[o[1]] = i
    if not changes or not _r97_budget(obs, orders):
        return action
    stock = projected_shed(action, FarmView(obs))
    before, buys_before, _ = _r97_market_stock(stock, action['market'])
    after, buys_after, _ = _r97_market_stock(stock, orders)
    if before != after or buys_before != buys_after:
        return action
    _V21_MARKET_REPORT['changed'] += 1
    return dict(action, market=orders)

# Reinsert after helpers: Kaggle chooses the last callable by insertion order.
del agent


def agent(observation, configuration=None):
    player = int(observation['player'])
    step = int(observation['step'])
    if step == 0:
        _V21_COURIER_STATE.clear()
        _V21_MARKET_REPORT.update(changed=0, errors=0)
        _V21_DELIVERY_REPORT.update(changed=0, units=0, errors=0)
        _V21_COURIER_REPORT.update(changed=0, units=0, repairs=0, errors=0)
    action = _V21_PARENT(observation, configuration)
    standard = configuration is None or all(configuration.get(key, value) == value
        for key, value in [('boardSize', 10), ('turnsPerDay', 24),
                           ('shedCapacity', 100), ('maxMarketOrdersPerTurn', 10)])
    if _v19_os.environ.get('V21_ENABLED', '1') == '0' or not standard:
        return action
    try:
        action = _v21_delivery(observation, action)
    except Exception:
        _V21_DELIVERY_REPORT['errors'] += 1
    try:
        action = _v21_courier(observation, action,
                             _V21_COURIER_STATE.setdefault(player, {}))
    except Exception:
        _V21_COURIER_REPORT['errors'] += 1
    try:
        action = _v20_final_reorder(observation, _v21_consolidate(observation, action))
    except Exception:
        _V21_MARKET_REPORT['errors'] += 1
    state = _RACE_STATE.get(player)
    if state is not None and state.get('step') == step:
        state['prev_action'] = action
    return action
