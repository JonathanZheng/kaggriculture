"""A/B: AqibRaza (current-meta milk tape) vs our shipped agents + notebooks.

Run: python3 agent/h2h_aqib.py
"""
import json
import multiprocessing as mp
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from extended_pool import ROUND_SEEDS
from route_lib import RouteAgent


def _build(spec):
    if spec["type"] == "module":
        import importlib.util
        mod = importlib.util.module_from_spec(
            importlib.util.spec_from_file_location(
                "opp_" + pathlib.Path(spec["path"]).stem, spec["path"]))
        importlib.util.spec_from_file_location
        spec_obj = importlib.util.spec_from_file_location(
            "opp_" + pathlib.Path(spec["path"]).stem, spec["path"])
        mod = importlib.util.module_from_spec(spec_obj)
        spec_obj.loader.exec_module(mod)
        return mod.agent
    if spec["type"] == "route":
        config = dict(spec.get("config", {}))
        return RouteAgent(spec["tape"], **config)
    raise ValueError(spec["type"])


def _game(task):
    from screen import run_game
    a_spec, b_spec, seed, seat = task
    a, b = _build(a_spec), _build(b_spec)
    if seat == 0:
        bank, status = run_game(a, b, seed)
        us, them = bank[0], bank[1]
    else:
        bank, status = run_game(b, a, seed)
        us, them = bank[1], bank[0]
    if status[0] == "DONE" and status[1] == "DONE":
        return {"win": us > them, "margin": us - them}
    return {"win": False, "margin": -10 ** 9, "error": status}


def h2h(label, a_spec, b_spec, seeds=ROUND_SEEDS[:10], workers=7):
    tasks = [(a_spec, b_spec, seed, seat) for seed in seeds for seat in (0, 1)]
    with mp.Pool(processes=workers) as pool:
        rows = pool.map(_game, tasks)
    wins = sum(1 for r in rows if r["win"])
    margins = [r["margin"] for r in rows if r["margin"] != -10 ** 9]
    errors = sum(1 for r in rows if r.get("error"))
    print(f"{label:48s} {wins:2}-{len(rows)-wins:2} margin "
          f"{sum(margins)/len(margins):+,.0f} errors {errors}")


def main():
    root = pathlib.Path(__file__).parent
    opp = root / "opponents"
    tape = json.loads((root / "routes/meta_routes/AqibRaza_ep92546369_s0.json").read_text())
    hazard = json.loads((root / "routes/gold_hazard.json").read_text())
    module = lambda p: {"type": "module", "path": str(p)}
    aqib_plain = {"type": "route", "tape": tape, "config": {"impact": True}}
    aqib_plus = {"type": "route", "tape": tape,
                 "config": {"impact": True, "preempt": True, "dayplan": True,
                            "hazard": hazard}}
    v2 = module(opp / "ours_v2_preempt_dayplan_main.py")
    v5 = module(opp / "ours_v5_oldhazard_main.py")
    v6 = module(root / "candidate_v6m20.py")
    a44 = module(opp / "44_main.py")

    h2h("AqibRaza(plain) vs v2", aqib_plain, v2)
    h2h("AqibRaza(plain) vs v5", aqib_plain, v5)
    h2h("AqibRaza(plain) vs v6m20", aqib_plain, v6)
    h2h("AqibRaza(plain) vs 44", aqib_plain, a44)
    h2h("AqibRaza(preempt+dayplan) vs v5", aqib_plus, v5)
    h2h("AqibRaza(preempt+dayplan) vs 44", aqib_plus, a44)


if __name__ == "__main__":
    mp.freeze_support()
    main()
