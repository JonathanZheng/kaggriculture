"""v13 vs the older candidates + the strongest decoded notebook agents.
Run as a file: python3 agent/h2h_v13_all.py [--quick]
"""
import multiprocessing as mp
import sys
import importlib.util
from pathlib import Path

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401]
MORE = [90271001, 90268811, 90264400, 90263117, 90261945,
        90260133, 90259090, 90257780, 90256102, 90254811]

CAND = Path("agent")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_game(args):
    label, seat, seed, a_path, b_path = args
    try:
        a_mod = load(a_path, f"a_{label}")
        b_mod = load(b_path, f"b_{label}")
        import inspect
        a, b = a_mod.agent, b_mod.agent
        if len(inspect.signature(a).parameters) == 1:
            a = lambda o, c=None, f=a: f(o)
        if len(inspect.signature(b).parameters) == 1:
            b = lambda o, c=None, f=b: f(o)
        from kaggle_environments import make
        env = make("kaggriculture",
                   configuration={"episodeSteps": 720, "seed": seed},
                   debug=False)
        if seat == 0:
            env.run([lambda o, c=None: a(o, c), lambda o, c=None: b(o, c)])
        else:
            env.run([lambda o, c=None: b(o, c), lambda o, c=None: a(o, c)])
        final = env.steps[-1]
        banks = [s.reward or 0 for s in final]
        ba = banks[0] if seat == 0 else banks[1]
        bb = banks[1] if seat == 0 else banks[0]
        return ba - bb
    except Exception as e:  # noqa: BLE001
        return -1_000_000


def battery(a_path, b_path, label, seeds):
    jobs = [(label, seat, seed, a_path, b_path)
            for seat in (0, 1) for seed in seeds]
    with mp.Pool(6) as pool:
        margins = pool.map(run_game, jobs)
    wins = sum(1 for m in margins if m > 0)
    print(f"{label}: {wins}-{len(margins) - wins}  "
          f"mean {sum(margins)/len(margins):+,.0f}")


if __name__ == "__main__":
    mp.freeze_support()
    v13 = CAND / "candidate_v13.py"
    v9 = CAND / "candidate_v9.py"
    v10 = CAND / "candidate_v10.py"
    nb = Path("agent/opponents/notebooks/2026-08-24")
    v21 = nb / "boatlee_v21-r1-public-state-route-portfolio__main.py"
    v43 = nb / "kaitofukami_v43__main.py"
    x544 = nb / "stevenleehans_kaggriculture-x544-nah-i-d-win__main.py"
    quick = "--quick" in sys.argv
    seeds = SEEDS if quick else SEEDS + MORE
    battery(v13, v9, "v13 vs v9", seeds=seeds)
    battery(v13, v10, "v13 vs v10", seeds=seeds)
    battery(v13, v21, "v13 vs v21r1", seeds=seeds)
    battery(v13, v43, "v13 vs v43", seeds=seeds)
    battery(v13, x544, "v13 vs x544", seeds=seeds)
