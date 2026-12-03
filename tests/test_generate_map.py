"""Starter tests for src/generate_map.py.

Until generate_map is written these show as "xfailed" (expected to fail), so pytest stays green.
Mimi: when generate_map works, DELETE the pytestmark line below. Then the tests must pass for real.
"""
import math
import pytest
from src.generate_map import generate_map

pytestmark = pytest.mark.xfail(raises=NotImplementedError, reason="generate_map is not written yet")


def positions(m):
    return {n["id"]: (n["x"], n["y"]) for n in m["nodes"]}


def test_same_seed_gives_same_map():
    assert generate_map(seed=1) == generate_map(seed=1)


def test_different_seed_gives_different_map():
    assert generate_map(seed=1) != generate_map(seed=2)


def test_node_count_matches_request():
    assert len(generate_map(seed=3, n_nodes=25)["nodes"]) == 25


def test_every_junction_can_reach_every_other():
    for seed in range(10):
        m = generate_map(seed=seed)
        adj = {n["id"]: [] for n in m["nodes"]}
        for e in m["edges"]:
            adj[e["source"]].append(e["target"])
            adj[e["target"]].append(e["source"])
        start = m["nodes"][0]["id"]
        seen, stack = set(), [start]
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            stack.extend(adj[cur])
        assert len(seen) == len(m["nodes"])


def test_cost_is_at_least_straight_line_distance():
    m = generate_map(seed=4)
    pos = positions(m)
    for e in m["edges"]:
        assert e["cost"] >= math.dist(pos[e["source"]], pos[e["target"]]) - 1e-9
