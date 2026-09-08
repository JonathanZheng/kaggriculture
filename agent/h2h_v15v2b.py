"""v15-v2b (peak 44/25 + liquidation) vs v43 + v14. 40 games each."""
import multiprocessing as mp
import sys
import importlib.util

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442,
         90283301, 90274697, 90273999, 90267571, 90265401]
V15 = "agent/candidate_v15_v2b.py"


def load(p, n):
    spec = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_game(args):
    label, seat, seed, a_path, b_path = args
    try:
        a_mod = load(a_path, f"a_{label}_{seat}_{seed}")
        b_mod = load(b_path, f"b_{label}_{seat}_{seed}")
        import inspect
        a, b = a_mod.agent, b_mod.agent
        if len(inspect.signature(a).parameters) == 1:
            a = lambda o, c=None, f=a: f(o)
        if len(inspect.signature(b).parameters) == 1:
            b = lambda o, c=None, f=b: f(o)
        from kaggle_environments import make
        env = make("kaggriculture",
                   configuration={"episodeSteps": 720, "seed": seed}, debug=False)
        if seat == 0:
            env.run([lambda o, c=None: a(o, c), lambda o, c=None: b(o, c)])
        else:
            env.run([lambda o, c=None: b(o, c), lambda o, c=None: a(o, c)])
        banks = [s.reward or 0 for s in env.steps[-1]]
        return banks[0] - banks[1] if seat == 0 else banks[1] - banks[0]
    except Exception as e:  # noqa: BLE001
        print("ERR", args[0], e, flush=True)
        return -1_000_000


def main():
    mp.freeze_support()
    for opp, name in (("agent/opponents/notebooks/2026-08-24/kaitofukami_v43__main.py", "v43"),
                      ("agent/candidate_v14_C16.py", "v14")):
        jobs = [(name, seat, seed, V15, opp) for seat in (0, 1) for seed in SEEDS]
        with mp.Pool(6) as pool:
            margins = pool.map(run_game, jobs)
        wins = sum(1 for m in margins if m > 0)
        print(f"v15-v2b vs {name}: {wins}-{len(margins)-wins} "
              f"mean {sum(margins)/len(margins):+,.0f}", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
