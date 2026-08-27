"""Isolate the v12 deltas vs the v21-r1 base and the v11.
Run as a file: python3 agent/h2h_v12_iso.py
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
    label, seat, seed, a_path, b_path, flags = args
    try:
        a_mod = load(a_path, f"a_{label}")
        b_mod = load(b_path, f"b_{label}")
        import inspect
        a, b = a_mod.agent, b_mod.agent
        if flags and hasattr(a_mod, "_V12_TRIM"):
            a_mod._V12_TRIM, a_mod._V12_ARM, a_mod._V12_MANIP = flags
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


def battery(a_path, b_path, label, flags=None, seeds=SEEDS):
    jobs = [(label, seat, seed, a_path, b_path, flags)
            for seat in (0, 1) for seed in seeds]
    with mp.Pool(6) as pool:
        margins = pool.map(run_game, jobs)
    wins = sum(1 for m in margins if m > 0)
    print(f"{label}: {wins}-{len(margins) - wins}  "
          f"mean {sum(margins)/len(margins):+,.0f}")
    for r in margins:
        if isinstance(r, tuple) and len(r) == 2 and isinstance(r[1], str) and r[1]:
            print(f"   first error: {r[1][:200]}")
            break


if __name__ == "__main__":
    mp.freeze_support()
    v12 = Path("agent/candidate_v12.py")
    v13 = Path("agent/candidate_v13.py")
    v11 = Path("agent/candidate_v11.py")
    v21 = Path("agent/opponents/notebooks/2026-08-24/boatlee_v21-r1-public-state-route-portfolio__main.py")
    quick = "--quick" in sys.argv
    if quick:
        SEEDS = SEEDS[:5]
    v10 = Path("agent/candidate_v10.py")
    more = [90271001, 90268811, 90264400, 90263117, 90261945,
            90260133, 90259090, 90257780, 90256102, 90254811]
    s3 = [90253100, 90252230, 90251111, 90250999, 90249490,
          90248123, 90247001, 90246100, 90245009, 90244090]
    battery(v13, v12, "v13-fert vs v12 s1", seeds=SEEDS)
    battery(v13, v12, "v13-fert vs v12 s2", seeds=more)
    battery(v13, v12, "v13-fert vs v12 s3", seeds=s3)
    battery(v13, v11, "v13-fert vs v11 s1", seeds=SEEDS)
    battery(v13, v11, "v13-fert vs v11 s2", seeds=more)
    battery(v13, v11, "v13-fert vs v11 s3", seeds=s3)
