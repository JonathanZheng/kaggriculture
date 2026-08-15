import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from agent.v7 import constants as c
from agent.v7.planner import Planner
from agent.v7.world import World
from tests.test_v7_world import make_obs


def planner(**kw):
    return Planner(World(make_obs(**kw)))


def test_drain_comes_from_observed_shops():
    p = planner(shops=["PET_CAFE"])
    assert p.drain["CARROT"] == 13


def test_carrot_outscores_strawberry_when_pet_cafes_dug_a_hole():
    """The 1.32.7 premise: a deep carrot market beats the meta's strawberry."""
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["CARROT"] = 10000 - 900
    p = planner(shops=["PET_CAFE", "PET_CAFE"], inventory=inv, day=10)
    assert p.crop_score("CARROT") > p.crop_score("STRAWBERRY")
    assert p.best_crop() == "CARROT"


def test_carrot_is_not_chosen_when_nobody_eats_carrots():
    """No pet cafe and no farmers market means carrot never gets deep."""
    p = planner(shops=["YARN_STORE", "SMOOTHIE_SHOP"], day=10)
    assert p.best_crop() != "CARROT"


def test_melon_never_wins():
    """Measured net contribution in the live meta is about zero.

    At day 10 of a live game melon is already flooded by both players, so the
    fixture prices it at its live depth, not at pristine equilibrium.
    """
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["MELON"] = 10000 + 2000
    p = planner(shops=["PET_CAFE", "PIZZA_SHOP", "BAKERY"], inventory=inv,
                day=10)
    assert p.best_crop() != "MELON"


def test_pipeline_suppresses_a_crop_we_already_flooded():
    """Holding 400 carrots should price the next carrot tile down."""
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["CARROT"] = 10000 - 900
    bare = planner(shops=["PET_CAFE"], inventory=inv, day=10)
    loaded = planner(shops=["PET_CAFE"], inventory=inv, day=10,
                     shed={"CARROT": 400})
    assert loaded.crop_score("CARROT") < bare.crop_score("CARROT")


def test_goose_beats_sheep():
    """Goose produces daily at 300 dollars; sheep every third day at 500.

    Wool is priced at its live-meta depth (the field floods it), egg at the
    scarcity the hinge market reaches when nobody farms it.
    """
    inv = {i: 10000 for i in c.PRODUCTS}
    inv["WOOL"] = 10000 + 1500
    inv["EGG"] = 10000 - 400
    p = planner(shops=["BAKERY", "BRUNCH_SPOT"], inventory=inv, day=8)
    assert p.animal_score("GOOSE") > p.animal_score("SHEEP")


def test_no_crop_scores_when_the_season_is_over():
    """A crop that cannot reach harvest before the season ends is worthless."""
    p = planner(shops=["PET_CAFE"], day=29)
    assert p.crop_score("STRAWBERRY") <= 0


def test_wheat_reserve_covers_every_animal_for_the_rest_of_the_season():
    tiles = {(1, 1): {"kind": "PASTURE", "animal": "COW", "placed_day": 1,
                      "yield_units": 0, "consecutive_unfed": 0,
                      "fed_today": False, "cared_today": False,
                      "fertilizer_available": False, "pending_care_bonus": 0}}
    w = World(make_obs(tiles, day=28))
    p = Planner(w)
    assert p.wheat_reserve() == 2      # 1 animal, 2 days left


def test_wanted_structure_follows_best_animal():
    p = planner(shops=["BAKERY", "BRUNCH_SPOT"], day=8, money=5000)
    assert p.wanted_structure() in ("COOP", "PASTURE")


def test_no_land_purchase_without_money():
    p = planner(money=100)
    assert p.want_land() is False
