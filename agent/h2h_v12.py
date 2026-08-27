"""v12 battery: candidate vs v10/v11 regression + the v21-r1 base + meta.
Usage: python3 agent/h2h_v12.py [--quick]
"""
import multiprocessing as mp
import sys
import importlib.util
from pathlib import Path

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401]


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
        from kaggle_environments import make
        import inspect
        a, b = a_mod.agent, b_mod.agent
        a_n = len(inspect.signature(a).parameters)
        b_n = len(inspect.signature(b).parameters)
        if a_n == 1:
            a = lambda o, c=None, f=a: f(o)
        if b_n == 1:
            b = lambda o, c=None, f=b: f(o)
        env = make("kaggriculture",
                   configuration={"episodeSteps": 720, "seed": seed},
                   debug=False)
        if seat == 0:
            env.run([lambda o, c=None: a(o, c), lambda o, c=None: b(o, c)])
        else:
            env.run([lambda o, c=None: b(o, c), lambda o, c=None: a(o, c)])
        final = env.steps[-1]
        banks = [s.reward or 0 for s in final]
        statuses = [s.status for s in final]
        ba = banks[0] if seat == 0 else banks[1]
        bb = banks[1] if seat == 0 else banks[0]
        return ba - bb, statuses
    except Exception as e:  # noqa: BLE001
        return -1_000_000, str(e)


def battery(a_path, b_path, label, seeds=SEEDS):
    jobs = [(label, seat, seed, a_path, b_path)
            for seat in (0, 1) for seed in seeds]
    with mp.Pool(6) as pool:
        results = pool.map(run_game, jobs)
    margins = [r[0] for r in results]
    errors = [r for r in results if isinstance(r[1], str)]
    wins = sum(1 for m in margins if m > 0)
    print(f"{label}: {wins}-{len(margins) - wins}  "
          f"mean {sum(margins)/len(margins):+,.0f}  errors {len(errors)}")
    return wins, sum(margins) / len(margins)


if __name__ == "__main__":
    mp.freeze_support()
    v12 = Path("agent/candidate_v12.py")
    v11 = Path("agent/candidate_v11.py")
    v10 = Path("agent/candidate_v10.py")
    v21 = Path("agent/opponents/notebooks/2026-08-24/boatlee_v21-r1-public-state-route-portfolio__main.py")
    quick = "--quick" in sys.argv
    if quick:
        SEEDS = SEEDS[:5]
    battery(v12, v10, "v12 vs v10  ")
    battery(v12, v11, "v12 vs v11  ")
    battery(v12, v21, "v12 vs v21r1")
    battery(v21, v12, "v21r1 vs v12")
