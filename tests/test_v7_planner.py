import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.planner import Planner
from agent.v7.world import World
from tests.test_v7_world import make_obs


def planner(tiles=None, **kw):
    return Planner(World(make_obs(tiles, **kw)))


def animal_tile(kind="COW"):
    return {"kind": "PASTURE", "animal": kind, "placed_day": 1,
            "yield_units": 0, "consecutive_unfed": 0,
            "fed_today": True, "cared_today": True,
            "fertilizer_available": False, "pending_care_bonus": 0}


def tiles_with(n_cows=0, n_sheep=0):
    tiles = {}
    i = 0
    for _ in range(n_cows):
        tiles[(i % 5, i // 5)] = animal_tile("COW")
        i += 1
    for _ in range(n_sheep):
        tiles[(i % 5, i // 5)] = animal_tile("SHEEP")
        i += 1
    return tiles


def test_drain_comes_from_observed_shops():
    p = planner(shops=["PET_CAFE"])
    assert p.drain["CARROT"] == 13


def test_best_crop_is_wheat_early():
    """The field opens with wheat for feed."""
    assert planner(day=2).best_crop() == "WHEAT"


def test_best_crop_switches_to_strawberry_from_day_8():
    assert planner(day=8).best_crop() == "STRAWBERRY"


def test_best_crop_returns_to_wheat_after_the_strawberry_target():
    tiles = {}
    for i in range(40):
        tiles[(i % 5, i // 5)] = {"kind": "PLANT", "crop": "STRAWBERRY",
                                  "planted_day": 8,
                                  "watered_today": True, "consecutive_unwatered": 0,
                                  "yield_units": 0, "max_lifespan_step": 700,
                                  "fertilized_until_day": -1}
    p = planner(tiles, day=16)
    assert p.best_crop() == "WHEAT"


def test_best_crop_is_melon_on_day_zero():
    p = planner(day=0)
    assert p.best_crop() == "MELON"


def test_best_crop_is_carrot_late():
    p = planner(day=23)
    assert p.best_crop() == "CARROT"


def test_no_crop_near_season_end():
    p = planner(day=29)
    assert p.best_crop() is None


def test_best_animal_is_cow_first():
    assert planner(day=2, money=5000).best_animal() == "COW"


def test_best_animal_is_sheep_after_six_cows():
    p = planner(tiles_with(n_cows=6), day=8, money=5000)
    assert p.best_animal() == "SHEEP"


def test_no_animal_at_full_herd():
    p = planner(tiles_with(n_cows=6, n_sheep=8), day=8, money=5000)
    assert p.best_animal() is None


def test_no_animal_near_season_end():
    p = planner(day=29, money=5000)
    assert p.best_animal() is None


def test_wanted_structure_follows_the_herd():
    p = planner(day=2, money=5000)
    assert p.wanted_structure() == "PASTURE"


def test_no_structure_when_enough_homes_exist():
    tiles = {}
    for i in range(10):
        tiles[(i % 5, i // 5)] = {"kind": "PASTURE"}
    p = planner(tiles, day=2, money=5000)
    assert p.wanted_structure() is None


def test_wheat_reserve_is_a_rolling_feed_buffer():
    """One cow keeps a 2-day buffer, with a 6-wheat floor."""
    p = planner(tiles_with(n_cows=1), day=28)
    assert p.wheat_reserve() == max(6, 1 * 2)


def test_no_land_purchase_without_money():
    p = planner(money=100)
    assert p.want_land() is False
