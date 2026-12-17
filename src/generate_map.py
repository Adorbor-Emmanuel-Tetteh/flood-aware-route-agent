"""Seeded random road map generator (random geometric graph).

Owner: Mimi.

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
    # 1. A private random generator: the same seed gives the same numbers every time.
    rng = random.Random(seed)

    # 2. Place each junction at a random spot in a 1 x 1 square.
    nodes = []
    for i in range(n_nodes):
        nodes.append({"id": f"N{i}", "x": rng.random(), "y": rng.random()})
    pos = {n["id"]: (n["x"], n["y"]) for n in nodes}

    # 3. Join each junction to its k nearest neighbours.
    #    A road is stored as a pair (smaller id first) in a set, so A-B and B-A count once.
    roads = set()
    for a in nodes:
        others = [b for b in nodes if b["id"] != a["id"]]
        others.sort(key=lambda b: math.dist(pos[a["id"]], pos[b["id"]]))
        for b in others[:k]:
            roads.add(tuple(sorted((a["id"], b["id"]))))

    # 5. If the map is in separate pieces, join the closest pair of junctions
    #    between the first piece and the rest, until there is only one piece.
    groups = _find_groups(nodes, roads)
    while len(groups) > 1:
        first = groups[0]
        best = None
        for a in first:
            for b in pos:
                if b not in first:
                    d = math.dist(pos[a], pos[b])
                    if best is None or d < best[0]:
                        best = (d, a, b)
        roads.add(tuple(sorted((best[1], best[2]))))
        groups = _find_groups(nodes, roads)

    # 4. Each road costs its straight-line length. Sorting the roads keeps the order fixed.
    edges = []
    for i, (a, b) in enumerate(sorted(roads)):
        edges.append({"id": f"E{i}", "source": a, "target": b, "cost": math.dist(pos[a], pos[b])})

    return {"nodes": nodes, "edges": edges}


def _find_groups(nodes, roads):
    """Split the junctions into connected groups (pieces of the map)."""
    neighbours = {n["id"]: [] for n in nodes}
    for a, b in roads:
        neighbours[a].append(b)
        neighbours[b].append(a)
    groups, seen = [], set()
    for n in nodes:
        if n["id"] in seen:
            continue
        group, stack = set(), [n["id"]]
        while stack:
            cur = stack.pop()
            if cur in group:
                continue
            group.add(cur)
            stack.extend(neighbours[cur])
        seen |= group
        groups.append(group)
    return groups
