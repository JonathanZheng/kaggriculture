"""v14/v15 vs the cloned loss-opponents.
Usage: python3 agent/h2h_clones.py [--quick]
"""
import multiprocessing as mp
import sys
import importlib.util
from pathlib import Path

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301,
         90274697, 90273999, 90267571, 90265401]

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
    a = Path(sys.argv[1]) if len(sys.argv) > 1 else CAND / "candidate_v14_C16.py"
    quick = "--quick" in sys.argv
    seeds = SEEDS[:5] if quick else SEEDS
    clones = CAND / "opponents" / "clones"
    for name in ("wennan_cao", "an_v1", "grigorii_iu", "ujjwal_pardeshi"):
        battery(a, clones / f"clone_{name}.py", f"{a.stem} vs clone-{name}", seeds=seeds)
