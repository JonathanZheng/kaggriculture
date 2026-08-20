"""v11 probe battery: current v10 (main.py) vs the new 2026-08-20 notebook agents.

Run: cd /Users/jonathan/kaggriculture && python3 agent/h2h_v11_probe.py [seeds]
"""
import importlib.util
import json
import sys

from kaggle_environments import make

sys.path.insert(0, "agent")
sys.path.insert(0, ".")

SEEDS = [int(x) for x in sys.argv[1:]] or [90288225, 90289073, 90286817]
NBDIR = "agent/opponents/notebooks/2026-08-20"


def load(path):
    spec = importlib.util.spec_from_file_location(
        path.replace("/", "_").replace(".py", ""), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_ours():
    spec = importlib.util.spec_from_file_location("v10_main", "agent/main.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.agent


OPPONENTS = {
    "boatlee_v20(multi-route)": "boatlee_v20_main.py",
    "kaito_v25(meta-reset)": "kaito_v25__main.py",
    "kaito_v27(midgame)": "kaito_v27__main.py",
    "lugovoy_v16(8C4S)": "../lugovoy_v16_agent.py",
    "prvsiyan_soil": "prvsiyan_soil__main.py",
    "prvsiyan_moon(C166)": "prvsiyan_moon__main.py",
    "steven_x544": "steven_x544__main.py",
    "andrew_teacher(C166)": "andrew_bt__teacher_agent.py",
    "pilkwang_policy": "pilkwang_policy_main.py",
    "indar(e279=ours)": "indar__main.py",
}

ours = load_ours()
print("v10 loaded", flush=True)
for name, fname in OPPONENTS.items():
    try:
        opp = load(f"{NBDIR}/{fname}").agent
    except Exception as e:  # noqa: BLE001
        print(f"{name}: LOAD FAIL {e}", flush=True)
        continue
    wins = losses = 0
    margins = []
    for seat in (0, 1):
        for seed in SEEDS:
            env = make("kaggriculture",
                       configuration={"episodeSteps": 720, "seed": seed},
                       debug=False)
            if seat == 0:
                env.run([lambda o: ours(o), lambda o: opp(o)])
            else:
                env.run([lambda o: opp(o), lambda o: ours(o)])
            final = env.steps[-1]
            banks = [s.reward or 0 for s in final]
            bv, bt = (banks[0], banks[1]) if seat == 0 else (banks[1], banks[0])
            margins.append(bv - bt)
            wins += int(bv > bt)
            losses += int(bv < bt)
    print(f"v10 vs {name:<28}: {wins}-{losses}  mean {sum(margins)/len(margins):+,.0f}",
          flush=True)
