"""Pick which roads are closed (flooded), from its own seed.

Owner: Mimi. Working version so the baseline can run. Read it, change it, own it.
"""
import random


def pick_closed_roads(road_ids, closure_rate, seed):
    """Return the set of road ids that are closed. Same seed and rate give the same set."""
    rng = random.Random(seed)
    how_many = round(closure_rate * len(road_ids))
    return set(rng.sample(sorted(road_ids), how_many))


def roads_touching(network, junction):
    """All road ids that end at a junction. Closing these cuts the junction off completely."""
    return {road["id"] for road in network["edges"] if junction in (road["source"], road["target"])}
