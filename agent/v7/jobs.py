"""Enumerate the work available this turn and hand it to the units.

Assignment is recomputed from scratch every turn and holds no state, so there
are no stale targets to go wrong. Units are matched to jobs greedily by value
over travel distance.
"""
from collections import namedtuple

from .constants import ANIMALS, MARKET_I0, SHED_CAPACITY
from .economy import market_price

Job = namedtuple("Job", "value pos action units")

FERTILIZER_WORTH_COLLECTING = 10
WHEAT_CARRY = 4


def _carriers(world, item):
    """Indices of units holding `item`. FEED and PLACE act on unit inventory."""
    return frozenset(i for i, inv in enumerate(world.unit_inventories)
                     if inv.get(item, 0) > 0)


def build_jobs(world, planner):
    jobs = []
    wheat_carriers = _carriers(world, "WHEAT")
    fert_carriers = _carriers(world, "FERTILIZER")
    unfed = [a for a in world.animals if not a["fed_today"]]

    for a in world.animals:
        if not a["fed_today"] and wheat_carriers:
            jobs.append(Job(100.0, a["pos"], ["FEED"], wheat_carriers))
        if a["fed_today"] and not a["cared_today"]:
            jobs.append(Job(90.0, a["pos"], ["CARE"], None))
        if a["yield_units"] > 0:
            jobs.append(Job(80.0 + 6.0 * a["yield_units"], a["pos"],
                            ["HARVEST"], None))
        if a["fertilizer_available"]:
            price = market_price("FERTILIZER",
                                 world.market_inv.get("FERTILIZER", MARKET_I0))
            if price > FERTILIZER_WORTH_COLLECTING:
                jobs.append(Job(96.0, a["pos"], ["COLLECT_FERTILIZER"], None))

    # One pickup job per unfed animal, so enough carriers get loaded.
    # Capped: a pickup job at distance 0 outranks a water job at distance 5
    # in the greedy assignment, and a permanent pickup pool starves watering.
    if unfed and world.shed.get("WHEAT", 0) > 0:
        empty_handed = frozenset(i for i in range(len(world.unit_positions))
                                 if i not in wheat_carriers)
        if empty_handed:
            for _ in range(min(2, len(unfed))):
                jobs.append(Job(95.0, world.shed_access[0], ["PICKUP", "WHEAT", WHEAT_CARRY],
                                empty_handed))

    for p in world.plants:
        if not p["watered_today"]:
            # Watering is the field's top chore (892 waters a game vs 314
            # feeds): a plant skipped for two days dies, and dead plants
            # starve every downstream line.
            jobs.append(Job(102.0 if p["in_water_window"] else 25.0,
                            p["pos"], ["WATER"], None))
        if p["harvestable"]:
            jobs.append(Job(60.0 + 4.0 * p["yield_units"], p["pos"],
                            ["HARVEST"], None))
        if (fert_carriers and p["in_water_window"]
                and p["fertilized_until_day"] < world.day):
            # The field fertilizes every strawberry: fertilized+watered
            # yields 2 per production instead of 1, doubling the line.
            jobs.append(Job(93.0, p["pos"], ["FERTILIZE"], fert_carriers))

    structure = planner.wanted_structure()
    crop = planner.best_crop()
    plantable = crop if crop and world.seeds.get(crop, 0) > 0 else None
    built = 0
    planted = 0
    for pos in world.empty_tiles:
        if structure:
            jobs.append(Job(94.0, pos, ["BUILD_COOP" if structure == "COOP"
                                        else "BUILD_PASTURE"], None))
            built += 1
            if built >= 3:
                structure = None              # a few per turn, not one
        elif plantable and planted < 8:
            # Plant at the field's rate (~6-8 tiles a day): a planting burst
            # outruns the watering capacity and the young plants die.
            jobs.append(Job(84.0, pos, ["PLANT", plantable], None))
            planted += 1

    for pos in world.weeds:
        jobs.append(Job(20.0, pos, ["DIG"], None))

    # A bought animal lands in the shed. Someone has to carry it to a structure
    # or it sits there for the rest of the season.
    for pos, kind in world.empty_structures:
        for animal, data in ANIMALS.items():
            if data["structure"] != kind:
                continue
            holders = _carriers(world, animal)
            if holders:
                jobs.append(Job(98.0, pos, ["PLACE", animal, 1], holders))
            elif world.shed.get(animal, 0) > 0:
                free = frozenset(i for i in range(len(world.unit_positions))
                                 if i not in wheat_carriers)
                if free:
                    for shed_pos in world.shed_access:
                        jobs.append(Job(97.0, shed_pos,
                                        ["PICKUP", animal, 1], free))

    # Produce reaches the shed automatically at end of day; running it in
    # early costs a walk to the shed that the end-of-day drop makes free, so
    # no PLACE-produce jobs are generated.

    return jobs


