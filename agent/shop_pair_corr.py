import sys, json
sys.path.insert(0, 'agent'); sys.path.insert(0, '.')
from kaggle_environments import make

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
LUG = json.load(open('/tmp/lugovoy_tape.json'))

TAPES = {"KW": KW, "BL": BL, "LUG": LUG}

def one(a, b, seed):
    fa, fb = mk_tape(TAPES[a]), mk_tape(TAPES[b])
    env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed}, debug=False)
    env.run([lambda o: fa(o), lambda o: fb(o)])
    obs = env.steps[168][0].observation
    shops = tuple(obs['town']['unlocked_shops'])
    return shops, (env.steps[-1][0].reward or 0) - (env.steps[-1][1].reward or 0)

pairs = [("KW", "BL"), ("KW", "LUG"), ("BL", "LUG")]
for seed in SEEDS:
    shops = one("KW", "BL", seed)[0]
    print(f"seed {seed} shops@168: {shops[:3]}", end="")
    for a, b in pairs:
        s, m = one(a, b, seed)
        print(f"   {a}-{b}: {m:+,.0f}", end="")
    print()
