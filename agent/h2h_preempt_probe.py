import sys
sys.path.insert(0, 'agent'); sys.path.insert(0, '.')
from kaggle_environments import make
import v10_e279_probe_on as on
import v10_e279_probe_off as off

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301, 90274697, 90273999, 90267571, 90265401]

total_wins = 0; total_games = 0
for seat in (0, 1):
    for seed in SEEDS:
        on.PROBE.update({"window":0,"clone_due":0,"no_future":0,"cap":0,"min_qty":0,"fired":0,"fired_orders":0,"per_item":[]})
        env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed}, debug=False)
        if seat == 0:
            env.run([lambda o: on.agent(o), lambda o: off.agent(o)])
        else:
            env.run([lambda o: off.agent(o), lambda o: on.agent(o)])
        final = env.steps[-1]
        banks = [s.reward or 0 for s in final]
        bon = banks[0] if seat == 0 else banks[1]
        boff = banks[1] if seat == 0 else banks[0]
        total_games += 1
        if bon > boff: total_wins += 1
        p = dict(on.PROBE)
        print(f"  seed {seed} seat{seat}: ON {bon:>8,.0f} vs OFF {boff:>8,.0f}  fired={p['fired']} orders={p['fired_orders']} window={p['window']} clone_due={p['clone_due']} no_future={p['no_future']} cap={p['cap']} min_qty={p['min_qty']}", flush=True)
print(f"preempt-ON vs preempt-OFF: {total_wins}-{total_games-total_wins}")
