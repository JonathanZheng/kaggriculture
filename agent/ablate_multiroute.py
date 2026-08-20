"""Ablate the multi-route agent (fixed labels): v10 vs the full agent with the
router forced to each route (lowercase labels), plus the yarn tapes.

Isolates whether the edge is the TAPE, the ROUTER (adaptivity), or the WRAPPER.
Router labels (from _kawa_actions): 10c4s_3q, 8c6s_3q, 6c8s_3q,
6c12s_4q_first_yarn, 6c12s_4q_second_yarn.

Run: python3 agent/ablate_multiroute.py [--seeds N] [--legs tape,forced,full]
"""
import argparse
import importlib.util
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, "agent")

FULL_SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442, 90283301]
LABELS = ["10c4s_3q", "8c6s_3q", "6c8s_3q",
          "6c12s_4q_first_yarn", "6c12s_4q_second_yarn"]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _init_worker():
    global _CACHE
    import kaggle_environments  # noqa: F401
    _CACHE = {}


def _load(name, path):
    if name not in _CACHE:
        _CACHE[name] = load(path, name)
    return _CACHE[name]


class TapeA:
    def __init__(self, tape):
        self.tape = tape
        self.step = 0

    def __call__(self, obs):
        t = self.tape[min(self.step, len(self.tape) - 1)] or {}
        self.step += 1
        return {"farmer": t.get("farmer") or ["PASS"],
                "hands": t.get("hands") or [], "market": t.get("market") or []}


def _worker(task):
    kind, route_name, seed, seat = task
    try:
        v10 = _load("v10", "agent/main.py").agent
        mr = _load("mr", "agent/opponents/notebooks/2026-08-20/boatlee_v20_main.py")
        if kind == "tape":
            opp = TapeA(getattr(mr, "_ACTIONS_" + route_name.upper()))
        elif kind == "forced":
            # patch in a fresh copy of the module per task so no cross-task leak
            mr2 = load("agent/opponents/notebooks/2026-08-20/boatlee_v20_main.py",
                       "mr_" + route_name)
            mr2._kawa_route_label = lambda obs, _r=route_name: _r
            opp = mr2.agent
        elif kind == "full":
            opp = mr.agent
        else:  # e279
            e279 = _load("e279", "agent/opponents/notebooks/e279_moe_agent.py")
            opp = TapeA(e279._ACTIONS)
        from kaggle_environments import make
        env = make("kaggriculture",
                   configuration={"episodeSteps": 720, "seed": seed}, debug=False)
        if seat == 0:
            env.run([lambda o: v10(o), lambda o: opp(o)])
        else:
            env.run([lambda o: opp(o), lambda o: v10(o)])
        banks = [s.reward or 0 for s in env.steps[-1]]
        status = [getattr(s, "status", None) for s in env.steps[-1]]
        if status == ["DONE", "DONE"]:
            m = (banks[0] - banks[1]) if seat == 0 else (banks[1] - banks[0])
            return {"win": m > 0, "margin": m}
        return {"win": False, "margin": -10 ** 9, "error": str(status)}
    except Exception as e:  # noqa: BLE001
        return {"win": False, "margin": -10 ** 9, "error": str(e)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=len(FULL_SEEDS))
    ap.add_argument("--legs", default="tape,forced,full,e279")
    args = ap.parse_args()
    seeds = FULL_SEEDS[:args.seeds]
    legs = args.legs.split(",")
    tasks = []
    labels = []
    for leg in legs:
        if leg == "tape":
            for r in LABELS:
                labels.append(f"tape:{r}")
                for seed in seeds:
                    tasks.append(("tape", r, seed, 0))
                    tasks.append(("tape", r, seed, 1))
        elif leg == "forced":
            for r in LABELS:
                labels.append(f"forced:{r}")
                for seed in seeds:
                    tasks.append(("forced", r, seed, 0))
                    tasks.append(("forced", r, seed, 1))
        elif leg in ("full", "e279"):
            labels.append(leg)
            for seed in seeds:
                tasks.append((leg, "", seed, 0))
                tasks.append((leg, "", seed, 1))
    print(f"{len(tasks)} games, workers {max(1, mp.cpu_count()-1)}", flush=True)
    with mp.Pool(processes=max(1, mp.cpu_count() - 1),
                 initializer=_init_worker) as pool:
        results = pool.map(_worker, tasks)
    idx = 0
    for label in labels:
        rows = results[idx: idx + 2 * len(seeds)]
        idx += 2 * len(seeds)
        wins = sum(1 for r in rows if r["win"])
        errs = sum(1 for r in rows if r.get("error"))
        margins = [r["margin"] for r in rows if r["margin"] != -10 ** 9]
        mean = sum(margins) / len(margins) if margins else 0
        print(f"v10 vs {label:<32} {wins:>2}-{len(rows)-wins:<2} "
              f"mean {mean:+,.0f} err {errs}", flush=True)


if __name__ == "__main__":
    mp.freeze_support()
    main()
