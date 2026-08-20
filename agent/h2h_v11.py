"""v11 battery: candidate vs regression (v9/v10) + meta opponents.

Run: python3 agent/h2h_v11.py [--seeds N] [--focus NAME] [--candidate PATH]

Candidate defaults to agent/main.py (the current v10 artifact). Opponents:
  regression : v9 (v9_e279_lib), v10 (candidate_v10)
  meta       : boatlee_v20 multi-route, kaito_v25, kaito_v27, lugovoy_v16,
               prvsiyan_soil, prvsiyan_moon, steven_x544, pilkwang_policy,
               andrew_teacher, e279 mirror

Ship gates (see docs/2026-08-20-v11-testing-plan.md):
  1. candidate must beat v10 and not regress vs v9
  2. candidate must beat boatlee_v20 (multi-route)  [v10 is 0-6 there]
"""
import importlib.util
import sys

from kaggle_environments import make

sys.path.insert(0, "agent")
sys.path.insert(0, ".")

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401]
NBDIR = "agent/opponents/notebooks"


def load(path):
    spec = importlib.util.spec_from_file_location(
        path.replace("/", "_").replace(".py", ""), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_candidate(path):
    spec = importlib.util.spec_from_file_location("cand", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.agent


def run_battery(candidate_agent, opponents, seeds, focus=None):
    for name, mk in opponents.items():
        if focus and focus not in name:
            continue
        try:
            opp = mk()
        except Exception as e:  # noqa: BLE001
            print(f"{name}: LOAD FAIL {e}", flush=True)
            continue
        wins = losses = 0
        margins = []
        for seat in (0, 1):
            for seed in seeds:
                env = make("kaggriculture",
                           configuration={"episodeSteps": 720, "seed": seed},
                           debug=False)
                if seat == 0:
                    env.run([lambda o: candidate_agent(o), lambda o: opp(o)])
                else:
                    env.run([lambda o: opp(o), lambda o: candidate_agent(o)])
                final = env.steps[-1]
                banks = [s.reward or 0 for s in final]
                bv, bt = (banks[0], banks[1]) if seat == 0 else (banks[1], banks[0])
                margins.append(bv - bt)
                wins += int(bv > bt)
                losses += int(bv < bt)
        print(f"cand vs {name:<28}: {wins}-{losses}  "
              f"mean {sum(margins)/len(margins):+,.0f}", flush=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seeds = SEEDS
    focus = None
    candidate_path = "agent/main.py"
    for a in sys.argv[1:]:
        if a.startswith("--seeds"):
            seeds = SEEDS[:int(sys.argv[sys.argv.index(a) + 1])]
        elif a.startswith("--focus"):
            focus = sys.argv[sys.argv.index(a) + 1]
        elif a.startswith("--candidate"):
            candidate_path = sys.argv[sys.argv.index(a) + 1]
        elif a.startswith("--"):
            pass

    cand = load_candidate(candidate_path)
    print(f"candidate loaded: {candidate_path}", flush=True)

    opponents = {
        # regression (mandatory)
        "v9(regression)": lambda: load("agent/v9_e279_lib.py").agent,
        "v10(regression)": lambda: load("agent/candidate_v10.py").agent,
        # meta gate
        "boatlee_v20(multi-route)": lambda: load(
            f"{NBDIR}/2026-08-20/boatlee_v20_main.py").agent,
        # meta panel
        "kaito_v25": lambda: load(f"{NBDIR}/2026-08-20/kaito_v25__main.py").agent,
        "kaito_v27": lambda: load(f"{NBDIR}/2026-08-20/kaito_v27__main.py").agent,
        "lugovoy_v16(8C4S)": lambda: load(f"{NBDIR}/lugovoy_v16_agent.py").agent,
        "prvsiyan_soil": lambda: load(
            f"{NBDIR}/2026-08-20/prvsiyan_soil__main.py").agent,
        "prvsiyan_moon(C166)": lambda: load(
            f"{NBDIR}/2026-08-20/prvsiyan_moon__main.py").agent,
        "steven_x544": lambda: load(f"{NBDIR}/2026-08-20/steven_x544__main.py").agent,
        "pilkwang_policy": lambda: load(
            f"{NBDIR}/2026-08-20/pilkwang_policy_main.py").agent,
        "andrew_teacher(C166)": lambda: load(
            f"{NBDIR}/2026-08-20/andrew_bt__teacher_agent.py").agent,
        "e279(mirror)": lambda: load(f"{NBDIR}/e279_moe_agent.py").agent,
    }
    run_battery(cand, opponents, seeds, focus)


if __name__ == "__main__":
    main()
