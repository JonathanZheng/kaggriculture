"""v15 smoke tests: the shipped agent + the AD candidate must run standalone."""

import importlib.util
import pathlib
import subprocess
import sys

AGENT = pathlib.Path(__file__).resolve().parents[1] / "agent"


def _load(rel, name):
    sys.path.insert(0, str(AGENT))
    spec = importlib.util.spec_from_file_location(name, str(AGENT / rel))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _play(mod, seed=90285497):
    from kaggle_environments import make
    margins = []
    for seat in (0, 1):
        env = make("kaggriculture",
                   configuration={"episodeSteps": 720, "seed": seed}, debug=False)
        if seat == 0:
            env.run([lambda o, c=None: mod.agent(o, c), "pass"])
        else:
            env.run(["pass", lambda o, c=None: mod.agent(o, c)])
        final = env.steps[-1]
        assert [s.status for s in final] == ["DONE", "DONE"]
        assert (final[seat].reward or 0) > 100000
        margins.append(final[seat].reward or 0)
    return margins


def test_main_is_standalone_and_plays():
    mod = _load("main.py", "v15_main_test")
    assert callable(mod.agent)
    assert callable(mod._kaggle_submission_entrypoint)
    banks = _play(mod)
    assert all(b > 100000 for b in banks)


def test_ad_candidate_plays():
    mod = _load("candidate_v15_AD.py", "v15_ad_test")
    banks = _play(mod)
    assert all(b > 100000 for b in banks)


def test_v14_target_plays():
    mod = _load("candidate_v14_C16.py", "v14_test")
    banks = _play(mod)
    assert all(b > 100000 for b in banks)


def test_rebuild_matches_main():
    env = dict(__import__("os").environ, V15_VARIANT="AD")
    subprocess.run([sys.executable, str(AGENT / "build_v15_main.py")],
                   cwd=str(AGENT.parent), check=True, capture_output=True, env=env)
    assert (AGENT / "main.py").exists()
    built = (AGENT / "candidate_v15_AD.py").read_bytes()
    assert (AGENT / "main.py").read_bytes() == built