def assign(world, jobs):
    """One action list per unit, index 0 is the farmer."""
    n_units = len(world.unit_positions)
    actions = [None] * n_units
    taken_units = set()

    # Units carrying an animal must deliver it: without a lock they get
    # hijacked every other turn by adjacent chores (a WATER job at distance 1
    # outbids a PLACE at distance 7) and the animal never reaches the field.
    for idx, inv in enumerate(world.unit_inventories):
        if idx >= n_units:
            break
        for animal, data in ANIMALS.items():
            if inv.get(animal, 0) <= 0:
                continue
            targets = [s[0] for s in world.empty_structures
                       if s[1] == data["structure"]]
            if not targets:
                break
            tgt = min(targets,
                      key=lambda s: world.distance(world.unit_positions[idx], s))
            move = world.step_toward(world.unit_positions[idx], tgt)
            actions[idx] = ["PLACE", animal, 1] if move is None else [move]
            taken_units.add(idx)
            break

    # Same lock for animals waiting in the shed: one unit per waiting animal
    # walks to the shed and picks it up, or the distance-scaled scoring never
    # sends anyone there.
    for animal, data in ANIMALS.items():
        waiting = world.shed.get(animal, 0) or 0
        if waiting <= 0:
            continue
        if not any(s[1] == data["structure"] for s in world.empty_structures):
            continue
        for _ in range(min(waiting, n_units - len(taken_units))):
            best = None
            for u_idx, pos in enumerate(world.unit_positions):
                if u_idx in taken_units:
                    continue
                d = min(world.distance(pos, sa) for sa in world.shed_access)
                if best is None or d < best[0]:
                    best = (d, u_idx)
            if best is None:
                break
            u_idx = best[1]
            tgt = min(world.shed_access,
                      key=lambda sa: world.distance(world.unit_positions[u_idx], sa))
            move = world.step_toward(world.unit_positions[u_idx], tgt)
            actions[u_idx] = ["PICKUP", animal, 1] if move is None else [move]
            taken_units.add(u_idx)

    # Same lock for wheat carriers while any animal is unfed: feed first, but
    # only one carrier per hungry animal — locking every carrier starves the
    # watering and kills the crops.
    hungry = [a for a in world.animals if not a["fed_today"]]
    if hungry:
        assigned = 0
        for idx, inv in enumerate(world.unit_inventories):
            if idx >= n_units or idx in taken_units:
                continue
            if inv.get("WHEAT", 0) <= 0:
                continue
            tgt = hungry[assigned % len(hungry)]["pos"]
            move = world.step_toward(world.unit_positions[idx], tgt)
            actions[idx] = ["FEED"] if move is None else [move]
            taken_units.add(idx)
            assigned += 1
            if assigned >= len(hungry):
                break

    if not jobs and taken_units:
        return [a if a else ["PASS"] for a in actions]
    if not jobs:
        return [["PASS"] for _ in range(n_units)]

    pairs = []
    for j_idx, job in enumerate(jobs):
        for u_idx, pos in enumerate(world.unit_positions):
            if u_idx in taken_units:
                continue
            if job.units is not None and u_idx not in job.units:
                continue
            dist = world.distance(pos, job.pos)
            pairs.append((job.value / (1.0 + dist), u_idx, j_idx))
    pairs.sort(key=lambda t: (-t[0], t[1], t[2]))

    taken_jobs = set()
    for _score, u_idx, j_idx in pairs:
        if u_idx in taken_units or j_idx in taken_jobs:
            continue
        taken_units.add(u_idx)
        taken_jobs.add(j_idx)
        job = jobs[j_idx]
        pos = world.unit_positions[u_idx]
        move = world.step_toward(pos, job.pos)
        actions[u_idx] = [str(a) for a in job.action] if move is None else [move]
        if len(taken_units) == n_units:
            break

    return [a if a else ["PASS"] for a in actions]
