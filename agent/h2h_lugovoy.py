import sys
sys.path.insert(0, 'agent'); sys.path.insert(0, '.')
from kaggle_environments import make
import importlib.util, json

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301, 90274697, 90273999, 90267571, 90265401]

from candidate_v8 import AdaptiveTapeAgent, _TAPE as V8TAPE
from candidate_top_tape import TopTapeAgent, _TAPE as V7TAPE

spec = importlib.util.spec_from_file_location("v6", "agent/opponents/ours_v6m20_main.py")
v6mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(v6mod)

def load(path):
    spec = importlib.util.spec_from_file_location(path.replace('/', '_').replace('.py', ''), path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

def mk_tape(tape):
    class A:
        def __init__(self): self.step = 0
        def __call__(self, obs):
            t = tape[min(max(self.step, 0), len(tape)-1)] or {}
            self.step += 1
            return {"farmer": t.get("farmer") or ["PASS"], "hands": t.get("hands") or [], "market": t.get("market") or []}
    return A()

BL = json.load(open('agent/tapes/tape_bl_v17_10c4s.json'))
lugovoy = load("agent/opponents/notebooks/lugovoy_v16_agent.py").agent

opponents = {
    "v7(tape)": lambda: TopTapeAgent(V7TAPE),
    "v8(ours)": lambda: AdaptiveTapeAgent(V8TAPE),
    "v6": lambda: v6mod.agent,
    "BL-10C4S-tape": lambda: mk_tape(BL),
    "kakuteki-v14": lambda: load("agent/opponents/notebooks/kakuteki_v14_agent.py").agent,
    "thunder-v25": lambda: load("agent/opponents/notebooks/thunder_v25_agent.py").agent,
    "e279-moe-3094": lambda: load("agent/opponents/notebooks/e279_moe_agent.py").agent,
}

for name, mk in opponents.items():
    wins = losses = 0
    margins = []
    for seat in (0, 1):
        for seed in SEEDS:
            lug = lugovoy
            opp = mk()
            env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed}, debug=False)
            if seat == 0:
                env.run([lambda o: lug(o), lambda o: opp(o)])
            else:
                env.run([lambda o: opp(o), lambda o: lug(o)])
            final = env.steps[-1]
            banks = [s.reward or 0 for s in final]
            bl = banks[0] if seat == 0 else banks[1]
            bt = banks[1] if seat == 0 else banks[0]
            margins.append(bl - bt)
            if bl > bt: wins += 1
            else: losses += 1
    print(f"lugovoy-v16 vs {name}: {wins}-{losses}  mean margin {sum(margins)/len(margins):+,.0f}")
