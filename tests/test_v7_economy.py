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


def test_drain_per_day_counts_shop_multiplier_and_town_center():
    """A single-product shop consumes double, and shops tick 6 times a day.
    The town center adds one of every product except fertilizer, once a day."""
    d = economy.drain_per_day(["PET_CAFE"])
    assert d["CARROT"] == 2 * 6 + 1
    assert d["WHEAT"] == 1
    assert d["FERTILIZER"] == 0


def test_drain_per_day_stacks_repeated_shops():
    """Shops are drawn with replacement, so demand for one item can multiply."""
    d = economy.drain_per_day(["PET_CAFE", "PET_CAFE", "FARMERS_MARKET"])
    assert d["CARROT"] == (2 * 6) + (2 * 6) + 6 + 1


def test_drain_per_day_empty_town():
    d = economy.drain_per_day([])
    assert d["CARROT"] == 1
    assert d["FERTILIZER"] == 0


def test_walk_revenue_matches_unit_by_unit_prices():
    inv = c.MARKET_I0 - 600
    expected = sum(economy.market_price("CARROT", inv + k) for k in range(50))
    assert economy.walk_revenue("CARROT", inv, 50) == expected


def test_walk_revenue_zero_qty():
    assert economy.walk_revenue("CARROT", c.MARKET_I0, 0) == 0


def test_hold_value_rises_with_horizon_when_market_drains():
    inv = c.MARKET_I0 - 400
    near = economy.hold_value("CARROT", inv, drain_day=19, horizon_days=1)
    far = economy.hold_value("CARROT", inv, drain_day=19, horizon_days=5)
    assert far > near


def test_sell_quantity_holds_a_shallow_draining_market():
    """Carrot barely below equilibrium: waiting is worth more than selling."""
    inv = c.MARKET_I0 - 20
    assert economy.sell_quantity("CARROT", inv, available=50,
                                 drain_day=19, horizon_days=3) == 0


def test_sell_quantity_sells_everything_into_a_deep_market():
    """900 units of depth dwarfs the 57 the town restores, so all 200 go."""
    inv = c.MARKET_I0 - 900
    q = economy.sell_quantity("CARROT", inv, available=200,
                              drain_day=19, horizon_days=3)
    assert q == 200


def test_sell_quantity_keeps_back_the_depth_the_town_will_restore():
    """Depth 100, town restores 19*3=57, so only the 43 above that are sold."""
    inv = c.MARKET_I0 - 100
    q = economy.sell_quantity("CARROT", inv, available=200,
                              drain_day=19, horizon_days=3)
    assert q == 43


def test_sell_quantity_never_exceeds_available():
    inv = c.MARKET_I0 - 3000
    assert economy.sell_quantity("CARROT", inv, available=7,
                                 drain_day=19, horizon_days=3) == 7


def test_sell_quantity_liquidates_at_zero_horizon():
    """Horizon collapses to zero at end of season, so everything goes."""
    inv = c.MARKET_I0 - 20
    assert economy.sell_quantity("CARROT", inv, available=40,
                                 drain_day=19, horizon_days=0) == 40


def test_sell_quantity_with_no_drain_sells_everything():
    """Fertilizer has no town demand, so depth never comes back. Take it now."""
    inv = c.MARKET_I0
    q = economy.sell_quantity("FERTILIZER", inv, available=600,
                              drain_day=0, horizon_days=3)
    assert q == 600
