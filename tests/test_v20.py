"""Market contracts and the production loader, independent of match outcomes."""

import copy
from collections import Counter
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def policy():
    path = ROOT / "agent/v20/main.py"
    spec = importlib.util.spec_from_file_location("v20_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def observation(policy, shed):
    inventory = {item: 10000 for item in policy.PRODUCTS}
    inventory.update(MILK=10020, WOOL=10015, STRAWBERRY=10010)
    farm = {"money": 5000, "farmer": [4, 4], "hands": [], "hires_today": 0,
            "tiles": [[None] * 10 for _ in range(10)]}
    return {"step": 300, "player": 0, "farms": [farm, copy.deepcopy(farm)],
            "private": {"shed": shed, "seeds": {}, "inventories": [{"MILK": 3}]},
            "market": {"inventory": inventory,
                       "prices": {item: policy._r37_market_price(item, count)
                                  for item, count in inventory.items()}},
            "town": {"unlocked_shops": []}}


def totals(orders):
    result = Counter()
    for order in orders:
        if len(order) >= 3:
            result[tuple(order[:2])] += order[2]
    return result


def test_build_is_reproducible_and_loader_selects_agent(policy):
    from kaggle_environments.agent import get_last_callable

    source = (ROOT / "agent/v20/main.py").read_bytes()
    assert source == ((ROOT / "agent/v19/main.py").read_bytes() + b"\n\n"
                      + (ROOT / "agent/v20/overlay.py").read_bytes())
    entry = get_last_callable(source.decode())
    assert entry is entry.__globals__["agent"]
    assert entry.__name__ == "agent"


def test_sale_respects_pickups_drops_inputs_and_slot_limit(policy):
    obs = observation(policy, {"MILK": 8, "WOOL": 5, "WHEAT": 9, "FERTILIZER": 7})
    action = {"farmer": ["PICKUP", "MILK", 4], "hands": [],
              "market": [["SELL", "MILK", 2], ["BUY_PRODUCT", "WHEAT", 1]]}
    before = copy.deepcopy(action)
    out = policy._v20_sell_stock(obs, action)
    assert action == before
    assert totals(out["market"])["SELL", "MILK"] == 4
    assert totals(out["market"])["SELL", "WOOL"] == 5
    assert not totals(out["market"])["SELL", "WHEAT"]
    assert not totals(out["market"])["SELL", "FERTILIZER"]
    assert ["BUY_PRODUCT", "WHEAT", 1] in out["market"]

    action["farmer"] = ["DROP"]
    out = policy._v20_sell_stock(obs, action)
    assert totals(out["market"])["SELL", "MILK"] == 11
    action["market"] = [["BUY_SEED", "CARROT", 1] for _ in range(10)]
    assert policy._v20_sell_stock(obs, action) == action
    obs["step"] = 712
    assert policy._v20_sell_stock(obs, before) == before


def test_split_conserves_orders_and_improves_actual_engine_margin(policy):
    import kaggle_environments.envs.kaggriculture.kaggriculture as engine

    obs = observation(policy, {"MILK": 12, "WOOL": 8, "STRAWBERRY": 10})
    action = {"farmer": ["PASS"], "hands": [], "market": [
        ["BUY_SEED", "CARROT", 1], ["SELL", "MILK", 12]]}
    before = copy.deepcopy(action)
    result = policy._v20_split_sale(obs, action)
    assert result != action  # Exercise an accepted split, not just an abstention.
    assert action == before
    assert totals(result["market"]) == totals(action["market"])
    assert len(result["market"]) <= 10
    assert result["farmer"] == action["farmer"]

    def execute(orders):
        market = copy.deepcopy(obs["market"])
        farms = [{"money": 5000}, {"money": 5000}]
        states = [SimpleNamespace(
            observation=SimpleNamespace(market=market, farms=farms,
                                        private=copy.deepcopy(obs["private"])),
            action={"market": queue}) for queue in (orders, action["market"])]
        engine._process_market(states, SimpleNamespace(configuration={}))
        return farms[0]["money"] - farms[1]["money"]

    assert execute(action["market"]) == 0
    assert execute(result["market"]) > 0


def test_full_queue_is_never_split(policy):
    obs = observation(policy, {"MILK": 12, "WOOL": 8})
    action = {"farmer": ["PASS"], "hands": [],
              "market": [["SELL", "MILK", 12], ["SELL", "WOOL", 8]]
                        + [["BUY_SEED", "CARROT", 1] for _ in range(8)]}
    assert policy._v20_split_sale(obs, action) == action


def test_reorder_requires_independently_funded_purchases(policy):
    obs = observation(policy, {"MILK": 12, "WOOL": 8})
    action = {"farmer": ["PASS"], "hands": [], "market": [
        ["SELL", "WOOL", 8], ["BUY_SEED", "CARROT", 1], ["SELL", "MILK", 12]]}
    funded = policy._v20_final_reorder(obs, action)
    assert funded != action
    assert totals(funded["market"]) == totals(action["market"])
    assert funded["market"][1] == action["market"][1]
    obs["farms"][0]["money"] = 0
    assert policy._v20_final_reorder(obs, action) == action


def test_reorder_preserves_capacity_limited_buy_fills(policy):
    obs = observation(policy, {"MILK": 60, "WOOL": 39})
    obs["farms"][0]["money"] = 100000
    action = {"farmer": ["PASS"], "hands": [], "market": [
        ["SELL", "WOOL", 1], ["BUY_PRODUCT", "WHEAT", 10], ["SELL", "MILK", 20]]}
    # Moving the large sale first would increase wheat fills from two to ten,
    # changing production inputs. The reorder must keep the inherited fills.
    assert policy._v20_final_reorder(obs, action) == action
