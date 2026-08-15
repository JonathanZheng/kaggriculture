import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import pytest
from kaggle_environments import make

from agent.v7.policy import agent


def run(opponent, seed, steps=720):
    env = make("kaggriculture",
               configuration={"episodeSteps": steps, "seed": seed}, debug=True)
    env.run([lambda obs: agent(obs), opponent])
    final = env.steps[-1]
    return [s.reward or 0 for s in final], [s.status for s in final], env


def test_survives_a_full_season_without_erroring():
    banks, status, env = run("pass", 90288225)
    assert status == ["DONE", "DONE"], f"agent errored: {status}"
    assert banks[0] > 3000, f"agent lost money: {banks[0]}"


def test_beats_the_pass_agent_by_a_wide_margin():
    banks, _status, _env = run("pass", 90289073)
    assert banks[0] > 35_000


def test_emits_one_action_per_hand():
    """A short game is enough: hands appear from the first hire onward.

    env.steps[i].action was built from env.steps[i-1].observation (the
    framework records the action next to the post-step state), so compare
    each action against the observation that produced it.
    """
    _banks, _status, env = run("pass", 90286817, steps=120)
    for i in range(1, len(env.steps)):
        act = env.steps[i][0].action
        if not isinstance(act, dict):
            continue
        prev_obs = env.steps[i - 1][0].observation
        n_hands = len(prev_obs["farms"][0].get("hands") or [])
        assert len(act.get("hands") or []) == n_hands


def test_never_exceeds_the_market_order_cap():
    _banks, _status, env = run("pass", 90285497, steps=240)
    for step in env.steps:
        act = step[0].action
        if isinstance(act, dict):
            assert len(act.get("market") or []) <= 10


def test_survives_a_malformed_observation():
    """A raised exception forfeits the episode, so the agent must not raise."""
    assert agent({}) == {"farmer": ["PASS"], "hands": [], "market": []}
    assert agent({"farms": None, "private": None}) == {
        "farmer": ["PASS"], "hands": [], "market": []}


@pytest.mark.parametrize("seed", [90288225, 90289073, 90286817])
def test_trades_the_meta_items(seed):
    """The meta mimic must trade like the field: milk, wool, strawberry and
    fertilizer volumes comparable to the measured #1-player strategy (6 cows /
    8 sheep, melons day 0, late carrots)."""
    _banks, _status, env = run("pass", seed)
    sold = {}
    for step in env.steps:
        act = step[0].action
        if not isinstance(act, dict):
            continue
        for order in act.get("market") or []:
            if order and order[0] == "SELL":
                sold[order[1]] = sold.get(order[1], 0) + int(order[2])
    assert sold.get("MILK", 0) > 100, f"milk {sold.get('MILK', 0)}"
    assert sold.get("WOOL", 0) > 60, f"wool {sold.get('WOOL', 0)}"
    assert sold.get("STRAWBERRY", 0) > 40, f"strawberry {sold.get('STRAWBERRY', 0)}"
    assert sold.get("FERTILIZER", 0) > 100, f"fertilizer {sold.get('FERTILIZER', 0)}"
