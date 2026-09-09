import multiprocessing as mp
import sys
import importlib.util

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442,
         90283301, 90274697, 90273999, 90267571, 90265401]
OPPS = {
    "v14": "agent/candidate_v14_C16.py",
    "v43": "agent/opponents/notebooks/2026-08-24/kaitofukami_v43__main.py",
    "HF": "agent/opponents/notebooks/2026-09-02/harvestforge_2900.py",
}
CAND = sys.argv[1] if len(sys.argv) > 1 else "agent/candidate_v15_AD.py"


def load(p, n):
    spec = importlib.util.spec_from_file_location(n, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run_game(args):
    cand, opp, seat, seed = args
    try:
        a_mod = load(cand, f"c_{opp}_{seat}_{seed}")
        b_mod = load(OPPS[opp], f"o_{opp}_{seat}_{seed}")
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
        m = banks[0] - banks[1] if seat == 0 else banks[1] - banks[0]
        return (opp, m)
    except Exception as e:  # noqa: BLE001
        print("ERR", opp, seat, seed, e, flush=True)
        return (opp, -1_000_000)


def main():
    mp.freeze_support()
    for opp in ("v14", "v43", "HF"):
        jobs = [(CAND, opp, seat, seed) for seat in (0, 1) for seed in SEEDS]
        with mp.Pool(6) as pool:
            rows = pool.map(run_game, jobs)
        margins = [r[1] for r in rows]
        wins = sum(1 for m in margins if m > 0)
        print(f"AD vs {opp}: {wins}-{len(margins)-wins} "
              f"mean {sum(margins)/len(margins):+,.0f}", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
