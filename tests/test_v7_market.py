import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.market import build_orders
from agent.v7.planner import Planner
from agent.v7.world import World
from tests.test_v7_world import make_obs


def orders_for(tiles=None, **kw):
    w = World(make_obs(tiles, **kw))
    return build_orders(w, Planner(w))


def animal_tile():
    return {"kind": "PASTURE", "animal": "COW", "placed_day": 1,
            "yield_units": 0, "consecutive_unfed": 0,
            "fed_today": False, "cared_today": False,
            "fertilizer_available": False, "pending_care_bonus": 0}


def test_hires_on_day_zero_per_the_field_schedule():
    o = orders_for(hour=0, money=5000, hires_today=0, day=0)
    assert ["HIRE"] in o


def test_does_not_hire_mid_day():
    o = orders_for(hour=7, money=5000, hires_today=12, day=0)
    assert ["HIRE"] not in o


def test_no_hires_on_day_one_of_the_schedule():
    """The field's schedule has zero hires on day 1."""
    o = orders_for(hour=0, money=5000, hires_today=0, day=1)
    assert ["HIRE"] not in o


def test_hiring_leaves_order_slots_for_trading():
    """12 HIRE orders in one turn would eat the whole 10-order cap."""
    o = orders_for(hour=0, money=50000, hires_today=0, day=0)
    assert sum(1 for x in o if x == ["HIRE"]) <= 6


def test_does_not_hire_without_money():
    o = orders_for(hour=0, money=20, hires_today=0, day=0)
    assert ["HIRE"] not in o


def test_never_exceeds_the_ten_order_cap():
    shed = {i: 50 for i in c.PRODUCTS}
    o = orders_for(hour=0, money=50000, shed=shed, shops=["PET_CAFE"])
    assert len(o) <= c.MAX_ORDERS


def test_sells_are_clamped_to_shed_contents():
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["CARROT"] = 10000 - 2000
    o = orders_for(shed={"CARROT": 3}, inventory=inv, shops=["PET_CAFE"])
    carrot = [x for x in o if x[0] == "SELL" and x[1] == "CARROT"]
    assert carrot and carrot[0][2] <= 3


def test_holds_a_shallow_hinge_market():
    o = orders_for(shed={"CARROT": 40}, shops=["PET_CAFE"], day=3)
    assert not any(x[0] == "SELL" and x[1] == "CARROT" for x in o)


def test_sells_into_a_deep_hinge_market():
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["CARROT"] = 10000 - 900
    o = orders_for(shed={"CARROT": 60}, inventory=inv, shops=["PET_CAFE"],
                   day=20)
    assert any(x[0] == "SELL" and x[1] == "CARROT" for x in o)


def test_keeps_wheat_back_to_feed_the_animals():
    """Shed below the rolling feed buffer: nothing sells."""
    tiles = {(1, 1): animal_tile()}
    o = orders_for(tiles, shed={"WHEAT": 5}, day=25)
    assert not any(x[0] == "SELL" and x[1] == "WHEAT" for x in o)


def test_sells_surplus_wheat_above_the_reserve():
    o = orders_for(shed={"WHEAT": 80}, day=29)
    assert any(x[0] == "SELL" and x[1] == "WHEAT" for x in o)


def test_milk_waits_for_day_nine():
    assert not any(x[0] == "SELL" and x[1] == "MILK"
                   for x in orders_for(shed={"MILK": 10}, day=8))
    assert any(x[0] == "SELL" and x[1] == "MILK"
               for x in orders_for(shed={"MILK": 10}, day=9))


def test_strawberry_waits_for_day_sixteen():
    assert not any(x[0] == "SELL" and x[1] == "STRAWBERRY"
                   for x in orders_for(shed={"STRAWBERRY": 10}, day=15))
    assert any(x[0] == "SELL" and x[1] == "STRAWBERRY"
               for x in orders_for(shed={"STRAWBERRY": 10}, day=16))


def test_wool_waits_for_day_seven():
    assert not any(x[0] == "SELL" and x[1] == "WOOL"
                   for x in orders_for(shed={"WOOL": 10}, day=6))
    assert any(x[0] == "SELL" and x[1] == "WOOL"
               for x in orders_for(shed={"WOOL": 10}, day=7))


def test_fertilizer_sells_from_day_one():
    o = orders_for(shed={"FERTILIZER": 10}, day=1)
    assert any(x[0] == "SELL" and x[1] == "FERTILIZER" for x in o)


def test_buys_fertilizer_back_at_the_floor():
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["FERTILIZER"] = 10000 + 3000
    o = orders_for(inventory=inv, money=5000, day=10)
    assert any(x[0] == "BUY_PRODUCT" and x[1] == "FERTILIZER" for x in o)


def test_does_not_buy_fertilizer_when_it_is_expensive():
    o = orders_for(money=5000, day=10)
    assert not any(x[0] == "BUY_PRODUCT" and x[1] == "FERTILIZER" for x in o)


def test_shed_pressure_forces_a_sell_regardless_of_price():
    shed = {"CARROT": 98}
    o = orders_for(shed=shed, day=3, shops=["PET_CAFE"])
    assert any(x[0] == "SELL" for x in o)


def test_never_sells_more_than_the_shed_holds_across_orders():
    shed = {"CARROT": 5, "MILK": 5}
    inv = {i: 10000 - 2000 for i in c.PRODUCTS}
    o = orders_for(shed=shed, inventory=inv, shops=["PET_CAFE"], day=20)
    for order in o:
        if order[0] == "SELL":
            assert order[2] <= shed.get(order[1], 0)
