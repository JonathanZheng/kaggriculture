import importlib.util
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent.parent


def build():
    subprocess.run([sys.executable, str(ROOT / "agent" / "build_v7_main.py")],
                   check=True, capture_output=True)
    return ROOT / "agent" / "candidate_v7.py"


def load(path):
    spec = importlib.util.spec_from_file_location("candidate_v7", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_build_produces_a_self_contained_file():
    path = build()
    src = path.read_text()
    assert "from .constants import" not in src
    assert "from .economy import" not in src
    assert "kaggle_environments" not in src


def test_built_file_plays_a_game():
    from kaggle_environments import make
    mod = load(build())
    env = make("kaggriculture",
               configuration={"episodeSteps": 720, "seed": 90288225}, debug=True)
    env.run([lambda obs: mod.agent(obs), "pass"])
    final = env.steps[-1]
    assert [s.status for s in final] == ["DONE", "DONE"]
    assert (final[0].reward or 0) > 40_000


def test_built_file_matches_the_module_agent():
    """Concatenation must not change behaviour."""
    from kaggle_environments import make

    from agent.v7.policy import PolicyAgent
    mod = load(build())

    env_a = make("kaggriculture",
                 configuration={"episodeSteps": 240, "seed": 90285442}, debug=True)
    a = PolicyAgent()
    env_a.run([lambda obs: a(obs), "pass"])

    env_b = make("kaggriculture",
                 configuration={"episodeSteps": 240, "seed": 90285442}, debug=True)
    env_b.run([lambda obs: mod.agent(obs), "pass"])

    assert (env_a.steps[-1][0].reward or 0) == (env_b.steps[-1][0].reward or 0)
