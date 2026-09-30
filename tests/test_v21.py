"""Contracts for v21 deposits, two-turn movement, and market consolidation."""

import copy
import importlib.util
from pathlib import Path

import pytest

from tests.test_v20 import observation as market_observation, totals

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def policy():
    spec = importlib.util.spec_from_file_location("v21_test", ROOT / "agent/v21/main.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def observation(policy, shed):
    obs = market_observation(policy, shed)
    for farm in obs["farms"]:
        farm["unlocked_quadrants"] = ["NW"]
    return obs


def fields(obs, action):
    """Execute field commands with the installed engine, independently of v21."""
    from kaggle_environments.envs.kaggriculture import kaggriculture as engine

    farm, private = copy.deepcopy((obs["farms"][0], obs["private"]))
    for actor, command in enumerate([action["farmer"]] + action["hands"]):
        engine._apply_unit_action(farm, private, actor, command, 10, obs["step"] // 24, 24)
    return farm, private


def test_reproducible_build_and_production_entrypoint():
    from kaggle_environments.agent import get_last_callable

    source = (ROOT / "agent/v21/main.py").read_bytes()
    assert source == ((ROOT / "agent/v20/main.py").read_bytes() + b"\n\n"
                      + (ROOT / "agent/v21/overlay.py").read_bytes())
    entry = get_last_callable(source.decode())
    assert entry is entry.__globals__["agent"]
    assert entry.__name__ == "agent"


def test_disable_and_unsupported_configuration_pass_through(policy, monkeypatch):
    sentinel = {"farmer": ["PASS"], "hands": [], "market": []}
    monkeypatch.setattr(policy, "_V21_PARENT", lambda obs, cfg: sentinel)
    monkeypatch.setattr(policy, "_v21_delivery", lambda *args: pytest.fail("overlay ran"))
    obs = observation(policy, {})
    monkeypatch.setenv("V21_ENABLED", "0")
    assert policy.agent(obs) is sentinel
    monkeypatch.setenv("V21_ENABLED", "1")
    assert policy.agent(obs, {"shedCapacity": 200}) is sentinel


def test_idle_delivery_preserves_fields_and_inputs(policy):
    obs = observation(policy, {"WOOL": 4})
    obs["private"]["inventories"] = [{"MILK": 6, "WHEAT": 2, "FERTILIZER": 1}]
    action = {"farmer": ["CARE"], "hands": [], "market": []}
    original = copy.deepcopy((obs, action))
    result = policy._v21_delivery(obs, action)
    assert result["farmer"] == ["PLACE", "MILK", 6]
    assert totals(result["market"])["SELL", "MILK"] == 6
    before_farm, before = fields(obs, action)
    after_farm, after = fields(obs, result)
    assert after_farm == before_farm
    assert after["seeds"] == before["seeds"]
    assert after["inventories"] == [{"WHEAT": 2, "FERTILIZER": 1}]
    assert after["shed"] == {"WOOL": 4, "MILK": 6}
    assert (obs, action) == original


def test_delivery_preserves_productive_care_and_capacity(policy):
    from kaggle_environments.envs.kaggriculture import kaggriculture as engine

    obs = observation(policy, {})
    obs["farms"][0]["tiles"][4][4] = engine._new_animal("COW", 10)
    action = {"farmer": ["CARE"], "hands": [], "market": []}
    assert fields(obs, action)[0] != obs["farms"][0]
    assert policy._v21_delivery(obs, action) == action
    obs["farms"][0]["tiles"][4][4] = None
    obs["private"]["shed"] = {"WHEAT": 100}
    assert policy._v21_delivery(obs, action) == action
    obs["private"]["shed"] = {}
    action["market"] = [["BUY_SEED", "CARROT", 1] for _ in range(10)]
    assert policy._v21_delivery(obs, action) == action


@pytest.fixture
def courier(policy, monkeypatch):
    tape = [{"farmer": ["DROP"], "hands": []} for _ in range(720)]
    monkeypatch.setattr(policy._IMPL.chassis, "players", {0: {"route": 0}})
    monkeypatch.setattr(policy._IMPL.chassis, "routes", [tape, tape, tape])
    obs = observation(policy, {})
    obs["farms"][0]["farmer"] = [5, 4]
    obs["private"]["inventories"] = [{"MILK": 6}]
    return obs, {"farmer": ["WEST"], "hands": [], "market": []}


def test_courier_restores_position_and_inventory_after_two_turns(policy, courier):
    obs, action = courier
    state = {}
    result = policy._v21_courier(obs, action, state)
    assert result["farmer"] == ["PLACE", "MILK", 6]
    assert totals(result["market"])["SELL", "MILK"] == 6
    assert state == {"pending": {0: ["WEST"]}}
    drop = {"farmer": ["DROP"], "hands": [], "market": []}

    def second_turn(first, revised):
        next_obs = copy.deepcopy(obs)
        next_obs["farms"][0], next_obs["private"] = fields(obs, first)
        next_obs["step"] += 1
        next_action = policy._v21_courier(next_obs, drop, state) if revised else drop
        return fields(next_obs, next_action)

    # Without the intervening market sale, only the timing differs: both paths
    # finish with the same cargo in the shed and the same farmer position.
    assert second_turn(result, True) == second_turn(action, False)
    assert not state


@pytest.mark.parametrize("case", ["inputs", "full", "day_end", "terminal", "slots"])
def test_courier_rejects_unsafe_deposits(policy, courier, case):
    obs, action = courier
    if case == "inputs":
        obs["private"]["inventories"][0]["WHEAT"] = 1
    elif case == "full":
        obs["private"]["shed"] = {"WOOL": 95}
    elif case == "day_end":
        obs["step"] = 310
    elif case == "terminal":
        obs["step"] = 696
    elif case == "slots":
        action["market"] = [["BUY_SEED", "CARROT", 1] for _ in range(10)]
    state = {}
    assert policy._v21_courier(obs, action, state) == action
    assert not state


def test_consolidation_preserves_fixed_slots_and_quantities(policy):
    obs = observation(policy, {"MILK": 12, "WHEAT": 5})
    action = {"farmer": ["PASS"], "hands": [], "market": [
        ["SELL", "MILK", 3], ["BUY_SEED", "CARROT", 1],
        ["SELL", "MILK", 9], ["SELL", "WHEAT", 2]]}
    before = copy.deepcopy(action)
    result = policy._v21_consolidate(obs, action)
    assert result["market"] == [["SELL", "MILK", 12], ["BUY_SEED", "CARROT", 1],
                                ["SELL", "MILK", 0], ["SELL", "WHEAT", 2]]
    assert totals(result["market"]) == totals(action["market"])
    assert action == before
    obs["farms"][0]["money"] = 0
    assert policy._v21_consolidate(obs, action) == action


def test_consolidation_rejects_changed_inventory_flows(policy):
    obs = observation(policy, {"MILK": 20, "WOOL": 79})
    obs["farms"][0]["money"] = 100000
    # Combining the sales would free extra capacity before the wheat buy,
    # changing its fill from two units to ten.
    action = {"farmer": ["PASS"], "hands": [], "market": [
        ["SELL", "MILK", 1], ["BUY_PRODUCT", "WHEAT", 10], ["SELL", "MILK", 19]]}
    assert policy._v21_consolidate(obs, action) == action
