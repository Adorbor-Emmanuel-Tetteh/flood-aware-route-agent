"""Starter tests for src/planner.py (A*), written from the hand trace on the S, A, B, G map.

These tests check src/planner.py.
a_star is written, so these now run for real.
"""
import math
import pytest
from src.planner import a_star



# Tiny map from our hand trace. Junctions sit on a line, so straight-line distance
# to G is S=3, A=2, B=1, G=0. No road costs less than the straight line (so A* stays safe).
#   S --1-- A --2-- B --1-- G      plus S-B (4) and A-G (5)
NETWORK = {
    "nodes": [
        {"id": "S", "x": 0, "y": 0},
        {"id": "A", "x": 1, "y": 0},
        {"id": "B", "x": 2, "y": 0},
        {"id": "G", "x": 3, "y": 0},
    ],
    "edges": [
        {"id": "SA", "source": "S", "target": "A", "cost": 1},
        {"id": "SB", "source": "S", "target": "B", "cost": 4},
        {"id": "AB", "source": "A", "target": "B", "cost": 2},
        {"id": "AG", "source": "A", "target": "G", "cost": 5},
        {"id": "BG", "source": "B", "target": "G", "cost": 1},
    ],
}


def test_finds_cheapest_route_from_the_hand_trace():
    route, cost, nodes_expanded = a_star(NETWORK, "S", "G", blocked_roads=set())
    assert route == ["S", "A", "B", "G"]
    assert math.isclose(cost, 4)
    assert 1 <= nodes_expanded <= 4


def test_avoids_a_blocked_road():
    route, cost, _ = a_star(NETWORK, "S", "G", blocked_roads={"BG"})
    assert route == ["S", "A", "G"]
    assert math.isclose(cost, 6)


def test_returns_none_when_every_route_is_blocked():
    assert a_star(NETWORK, "S", "G", blocked_roads={"AG", "BG"}) is None


def test_start_equal_to_goal_costs_nothing():
    route, cost, _ = a_star(NETWORK, "S", "S", blocked_roads=set())
    assert route == ["S"]
    assert cost == 0


def test_roads_work_in_both_directions():
    route, cost, _ = a_star(NETWORK, "G", "S", blocked_roads=set())
    assert route == ["G", "B", "A", "S"]
    assert math.isclose(cost, 4)
