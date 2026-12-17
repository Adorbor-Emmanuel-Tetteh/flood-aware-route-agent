"""Pick which roads are closed, from its own seed.

Owner: Mimi.
"""
import random


def pick_closed_roads(road_ids, closure_rate, seed):
    """Return the set of road ids that are closed.

    Same seed and rate must always give the same set.
    """
    if not 0.0 <= closure_rate <= 1.0:
        raise ValueError("closure_rate must be between 0.0 and 1.0")
    rng = random.Random(seed)
    how_many = round(closure_rate * len(road_ids))
    # Sort first so the answer does not depend on the order the ids were passed in.
    return set(rng.sample(sorted(road_ids), how_many))
