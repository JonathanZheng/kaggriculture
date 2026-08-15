import sys
sys.path.insert(0, 'agent'); sys.path.insert(0, '.')
from kaggle_environments import make
import importlib.util, json

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301, 90274697, 90273999, 90267571, 90265401]

from candidate_v8 import AdaptiveTapeAgent, _TAPE as V8TAPE
from candidate_top_tape import TopTapeAgent, _TAPE as V7TAPE
import v9_e279_lib as v9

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

OPPONENTS = {
    "v7(tape)": lambda: TopTapeAgent(V7TAPE),
    "v8(ours)": lambda: AdaptiveTapeAgent(V8TAPE),
    "v6": lambda: v6mod.agent,
    "BL-10C4S-tape": lambda: mk_tape(BL),
    "lugovoy-v16": lambda: load("agent/opponents/notebooks/lugovoy_v16_agent.py").agent,
    "kakuteki-v14": lambda: load("agent/opponents/notebooks/kakuteki_v14_agent.py").agent,
    "thunder-v25": lambda: load("agent/opponents/notebooks/thunder_v25_agent.py").agent,
}

def run_variant(preempt, feed, name):
    v9._PREEMPT_ENABLED = preempt
    v9._V17_FEED_GUARD = feed
    for opp_name, mk in OPPONENTS.items():
        wins = losses = 0; margins = []
        for seat in (0, 1):
            for seed in SEEDS:
                va = v9.agent
                opp = mk()
                env = make("kaggriculture", configuration={"episodeSteps": 720, "seed": seed}, debug=False)
                if seat == 0:
                    env.run([lambda o: va(o), lambda o: opp(o)])
                else:
                    env.run([lambda o: opp(o), lambda o: va(o)])
                final = env.steps[-1]
                banks = [s.reward or 0 for s in final]
                bv = banks[0] if seat == 0 else banks[1]
                bt = banks[1] if seat == 0 else banks[0]
                margins.append(bv - bt)
                if bv > bt: wins += 1
                else: losses += 1
        print(f"[{name}] v9 vs {opp_name}: {wins}-{losses}  mean {sum(margins)/len(margins):+,.0f}", flush=True)

if __name__ == "__main__":
    variant = sys.argv[1] if len(sys.argv) > 1 else "preempt"
    if variant == "preempt":
        run_variant(True, False, "preempt-on")
    elif variant == "preempt+feed":
        run_variant(True, True, "preempt+feed")
    elif variant == "feed":
        run_variant(False, True, "feed-on")
