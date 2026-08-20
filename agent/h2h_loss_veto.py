"""Ladder-loss veto: candidate vs the recorded opponent tapes of our v10 losses.

Protocol (prvsiyan-style): for each recorded v10 ladder loss, replay the game
on the recorded seed with the OPPONENT'S recorded actions as a fixed tape and
the candidate playing live. A loss is "flipped" when the candidate's bank
exceeds the recorded opponent's bank. Requires flipping >= 60% of losses.

Parallel across games via multiprocessing (agents built inside workers).

Run:
    python3 agent/h2h_loss_veto.py --short           # subset (first 8 losses)
    python3 agent/h2h_loss_veto.py --candidate agent/main.py
"""
import argparse
import importlib.util
import json
import multiprocessing as mp
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).parent))

REPLAY = pathlib.Path(__file__).parent.parent / "replay"
OURS = "Jonathan Zheng"


def _init_worker():
    global _MOD_CACHE
    import kaggle_environments  # noqa: F401
    _MOD_CACHE = {}


def _load_cached(path):
    cached = _MOD_CACHE.get(str(path))
    if cached is None:
        spec = importlib.util.spec_from_file_location(
            "cand_" + pathlib.Path(str(path)).stem, str(path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cached = mod
        _MOD_CACHE[str(path)] = cached
    return cached


def recorded_tape(replay, seat):
    """[(farmer, hands, market)] per step, from the recorded seat."""
    out = []
    for state in replay["steps"]:
        if not state or seat >= len(state):
            out.append({"farmer": ["PASS"], "hands": [], "market": []})
            continue
        a = state[seat].get("action") or {}
        out.append({
            "farmer": a.get("farmer") or ["PASS"],
            "hands": a.get("hands") or [],
            "market": a.get("market") or [],
        })
    return out


class TapeAgent:
    def __init__(self, tape):
        self.tape = tape
        self.step = 0

    def __call__(self, obs):
        t = self.tape[min(self.step, len(self.tape) - 1)]
        self.step += 1
        return {"farmer": t["farmer"], "hands": t["hands"], "market": t["market"]}


def _worker(task):
    """task = (candidate_path, replay_path, cand_seat, seed)."""
    cand_path, replay_path, cand_seat, seed = task
    try:
        cand = _load_cached(cand_path).agent
        replay = json.loads(pathlib.Path(replay_path).read_text())
        names = (replay.get("info") or {}).get("TeamNames", [])
        opp_seat = 1 - cand_seat
        tape = recorded_tape(replay, opp_seat)
        from kaggle_environments import make
        env = make("kaggriculture",
                   configuration={"episodeSteps": 720, "seed": seed}, debug=False)
        tape_agent = TapeAgent(tape)
        if cand_seat == 0:
            env.run([lambda o: cand(o), lambda o: tape_agent(o)])
        else:
            env.run([lambda o: tape_agent(o), lambda o: cand(o)])
        final = env.steps[-1]
        banks = [s.reward or 0 for s in final]
        status = [getattr(s, "status", None) for s in final]
        if status == ["DONE", "DONE"]:
            margin = (banks[0] - banks[1]) if cand_seat == 0 else (banks[1] - banks[0])
            return {"ep": pathlib.Path(replay_path).stem,
                    "opp": names[opp_seat][:22] if len(names) > 1 else "?",
                    "win": margin > 0, "margin": margin,
                    "cand_bank": banks[cand_seat], "tape_bank": banks[opp_seat],
                    "error": None}
        return {"ep": pathlib.Path(replay_path).stem, "opp": "?", "win": False,
                "margin": -10 ** 9, "cand_bank": 0, "tape_bank": 0,
                "error": f"status {status}"}
    except Exception as e:  # noqa: BLE001
        return {"ep": pathlib.Path(replay_path).stem, "opp": "?", "win": False,
                "margin": -10 ** 9, "cand_bank": 0, "tape_bank": 0, "error": str(e)}


def find_losses():
    losses = []
    for p in sorted(REPLAY.glob("*.json")):
        if not p.stem.isdigit():
            continue
        try:
            r = json.loads(p.read_text())
        except Exception:  # noqa: BLE001
            continue
        if len(r.get("steps", [])) < 719:
            continue
        names = (r.get("info") or {}).get("TeamNames", [])
        if len(names) < 2 or not any(OURS in n for n in names):
            continue
        seat = next(i for i, n in enumerate(names) if OURS in n)
        banks = [s.get("reward") for s in r["steps"][-1]]
        if banks[seat] <= banks[1 - seat]:
            losses.append((str(p), seat, (r.get("info") or {}).get("seed")))
    return losses


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    ap.add_argument("--candidate", default="agent/main.py")
    args = ap.parse_args()

    losses = find_losses()
    if args.short:
        losses = losses[:8]
    cand_path = pathlib.Path(args.candidate).resolve()
    print(f"candidate {cand_path} | {len(losses)} recorded losses | "
          f"workers {args.workers}", flush=True)

    tasks = [(str(cand_path), rp, seat, seed) for rp, seat, seed in losses]
    t0 = time.time()
    with mp.Pool(processes=args.workers, initializer=_init_worker) as pool:
        results = pool.map(_worker, tasks)
    wall = time.time() - t0

    flips = 0
    valid = 0
    margins = []
    for r in results:
        if r["error"]:
            print(f"ep {r['ep']}: ERROR {r['error']}", flush=True)
            continue
        valid += 1
        flips += int(r["win"])
        margins.append(r["margin"])
        print(f"ep {r['ep']} vs {r['opp']:<24} m {r['margin']:+,.0f} "
              f"cand {r['cand_bank']:>8,.0f} tape {r['tape_bank']:>8,.0f} "
              f"{'FLIP' if r['win'] else 'no'}", flush=True)
    rate = flips / valid if valid else 0
    mean = sum(margins) / len(margins) if margins else 0
    print(f"\nflipped {flips}/{valid} ({rate:.0%})  mean margin {mean:+,.0f}  "
          f"({wall:.0f}s)", flush=True)
    print("gate: >= 60% required", flush=True)


if __name__ == "__main__":
    mp.freeze_support()
    main()
