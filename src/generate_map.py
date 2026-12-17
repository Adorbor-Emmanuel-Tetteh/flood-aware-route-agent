"""Seeded random road map (a random geometric graph).

Owner: Mimi. Written as a working version so the baseline can run. Read it, change it, own it.

The map is a plain dict:
    {"nodes": [{"id": "N0", "x": 0.12, "y": 0.80}, ...],
     "edges": [{"id": "E0", "source": "N0", "target": "N5", "cost": 0.31}, ...]}
A road costs its straight-line length, so the A* straight-line guess never overestimates.
"""
import math
import random


def generate_map(seed, n_nodes=25, k=3):
    """Return a connected road map. The same seed always gives exactly the same map."""
    rng = random.Random(seed)
    points = [(rng.random(), rng.random()) for _ in range(n_nodes)]
    ids = [f"N{i}" for i in range(n_nodes)]

    roads = {}   # (smaller index, bigger index) -> straight-line length

    def add_road(i, j):
        if i != j:
            roads[(min(i, j), max(i, j))] = math.dist(points[i], points[j])

    # join every junction to its k nearest neighbours
    for i in range(n_nodes):
        nearest = sorted((j for j in range(n_nodes) if j != i), key=lambda j: math.dist(points[i], points[j]))
        for j in nearest[:k]:
            add_road(i, j)

    # if the map fell into separate groups, join the closest pair of groups until it is one piece
    group = list(range(n_nodes))

    def find(a):
        while group[a] != a:
            group[a] = group[group[a]]
            a = group[a]
        return a

    for (i, j) in roads:
        group[find(i)] = find(j)
    while len({find(i) for i in range(n_nodes)}) > 1:
        _, i, j = min((math.dist(points[i], points[j]), i, j)
                      for i in range(n_nodes) for j in range(i + 1, n_nodes) if find(i) != find(j))
        add_road(i, j)
        group[find(i)] = find(j)

    nodes = [{"id": ids[i], "x": points[i][0], "y": points[i][1]} for i in range(n_nodes)]
    edges = [{"id": f"E{n}", "source": ids[i], "target": ids[j], "cost": cost}
             for n, ((i, j), cost) in enumerate(sorted(roads.items()))]
    return {"nodes": nodes, "edges": edges}
