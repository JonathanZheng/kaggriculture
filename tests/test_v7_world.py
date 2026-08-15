import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.world import World


def make_obs(tiles_overrides=None, **kw):
    """Minimal well-formed observation for seat 0."""
    size = c.BOARD_SIZE
    tiles = [[None] * size for _ in range(size)]
    for y in range(size):
        for x in range(size):
            if x >= size // 2 or y >= size // 2:
                tiles[y][x] = "LOCKED"
    for pos, tile in (tiles_overrides or {}).items():
        x, y = pos
        tiles[y][x] = tile
    farm = {
        "farmer": kw.get("farmer", [4, 4]),
        "hands": kw.get("hands", []),
        "hires_today": kw.get("hires_today", 0),
        "money": kw.get("money", 3000.0),
        "tiles": tiles,
        "unlocked_quadrants": kw.get("quadrants", ["NW"]),
    }
    other = dict(farm, tiles=[[None] * size for _ in range(size)])
    return {
        "day": kw.get("day", 1),
        "hour": kw.get("hour", 0),
        "step": kw.get("step", 0),
        "player": 0,
        "farms": [farm, other],
        "market": {"inventory": kw.get("inventory", {i: 10000 for i in c.PRODUCTS}),
                   "prices": {}},
        "private": {"inventories": kw.get("inventories", [{}]),
                    "seeds": kw.get("seeds", {k: 0 for k in c.CROPS}),
                    "shed": kw.get("shed", {})},
        "town": {"unlocked_shops": kw.get("shops", [])},
    }


def test_parses_scalars():
    w = World(make_obs(day=5, hour=3, step=99, money=1234.0))
    assert (w.seat, w.day, w.hour, w.step, w.money) == (0, 5, 3, 99, 1234.0)
    assert w.days_remaining == c.SEASON_DAYS - 5


def test_unit_positions_put_farmer_first():
    w = World(make_obs(farmer=[4, 4], hands=[[1, 2], [3, 3]]))
    assert w.unit_positions == [[4, 4], [1, 2], [3, 3]]


def test_parses_a_plant_with_derived_fields():
    tile = {"kind": "PLANT", "crop": "CARROT", "planted_day": 3,
            "watered_today": False, "consecutive_unwatered": 0,
            "yield_units": 1, "max_lifespan_step": 168,
            "fertilized_until_day": -1}
    w = World(make_obs({(2, 2): tile}, day=5))
    assert len(w.plants) == 1
    p = w.plants[0]
    assert p["pos"] == [2, 2]
    assert p["crop"] == "CARROT"
    assert p["age_days"] == 2
    # carrot first_yield_day is 2, so at age 2 it is harvestable
    assert p["harvestable"] is True
    # carrot window is ceil(3/2)=2 through 3, so age 2 is in the window
    assert p["in_water_window"] is True


def test_plant_outside_water_window():
    tile = {"kind": "PLANT", "crop": "CARROT", "planted_day": 0,
            "watered_today": False, "consecutive_unwatered": 0,
            "yield_units": 1, "max_lifespan_step": 96,
            "fertilized_until_day": -1}
    w = World(make_obs({(2, 2): tile}, day=5))
    assert w.plants[0]["in_water_window"] is False


def test_parses_an_animal():
    tile = {"kind": "PASTURE", "animal": "COW", "placed_day": 2,
            "yield_units": 3, "consecutive_unfed": 0, "fed_today": True,
            "cared_today": False, "fertilizer_available": True,
            "pending_care_bonus": 1}
    w = World(make_obs({(1, 1): tile}))
    assert len(w.animals) == 1
    a = w.animals[0]
    assert a["animal"] == "COW"
    assert a["product"] == "MILK"
    assert a["fertilizer_available"] is True


def test_empty_structure_is_not_an_animal():
    w = World(make_obs({(1, 1): {"kind": "COOP"}}))
    assert w.animals == []
    assert w.empty_structures == [([1, 1], "COOP")]


def test_empty_tiles_exclude_locked_and_occupied():
    w = World(make_obs({(1, 1): {"kind": "WEED"}}))
    assert [1, 1] not in w.empty_tiles
    assert [5, 5] not in w.empty_tiles      # locked quadrant
    assert [0, 0] in w.empty_tiles
    assert w.weeds == [[1, 1]]


def test_shed_access_and_adjacency():
    w = World(make_obs())
    assert sorted(w.shed_access) == [[4, 4], [4, 5], [5, 4], [5, 5]]
    assert w.is_shed_adjacent([4, 4]) is True
    assert w.is_shed_adjacent([0, 0]) is False


def test_shed_count_ignores_seeds():
    w = World(make_obs(shed={"WHEAT": 10, "MILK": 5}, seeds={"WHEAT": 99}))
    assert w.shed_count == 15


def test_step_toward_uses_engine_directions():
    w = World(make_obs())
    assert w.step_toward([4, 4], [4, 0]) == "NORTH"
    assert w.step_toward([4, 4], [4, 9]) == "SOUTH"
    assert w.step_toward([4, 4], [9, 4]) == "EAST"
    assert w.step_toward([4, 4], [0, 4]) == "WEST"
    assert w.step_toward([4, 4], [4, 4]) is None


def test_distance_is_manhattan():
    w = World(make_obs())
    assert w.distance([0, 0], [3, 4]) == 7
