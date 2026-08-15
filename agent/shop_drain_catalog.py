"""Part 1A/1B: shop-drain catalog + kawashigi's shop-adaptation across his
6 games (and the fresh ones).

For each game: per-item town drain (computed from the unlocked shops via the
engine formula), the price at key days, and kawashigi's play (crop mix, sell
timing per item) - to extract his shop-adaptive rules.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.v7.constants import PRODUCTS
from agent.v7.economy import drain_per_day

GAMES = [
    ("93263506", "source"),
    ("93186740", "Emile"),
    ("93167912", "uri"),
    ("93149711", "Mohamed"),
    ("93141393", "Jeki"),
    ("93133795", "Utkarsh"),
    ("93283193", "f-Ueddy1"),
    ("93273307", "f-Ueddy2"),
    ("93249113", "f-Ueddy3"),
    ("93240207", "f-Thomas"),
    ("93232088", "f-Ueddy4"),
    ("93214348", "f-Ueddy5"),
]

STRAW_SHOPS = ["BRUNCH_SPOT", "ICE_CREAM_SHOP", "SMOOTHIE_SHOP",
               "FARMERS_MARKET"]
WOOL_SHOPS = ["YARN_STORE"]
CARROT_SHOPS = ["PET_CAFE"]
MILK_SHOPS = ["PIZZA_SHOP", "SMOOTHIE_SHOP", "ICE_CREAM_SHOP"]


def load(ep):
    return json.load(open(Path("replay") / f"{ep}.json"))


for ep, label in GAMES:
    raw = load(ep)
    names = raw["info"]["TeamNames"]
    kseat = names.index("\u30ab\u30ef\u30b7\u30ae") if "\u30ab\u30ef\u30b7\u30ae" in names else 0
    steps = raw["steps"]
    shops = steps[-1][kseat]["observation"]["town"]["unlocked_shops"]
    drain = drain_per_day(shops)

    prices = {}
    for item in PRODUCTS:
        prices[item] = []
    plant_mix = Counter()
    sell_first = {}
    for i, st in enumerate(steps):
        obs = st[kseat]["observation"]
        m = obs["market"]
        for item in PRODUCTS:
            prices[item].append(m["prices"][item])
        a = st[kseat]["action"]
        for ua in [a.get("farmer")] + list(a.get("hands", [])):
            if isinstance(ua, list) and ua and ua[0] == "PLANT" and len(ua) > 1:
                plant_mix[ua[1]] += 1
        for o in a.get("market", []):
            if o and o[0] == "SELL" and o[1] not in sell_first:
                sell_first[o[1]] = i // 24

    def price(item, d):
        return prices[item][min((d + 1) * 24 - 1, len(prices[item]) - 1)]

    sc = Counter(shops)
    print(f"\n{label:10s} {ep}  bank {raw['rewards'][kseat]:,.0f}")
    print(f"  shops: {sc}")
    print(f"  drain/d: straw {drain['STRAWBERRY']:2d} wool {drain['WOOL']:2d} "
          f"milk {drain['MILK']:2d} carrot {drain['CARROT']:2d} "
          f"wheat {drain['WHEAT']:2d} melon {drain['MELON']:2d}")
    print(f"  prices: straw d16/d22/d28 {price('STRAWBERRY',16)}/{price('STRAWBERRY',22)}/{price('STRAWBERRY',28)} "
          f"| wool d16 {price('WOOL',16)} milk d16 {price('MILK',16)} "
          f"carrot d28 {price('CARROT',28)} melon d10 {price('MELON',10)}")
    print(f"  play: straw {plant_mix['STRAWBERRY']} wheat {plant_mix['WHEAT']} "
          f"melon {plant_mix['MELON']} carrot {plant_mix['CARROT']} "
          f"| sells start: {dict(sorted(sell_first.items()))}")
