"""CMA-ES tuning of RouteAgent wrapper params against the extended pool.

Flat parallel design: a generation of lambda candidates is evaluated by one
pool.map over (candidate, opponent, seed, seat) tasks, so CPU parallelism is
used both across candidates and across games. Deterministic fitness (fixed
seeds), no noise control needed.

Params (9):
    preempt_threshold         [0.2, 1.0]  float
    preempt_fraction          [0.5, 4.0]  float
    preempt_max_batch         [5, 80]     int (round)
    preempt_cooldown          [0, 5]      int (round)
    preempt_max_clone_distance [2, 20]    int (round)
    impact                    {0,1}       int (round)
    terminal                  {0,1}       int (round)
    feed_insurance            {0,1}       int (round)
    retry_buys                {0,1}       int (round)

Fitness = -(wins*100_000 + total_margin) over LIVE games only: constant big
margins (boatlee/flexonafft/rahuljiwane) would drown the preemption signal
(clone-match margins ~±500) in a pure-margin score, so win count dominates
and margin breaks ties. The cf leg is excluded from tuning and applied
during final validation.

Run: python3 agent/tune_cma.py [--gens N] [--seeds N] [--workers N]
"""
import argparse
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import cma
from extended_pool import all_descriptors, ROUND_SEEDS

AGENT_DIR = pathlib.Path(__file__).parent

PARAM_BOUNDS = [
    ("preempt_threshold", 0.2, 1.0, "float"),
    ("preempt_fraction", 0.5, 4.0, "float"),
    ("preempt_max_batch", 5, 80, "int"),
    ("preempt_cooldown", 0, 5, "int"),
    ("preempt_max_clone_distance", 2, 20, "int"),
    ("impact", 0.0, 1.0, "bin"),
    ("terminal", 0.0, 1.0, "bin"),
    ("feed_insurance", 0.0, 1.0, "bin"),
    ("retry_buys", 0.0, 1.0, "bin"),
]
DEFAULTS = {"preempt": True, "hazard": None, "impact": True, "terminal": True,
            "retry_buys": False, "feed_insurance": True}
NAMES = [p[0] for p in PARAM_BOUNDS]


def _config_from_x(x):
    config = dict(DEFAULTS)
    for (name, lo, hi, kind), value in zip(PARAM_BOUNDS, x):
        if kind in ("int", "bin"):
            value = int(round(value))
        config[name] = value
    return config


def _play(task):
    from route_lib import RouteAgent
    from screen import run_game
    x, tape, hazard, desc, seed, seat = task
    config = _config_from_x(x)
    if config.get("preempt") and config.get("hazard") is None:
        config["hazard"] = hazard
    ours = RouteAgent(tape, **config)
    try:
        if desc["mode"] == "cf":
            from route_lib import ReplayAgent
            opp = ReplayAgent(desc["tape"])
        else:
            from extended_pool import load_module
            opp = load_module(desc["path"], "opp_" + pathlib.Path(desc["path"]).stem).agent
        if seat == 0:
            bank, status = run_game(ours, opp, seed)
            us, them = bank[0], bank[1]
        else:
            bank, status = run_game(opp, ours, seed)
            us, them = bank[1], bank[0]
        if status[0] == "DONE" and status[1] == "DONE":
            return {"win": us > them, "margin": us - them}
        return {"win": False, "margin": -10 ** 9}
    except Exception:  # noqa: BLE001
        return {"win": False, "margin": -10 ** 9}


def build_tasks(x, tape, hazard, opponents, seeds_per_live):
    tasks = []
    for desc in opponents:
        if desc["mode"] != "live":
            continue
        for seed in ROUND_SEEDS[:seeds_per_live]:
            tasks.append((x, tape, hazard, desc, seed, 0))
            tasks.append((x, tape, hazard, desc, seed, 1))
    return tasks


