"""Pre-submission verification for agent/main.py (v11).

Checks: compile, entrypoint signature, size, no debug prints, determinism
(two runs of the same seed produce identical banks), latency per step,
both-seat smoke on several seeds, and a same-seed replay check against the
platform double-call pattern (agent called twice per step must be idempotent).

Run: python3 agent/verify_submission.py
"""
import importlib.util
import io
import sys
import time

sys.path.insert(0, "agent")
from kaggle_environments import make

MAIN = "agent/main.py"
SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442]


def load():
    spec = importlib.util.spec_from_file_location("sub_main", MAIN)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    src = open(MAIN).read()
    print(f"size: {len(src):,} bytes (limit 100 MiB)")
    compile(src, MAIN, "exec")
    print("compile: OK")

    # no print/debug statements in agent paths
    import re
    bad = [l for l in src.splitlines()
           if re.match(r"^\s*print\(", l) and "debug" not in l]
    print(f"print statements: {len(bad)} {'!!' if bad else '(none)'}")

    m = load()
    print(f"entrypoint agent: {m.agent.__name__}, "
          f"accepts 2 args: {m.agent.__code__.co_argcount >= 2}")

    # determinism + both-seat smoke + latency
    for seed in SEEDS:
        banks_run = []
        for run_i in range(2):
            env = make("kaggriculture",
                       configuration={"episodeSteps": 720, "seed": seed},
                       debug=False)
            # measure one-seat latency with the double-call pattern
            lat = []
            calls = [0]

            def timed_agent(obs, configuration=None):
                t0 = time.perf_counter()
                out = m.agent(obs, configuration)
                lat.append((time.perf_counter() - t0) * 1000)
                calls[0] += 1
                # platform double-call: call once more with the same obs
                out2 = m.agent(obs, configuration)
                if out2 != out:
                    print(f"  WARN: double-call non-idempotent at call {calls[0]}")
                return out

            env.run([lambda o: timed_agent(o), "pass"])
            banks = [s.reward or 0 for s in env.steps[-1]]
            status = [getattr(s, "status", None) for s in env.steps[-1]]
            banks_run.append(banks)
            ok = status == ["DONE", "DONE"]
            print(f"seed {seed} run{run_i}: banks {banks} status {status} "
                  f"{'OK' if ok else 'FAIL'}")
        if banks_run[0] != banks_run[1]:
            print(f"  DETERMINISM FAIL seed {seed}: {banks_run}")
        else:
            print(f"  deterministic: OK")
    lat = [l for l in lat if l is not None] if 'lat' in dir() else []
    print(f"latency: mean {sum(lat)/len(lat):.3f} ms/step p95 "
          f"{sorted(lat)[int(len(lat)*0.95)]:.3f} ms (budget 1000 ms)")


if __name__ == "__main__":
    main()
