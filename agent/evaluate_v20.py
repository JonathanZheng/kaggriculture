"""Isolated, parallel head-to-head evaluation with explicit error accounting.

Example:
    python3 agent/evaluate_v20.py --candidate agent/v20/main.py \
        --opponent agent/v19/main.py --intervals 12 24 --output /tmp/v20.jsonl

Poll the output at one-minute intervals. Each JSONL row is a completed game;
the adjacent .meta.json records source hashes and the exact experiment setup.
"""

import argparse
import contextlib
import copy
import hashlib
import importlib.metadata
import importlib.util
import inspect
import json
import multiprocessing
import os
from pathlib import Path
import sys
import time
import traceback

SEEDS = [90288225, 90289073, 90286817, 90285497, 90285442,
         90283301, 90274697, 90273999, 90267571, 90265401]


def load_agent(path, name):
    if path == "pass":
        return None
    path = Path(path).resolve()
    if path.is_dir():
        sys.path.insert(0, str(path))
        path /= "main.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def play(job):
    candidate, opponent, seed, seat, interval, disabled, loader, feature_env, *options = job
    action_reference = options[0] if options else None
    row = dict(seed=seed, seat=seat, interval=interval, disabled=disabled)
    started = time.monotonic()
    try:
        # A fresh process per game prevents imported modules, environment flags,
        # and the many inherited per-player caches leaking between episodes.
        os.environ[feature_env] = "0" if disabled else "1"
        with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
            from kaggle_environments import make
            from kaggle_environments.agent import get_last_callable

            modules = [load_agent(candidate, "candidate"), load_agent(opponent, "opponent")]
            reference = load_agent(action_reference, "reference") if action_reference else None
            reference_function = reference.agent if reference else None
            if reference and loader:
                reference_path = Path(reference.__file__)
                reference_function = get_last_callable(reference_path.read_text(), path=str(reference_path))
            action_checks = 0
            errors = []
            totals = [0.0, 0.0]
            maxima = [0.0, 0.0]

            def wrap(module, index):
                if module is None:
                    return lambda obs, cfg: {"farmer": ["PASS"], "hands": [], "market": []}
                function = module.agent
                if loader:
                    path = Path(module.__file__)
                    function = get_last_callable(path.read_text(), path=str(path))
                    modules[index] = function.__globals__
                two_args = len(inspect.signature(function).parameters) > 1

                def act(obs, cfg):
                    nonlocal action_checks
                    begin = time.monotonic()
                    try:
                        reference_obs = copy.deepcopy(obs) if index == 0 and reference else None
                        result = function(obs, cfg) if two_args else function(obs)
                        if reference_obs is not None:
                            expected = reference_function(reference_obs, cfg)
                            if expected != result:
                                raise AssertionError(f"action reference differs at step {obs.step}")
                            action_checks += 1
                        return result
                    except Exception:
                        errors.append(dict(agent=index, step=obs.step, traceback=traceback.format_exc()))
                        raise
                    finally:
                        elapsed = time.monotonic() - begin
                        totals[index] += elapsed
                        maxima[index] = max(maxima[index], elapsed)
                return act

            agents = [wrap(module, i) for i, module in enumerate(modules)]
            if seat:
                agents.reverse()
            env = make("kaggriculture", configuration={
                "episodeSteps": 720, "seed": seed,
                "townCenterSellInterval": interval,
            }, debug=True)
            env.run(agents)
            final = env.steps[-1]
            banks = [state.reward for state in final]
            statuses = [state.status for state in final]
            namespace = modules[0] if isinstance(modules[0], dict) else vars(modules[0])
            telemetry = {key: value for key, value in namespace.items()
                         if key.startswith(("_V20_", "_V21_")) and key.endswith("REPORT")}
            valid = (statuses == ["DONE", "DONE"] and len(env.steps) == 720
                     and not errors and all(bank is not None for bank in banks)
                     and not any(report.get("errors", 0) for report in telemetry.values()))
            row.update(valid=valid, banks=banks, statuses=statuses, steps=len(env.steps),
                       errors=errors, telemetry=telemetry, total_seconds=totals,
                       action_reference_checks=action_checks,
                       max_call_seconds=maxima,
                       margin=banks[seat] - banks[1 - seat] if valid else None)
    except Exception:
        row.update(valid=False, error=traceback.format_exc(), margin=None)
    row["seconds"] = time.monotonic() - started
    return row


def source_hash(path):
    if path == "pass":
        return None
    path = Path(path)
    if path.is_dir():
        path /= "main.py"
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--opponent", default="agent/v19/main.py")
    parser.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    parser.add_argument("--intervals", nargs="+", type=int, default=[12, 24])
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--all-combinations", action="store_true",
                        help="small symmetry checks only; default is one game per seed")
    parser.add_argument("--disabled", action="store_true", help="disable the selected feature for a control")
    parser.add_argument("--feature-env", default="V20_ENABLED",
                        help="feature switch used by --disabled (e.g. V21_ENABLED)")
    parser.add_argument("--action-reference", help="verify candidate actions against this policy on identical observations")
    parser.add_argument("--loader", action="store_true", help="execute Kaggle's last-callable entry point")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.workers < 1 or any(interval < 1 for interval in args.intervals):
        parser.error("workers and intervals must be positive")
    version = importlib.metadata.version("kaggle-environments")
    if version != "1.32.7":
        parser.error(f"expected kaggle-environments 1.32.7, found {version}")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    metadata = dict(vars(args), engine_version=version,
                    candidate_sha256=source_hash(args.candidate),
                    opponent_sha256=source_hash(args.opponent),
                    action_reference_sha256=source_hash(args.action_reference) if args.action_reference else None)
    output.with_suffix(".meta.json").write_text(json.dumps(metadata, indent=2) + "\n")
    assignments = ([(seed, seat, interval) for seed in args.seeds
                    for interval in args.intervals for seat in (0, 1)]
                   if args.all_combinations else
                   [(seed, (index // len(args.intervals)) % 2,
                     args.intervals[index % len(args.intervals)])
                    for index, seed in enumerate(args.seeds)])
    jobs = [(args.candidate, args.opponent, seed, seat, interval, args.disabled, args.loader,
             args.feature_env, args.action_reference)
            for seed, seat, interval in assignments]
    rows = []
    with output.open("w") as stream, multiprocessing.get_context("spawn").Pool(
            args.workers, maxtasksperchild=1) as pool:
        for row in pool.imap_unordered(play, jobs):
            rows.append(row)
            stream.write(json.dumps(row) + "\n")
            stream.flush()
            print(f"{len(rows)}/{len(jobs)} seed={row['seed']} seat={row['seat']} "
                  f"interval={row['interval']} valid={row['valid']} margin={row['margin']}", flush=True)
    for interval in args.intervals:
        margins = [row["margin"] for row in rows if row["interval"] == interval and row["valid"]]
        if margins:
            print(f"interval={interval}: W/L/T={sum(m > 0 for m in margins)}/"
                  f"{sum(m < 0 for m in margins)}/{sum(m == 0 for m in margins)} "
                  f"mean={sum(margins) / len(margins):+.1f} min={min(margins):+.0f}")
    if not all(row["valid"] for row in rows):
        raise SystemExit("FAILED: invalid games are excluded from win/loss counts")
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
