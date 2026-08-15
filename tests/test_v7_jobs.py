import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.jobs import assign, build_jobs
from agent.v7.planner import Planner
from agent.v7.world import World
from tests.test_v7_world import make_obs


def animal_tile(fed=False, cared=False, yield_units=0, fert=False):
    return {"kind": "PASTURE", "animal": "COW", "placed_day": 1,
            "yield_units": yield_units, "consecutive_unfed": 0,
            "fed_today": fed, "cared_today": cared,
            "fertilizer_available": fert, "pending_care_bonus": 0}


def plant_tile(crop="CARROT", planted_day=3, watered=False, yield_units=1):
    return {"kind": "PLANT", "crop": crop, "planted_day": planted_day,
            "watered_today": watered, "consecutive_unwatered": 0,
            "yield_units": yield_units, "max_lifespan_step": 500,
            "fertilized_until_day": -1}


def jobs_for(tiles=None, **kw):
    w = World(make_obs(tiles, **kw))
    return build_jobs(w, Planner(w)), w


def test_hungry_animal_produces_a_feed_job_for_a_unit_carrying_wheat():
    js, _ = jobs_for({(1, 1): animal_tile()}, inventories=[{"WHEAT": 3}])
    assert any(j.action == ["FEED"] and j.pos == [1, 1] for j in js)


def test_no_feed_job_without_wheat_in_hand():
    js, _ = jobs_for({(1, 1): animal_tile()}, inventories=[{}], shed={"WHEAT": 9})
    assert not any(j.action == ["FEED"] for j in js)
    assert any(j.action[0] == "PICKUP" for j in js)


def test_fed_animal_produces_a_care_job():
    js, _ = jobs_for({(1, 1): animal_tile(fed=True)}, inventories=[{"WHEAT": 1}])
    assert any(j.action == ["CARE"] and j.pos == [1, 1] for j in js)


def test_animal_with_yield_produces_a_harvest_job():
    js, _ = jobs_for({(1, 1): animal_tile(fed=True, cared=True, yield_units=4)})
    assert any(j.action == ["HARVEST"] and j.pos == [1, 1] for j in js)


def test_unwatered_plant_in_window_outranks_one_outside_it():
    js, _ = jobs_for({(1, 1): plant_tile(planted_day=3),
                      (2, 2): plant_tile(planted_day=0)}, day=5)
    in_window = [j for j in js if j.action == ["WATER"] and j.pos == [1, 1]]
    outside = [j for j in js if j.action == ["WATER"] and j.pos == [2, 2]]
    assert in_window and outside
    assert in_window[0].value > outside[0].value


def test_watered_plant_produces_no_water_job():
    js, _ = jobs_for({(1, 1): plant_tile(watered=True)}, day=5)
    assert not any(j.action == ["WATER"] for j in js)


def test_weed_produces_a_dig_job():
    js, _ = jobs_for({(1, 1): {"kind": "WEED"}})
    assert any(j.action == ["DIG"] and j.pos == [1, 1] for j in js)


def test_plant_job_appears_only_when_a_seed_is_held():
    """Only carrot seeds are held, so only carrot is plantable. The field's
    staple crops are flooded at live-meta depth so carrot actually wins."""
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["MELON"] = 10000 + 2000
    inv["STRAWBERRY"] = 10000 + 1500
    inv["TOMATO"] = 10000 + 1500
    js, _ = jobs_for(seeds={"CARROT": 2, "WHEAT": 0, "TOMATO": 0,
                            "STRAWBERRY": 0, "MELON": 0},
                     shops=["PET_CAFE"], day=8, inventory=inv)
    assert any(j.action[0] == "PLANT" for j in js)


def test_collect_fertilizer_job_when_price_is_worth_it():
    js, _ = jobs_for({(1, 1): animal_tile(fed=True, cared=True, fert=True)})
    assert any(j.action == ["COLLECT_FERTILIZER"] for j in js)


def test_no_collect_fertilizer_when_market_is_at_the_floor():
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["FERTILIZER"] = 10000 + 3000
    js, _ = jobs_for({(1, 1): animal_tile(fed=True, cared=True, fert=True)},
                     inventory=inv)
    assert not any(j.action == ["COLLECT_FERTILIZER"] for j in js)


def test_unit_on_the_job_tile_performs_the_action():
    js, w = jobs_for({(4, 4): plant_tile()}, farmer=[4, 4], day=5)
    actions = assign(w, js)
    assert actions[0] == ["WATER"]


def test_unit_away_from_the_job_tile_steps_toward_it():
    js, w = jobs_for({(0, 0): plant_tile()}, farmer=[4, 4], day=5)
    actions = assign(w, js)
    assert actions[0] in (["NORTH"], ["WEST"])


def test_every_unit_gets_exactly_one_action():
    js, w = jobs_for({(0, 0): plant_tile()}, farmer=[4, 4],
                     hands=[[1, 1], [2, 2]], day=5)
    actions = assign(w, js)
    assert len(actions) == 3
    assert all(isinstance(a, list) and a for a in actions)


def test_units_with_no_job_pass():
    """Season nearly over: no crop can mature and no animal pays back, so
    every unit passes."""
    js, w = jobs_for(farmer=[4, 4], hands=[[1, 1]], day=29)
    actions = assign(w, js)
    assert actions[1] == ["PASS"]


def test_two_units_do_not_take_the_same_job():
    js, w = jobs_for({(0, 0): plant_tile(), (0, 1): plant_tile()},
                     farmer=[0, 0], hands=[[0, 1]], day=5)
    actions = assign(w, js)
    assert actions[0] == ["WATER"] and actions[1] == ["WATER"]


def test_feed_job_is_offered_only_to_the_unit_carrying_wheat():
    """Assigning FEED to an empty-handed unit silently no-ops in the engine."""
    js, w = jobs_for({(1, 1): animal_tile()}, farmer=[9, 9],
                     hands=[[1, 1]], inventories=[{}, {"WHEAT": 2}])
    feed = [j for j in js if j.action == ["FEED"]]
    assert feed and feed[0].units == frozenset([1])
    actions = assign(w, js)
    assert actions[1] == ["FEED"]


def test_animal_in_the_shed_gets_picked_up():
    js, _ = jobs_for({(1, 1): {"kind": "PASTURE"}}, shed={"COW": 1})
    assert any(j.action == ["PICKUP", "COW", 1] for j in js)


def test_carried_animal_gets_placed_on_its_structure():
    js, _ = jobs_for({(1, 1): {"kind": "PASTURE"}}, inventories=[{"COW": 1}])
    place = [j for j in js if j.action == ["PLACE", "COW", 1]]
    assert place and place[0].pos == [1, 1]


def test_place_carries_the_item_name():
    """Bare ["PLACE"] is rejected by the engine for want of an item argument."""
    js, _ = jobs_for(inventories=[{"MILK": 4}])
    place = [j for j in js if j.action[0] == "PLACE"]
    assert place and place[0].action == ["PLACE", "MILK", 4]
