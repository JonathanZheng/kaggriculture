"""Typed views over one Kaggriculture observation.

Nothing here decides anything. It exists so the planner, job board and market
never touch raw observation dicts, and so their tests can be written against a
small synthetic observation.
"""
from .constants import ANIMALS, BOARD_SIZE, CROPS, PRODUCTS, SEASON_DAYS


def _get(obj, key, default=None):
    """Observations arrive as dicts locally and as attr-dicts inside the engine."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


class World:
    def __init__(self, obs):
        self.obs = obs
        self.seat = _get(obs, "player", 0) or 0
        self.step = _get(obs, "step", 0) or 0
        day = _get(obs, "day", 1)
        self.day = 1 if day is None else day
        hour = _get(obs, "hour", 0)
        self.hour = 0 if hour is None else hour
        self.days_remaining = max(0, SEASON_DAYS - self.day)

        farms = _get(obs, "farms", []) or []
        farm = farms[self.seat] if self.seat < len(farms) else {}
        self.farm = farm
        self.money = _get(farm, "money", 0.0) or 0.0
        self.hires_today = _get(farm, "hires_today", 0) or 0
        self.unlocked_quadrants = list(_get(farm, "unlocked_quadrants", []) or [])
        self.tiles = _get(farm, "tiles", []) or []
        self.size = len(self.tiles) or BOARD_SIZE

        private = _get(obs, "private", {}) or {}
        self.shed = dict(_get(private, "shed", {}) or {})
        self.shed_count = sum(v for k, v in self.shed.items() if k in PRODUCTS)
        self.seeds = dict(_get(private, "seeds", {}) or {})
        self.unit_inventories = [dict(i or {}) for i in
                                 (_get(private, "inventories", []) or [])]

        market = _get(obs, "market", {}) or {}
        self.market_inv = dict(_get(market, "inventory", {}) or {})
        town = _get(obs, "town", {}) or {}
        self.shops = list(_get(town, "unlocked_shops", []) or [])

        farmer = list(_get(farm, "farmer", [0, 0]) or [0, 0])
        hands = [list(h) for h in (_get(farm, "hands", []) or [])]
        self.unit_positions = [farmer] + hands

        half = self.size // 2
        self.shed_access = [[half - 1, half - 1], [half, half - 1],
                            [half - 1, half], [half, half]]
        self._shed_access_set = {tuple(p) for p in self.shed_access}

        self.plants = []
        self.animals = []
        self.empty_tiles = []
        self.weeds = []
        self.empty_structures = []
        self._scan_tiles()

    def _scan_tiles(self):
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                pos = [x, y]
                if tile is None:
                    self.empty_tiles.append(pos)
                    continue
                if not isinstance(tile, dict):
                    continue                       # "LOCKED"
                kind = tile.get("kind")
                if kind == "PLANT":
                    self.plants.append(self._plant_view(pos, tile))
                elif kind == "WEED":
                    self.weeds.append(pos)
                elif "animal" in tile and tile.get("animal"):
                    self.animals.append(self._animal_view(pos, tile))
                elif kind in ("COOP", "PASTURE"):
                    self.empty_structures.append((pos, kind))

    def _plant_view(self, pos, tile):
        crop = tile.get("crop")
        data = CROPS.get(crop, {})
        age = self.day - tile.get("planted_day", self.day)
        window_start = (data.get("max_yield_day", 0) + 1) // 2
        in_window = (not data.get("ongoing", False)
                     and window_start <= age <= data.get("max_yield_day", 0))
        if data.get("ongoing", False):
            in_window = age >= 1        # ongoing crops need water every day
        return {
            "pos": pos,
            "crop": crop,
            "yield_units": tile.get("yield_units", 0),
            "watered_today": bool(tile.get("watered_today")),
            "fertilized_until_day": tile.get("fertilized_until_day", -1),
            "planted_day": tile.get("planted_day", self.day),
            "age_days": age,
            "ongoing": bool(data.get("ongoing", False)),
            "harvestable": (tile.get("yield_units", 0) > 0
                            and age >= data.get("first_yield_day", 99)),
            "in_water_window": bool(in_window),
        }

    def _animal_view(self, pos, tile):
        animal = tile.get("animal")
        return {
            "pos": pos,
            "animal": animal,
            "product": ANIMALS.get(animal, {}).get("product"),
            "fed_today": bool(tile.get("fed_today")),
            "cared_today": bool(tile.get("cared_today")),
            "yield_units": tile.get("yield_units", 0),
            "fertilizer_available": bool(tile.get("fertilizer_available")),
            "pending_care_bonus": tile.get("pending_care_bonus", 0),
        }

    def tile(self, pos):
        x, y = pos
        if 0 <= y < len(self.tiles) and 0 <= x < len(self.tiles[y]):
            return self.tiles[y][x]
        return "LOCKED"

    def is_shed_adjacent(self, pos):
        return tuple(pos) in self._shed_access_set

    @staticmethod
    def distance(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    @staticmethod
    def step_toward(src, dst):
        """One legal move from src toward dst, or None if already there.

        Locked tiles are passable, so Manhattan stepping is always valid.
        """
        if src[0] == dst[0] and src[1] == dst[1]:
            return None
        if src[1] != dst[1]:
            return "SOUTH" if dst[1] > src[1] else "NORTH"
        return "EAST" if dst[0] > src[0] else "WEST"
