"""Our transcribed engine tables must match the installed engine exactly."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from kaggle_environments.envs.kaggriculture import kaggriculture as eng

from agent.v7 import constants as c


def test_crops_match_engine():
    assert c.CROPS == eng.CROPS


def test_animals_match_engine():
    assert c.ANIMALS == eng.ANIMALS


def test_products_match_engine():
    assert c.PRODUCTS == eng.PRODUCTS


def test_shops_match_engine():
    assert c.SHOPS == eng.SHOPS


def test_town_center_products_match_engine():
    assert c.TOWN_CENTER_PRODUCTS == eng.TOWN_CENTER_PRODUCTS


def test_market_params_match_engine():
    assert c.MARKET_PARAMS == eng.MARKET_PARAMS


def test_scalars_match_engine():
    assert c.MARKET_I0 == eng.MARKET_I0
    assert c.PRICE_FLOOR == eng.PRICE_FLOOR
    assert c.HINGE_GAIN == eng.HINGE_GAIN
    assert c.FARMER_MOVES == eng.FARMER_MOVES


def test_carrot_uses_hinge():
    """The 1.32.7 rebalance is the whole premise of this agent."""
    for item in ("CARROT", "TOMATO", "EGG"):
        assert c.MARKET_PARAMS[item]["below_func"] == "hinge"