class FlatFitness:
    def __init__(self, tape, hazard, opponents, seeds_per_live, workers):
        self.tape = tape
        self.hazard = hazard
        self.opponents = opponents
        self.seeds_per_live = seeds_per_live
        self.workers = workers
        self.n_games = len(build_tasks([0.5] * len(NAMES), tape, hazard,
                                       opponents, seeds_per_live))
        self.n_evals = 0
        self._pool = None

    @property
    def pool(self):
        if self._pool is None:
            self._pool = mp.Pool(processes=self.workers)
        return self._pool

    def close(self):
        if self._pool is not None:
            self._pool.close()
            self._pool.join()
            self._pool = None

    def __call__(self, xs):
        tasks = []
        for x in xs:
            tasks.extend(build_tasks(x, self.tape, self.hazard,
                                     self.opponents, self.seeds_per_live))
        rows = self.pool.map(_play, tasks)
        scores = []
        per_candidate = len(tasks) // len(xs)
        for i in range(len(xs)):
            chunk = rows[i * per_candidate:(i + 1) * per_candidate]
            wins = sum(1 for r in chunk if r["win"])
            margins = [r["margin"] for r in chunk if r["margin"] != -10 ** 9]
            total = sum(margins) if margins else -10 ** 9
            scores.append(-(wins * 100_000 + total))
        self.n_evals += len(xs)
        return scores


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gens", type=int, default=8)
    ap.add_argument("--seeds", type=int, default=3, help="round seeds per live opponent")
    ap.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    ap.add_argument("--lambda", dest="lam", type=int, default=16)
    ap.add_argument("--maxfevals", type=int, default=0, help="budget cap (0 = auto)")
    args = ap.parse_args()

    tape = json.loads((AGENT_DIR / "routes" / "v22_route.json").read_text())
    hazard = json.loads((AGENT_DIR / "routes" / "gold_hazard.json").read_text())
    opponents = all_descriptors()
    fitness = FlatFitness(tape, hazard, opponents, args.seeds, args.workers)
    budget = args.maxfevals or args.gens * args.lam
    print(f"CMA-ES: {len(NAMES)} params, lambda={args.lam}, budget={budget}, "
          f"{fitness.n_games} games/candidate, {len(opponents)} opponents")

    # x0: continuous midpoints + known-good binary defaults (round(0.5)==0 in
    # Python, so binaries at midpoint would all start OFF — waste generations)
    binary_defaults = {"impact": 1.0, "terminal": 1.0, "feed_insurance": 1.0,
                       "retry_buys": 0.0}
    x0 = []
    for name, lo, hi, kind in PARAM_BOUNDS:
        if kind == "bin":
            x0.append(binary_defaults[name])
        else:
            x0.append((lo + hi) / 2)
    sigma0 = 0.25
    bounds = [[p[1] for p in PARAM_BOUNDS], [p[2] for p in PARAM_BOUNDS]]
    es = cma.CMAEvolutionStrategy(x0, sigma0, {
        "bounds": bounds, "popsize": args.lam, "seed": 7, "verbose": -1,
    })
    t0 = time.time()
    best_score = None
    best_x = None
    try:
        while not es.stop() and es.countevals < budget:
            xs = es.ask()
            scores = fitness(xs)
            es.tell(xs, scores)
            for score, x in zip(scores, xs):
                if best_score is None or score < best_score:
                    best_score = score
                    best_x = list(x)
            print(f"gen {es.countiter}: best fitness {best_score:+,.0f} (evals "
                  f"{es.countevals}/{budget}, {time.time() - t0:.0f}s)")
    finally:
        fitness.close()
    print(f"\nstopped: {es.result[5]}")

    config = _config_from_x(best_x)
    print("best config:")
    for name, value in config.items():
        print(f"  {name}: {value}")
    out = AGENT_DIR / "routes" / "tuned_config.json"
    out.write_text(json.dumps({"config": config, "fitness": es.result[1],
                               "evals": es.countevals,
                               "wall_seconds": round(time.time() - t0)}, indent=2))
    print(f"saved: {out}")


if __name__ == "__main__":
    mp.freeze_support()
    main()
