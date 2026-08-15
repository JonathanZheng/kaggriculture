import sys
sys.path.insert(0, 'agent'); sys.path.insert(0, '.')
from kaggle_environments import make
import json

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301, 90274697, 90273999, 90267571, 90265401]

def mk_tape(tape):
    class A:
        def __init__(self): self.step = 0
        def __call__(self, obs):
            t = tape[min(max(self.step, 0), len(tape)-1)] or {}
            self.step += 1
            return {"farmer": t.get("farmer") or ["PASS"], "hands": t.get("hands") or [], "market": t.get("market") or []}
    return A()

KW = json.load(open('agent/tapes/tape_kawashigi_93263506.json'))
BL = json.load(open('agent/tapes/tape_bl_v17_10c4s.json'))
KW925 = json.load(open('agent/tapes/tape_kawashigi_92521336.json'))
LUG = json.load(open('/tmp/lugovoy_tape.json'))

families = {"kawashigi": KW, "BL-10C4S": BL, "kawashigi-92521336": KW925, "lugovoy-8C4S": LUG}

def shops_at(env, step=168):
    obs = env.steps[step][0].observation
    return tuple(obs['town']['unlocked_shops'])

results = {a: {b: [] for b in families} for a in families}
shops_by_seed = {}
for seed in SEEDS:
    for seat in (0, 1):
        for a in families:
            for b in families:
                if a >= b: continue
                fa, fb = mk_tape(families[a]), mk_tape(families[b])
                env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed}, debug=False)
                if seat == 0: env.run([lambda o: fa(o), lambda o: fb(o)])
                else: env.run([lambda o: fb(o), lambda o: fa(o)])
                final = env.steps[-1]
                banks = [s.reward or 0 for s in final]
                ba, bb = (banks[0], banks[1]) if seat == 0 else (banks[1], banks[0])
                shops_by_seed[seed] = shops_at(env)
                results[a][b].append((ba, bb)); results[b][a].append((bb, ba))
        print(f"seed {seed} shops@168: {shops_by_seed[seed][:4]}", flush=True)
for a in families:
    for b in families:
        if a >= b: continue
        pairs = results[a][b]
        margin = sum(x - y for x, y in pairs) / len(pairs)
        wins = sum(1 for x, y in pairs if x > y)
        print(f"{a} vs {b}: {wins}-{len(pairs)-wins} mean {margin:+,.0f}", flush=True)
