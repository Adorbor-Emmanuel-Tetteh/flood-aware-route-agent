"""Seeded random road map generator (random geometric graph), starter file.

Owner: Mimi. Fill in the TODOs, then run pytest until tests/test_generate_map.py is green.

The map is a plain dict (no extra libraries needed):
{
  "nodes": [{"id": "N0", "x": 0.12, "y": 0.80}, ...],
  "edges": [{"id": "E0", "source": "N0", "target": "N5", "cost": 0.31}, ...],
}
A road costs its straight-line length, so A* never overestimates with straight-line distance.
"""
import math
import random


def generate_map(seed, n_nodes=25, k=3):
    """Return a connected road map for the given seed.

    Same seed must always give exactly the same map.
    """
    # TODO 1: make a random generator from the seed: rng = random.Random(seed)
    # TODO 2: give each of the n_nodes junctions a random x and y between 0 and 1
    # TODO 3: join each junction to its k nearest neighbours (no duplicate roads)
    # TODO 4: set each road's cost to the straight-line distance between its ends (math.dist)
    # TODO 5: if the map is not connected, fix it (for example join the closest pair of
    #         separate groups) so every junction can reach every other junction
    raise NotImplementedError("generate_map is not written yet")
