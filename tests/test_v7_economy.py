import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

import pytest
from kaggle_environments.envs.kaggriculture import kaggriculture as eng

from agent.v7 import constants as c
from agent.v7 import economy


@pytest.mark.parametrize("item", list(c.MARKET_PARAMS))
def test_price_matches_engine_across_the_curve(item):
    """Both sides of equilibrium, across the hinge knee, out to the floor."""
    offsets = list(range(-2000, 2001, 7))
    for off in offsets:
        inv = c.MARKET_I0 + off
        assert economy.market_price(item, inv) == eng.market_price(item, inv), (
            f"{item} at inventory {inv}")


def test_hinge_knee_is_exact():
    """f(T) == 1 by construction, so price at depth T is base * (1 + target)."""
    assert economy.shape("hinge", 450, 450) == pytest.approx(1.0)
    assert economy.market_price("CARROT", c.MARKET_I0 - 450) == 70


def test_hinge_runs_away_past_the_knee():
    """The premise of the whole agent: carrot at 2x T is worth far above base."""
    assert economy.market_price("CARROT", c.MARKET_I0 - 900) == 385


def test_price_floor():
    assert economy.market_price("MELON", c.MARKET_I0 + 5000) == 1


def test_depth():
    assert economy.depth(9_700) == 300
    assert economy.depth(10_200) == -200
