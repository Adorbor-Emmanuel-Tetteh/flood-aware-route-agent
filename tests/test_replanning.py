"""Tests for the re-planning agent on the S, A, B, G map (same map as test_agent.py)."""
import itertools
import math
from src.agent import run_oracle, run_plan_once, run_replanning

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

ROAD_IDS = [e["id"] for e in NETWORK["edges"]]


def all_closure_sets():
    for n in range(len(ROAD_IDS) + 1):
        for combo in itertools.combinations(ROAD_IDS, n):
            yield set(combo)


def test_with_no_closures_replanning_matches_plan_once():
    # the 0 percent closures check: if these ever differ, there is a bug
    a = run_plan_once(NETWORK, "S", "G", set())
    b = run_replanning(NETWORK, "S", "G", set())
    assert b["outcome"] == "success" and b["replans"] == 0
    assert b["route"] == a["route"] and math.isclose(b["cost"], a["cost"])


def test_replans_around_a_closed_road_it_finds_on_the_way():
    r = run_replanning(NETWORK, "S", "G", {"BG"})
    assert r["outcome"] == "success"
    assert r["route"] == ["S", "A", "B", "A", "G"]    # reaches B, finds B-G closed, goes back via A
    assert math.isclose(r["cost"], 10)               # 1 + 2 + 2 + 5
    assert r["replans"] == 1


def test_reports_no_route_when_closures_cut_every_route():
    r = run_replanning(NETWORK, "S", "G", {"AG", "BG"})
    assert r["outcome"] == "no_route"
    assert r["replans"] == 2
    assert r["route"] == ["S", "A", "B", "A"]         # it tried, found both roads into G closed


def test_replanning_succeeds_exactly_when_a_route_exists():
    for closed in all_closure_sets():
        oracle = run_oracle(NETWORK, "S", "G", closed)
        r = run_replanning(NETWORK, "S", "G", closed)
        assert (r["outcome"] == "success") == (oracle["outcome"] == "success"), closed


def test_replanning_is_never_cheaper_than_the_oracle():
    for closed in all_closure_sets():
        r = run_replanning(NETWORK, "S", "G", closed)
        oracle = run_oracle(NETWORK, "S", "G", closed)
        if r["outcome"] == "success":
            assert r["cost"] >= oracle["cost"] - 1e-9


def test_replanning_never_does_worse_than_plan_once():
    for closed in all_closure_sets():
        base = run_plan_once(NETWORK, "S", "G", closed)
        r = run_replanning(NETWORK, "S", "G", closed)
        if base["outcome"] == "success":
            assert r["outcome"] == "success" and math.isclose(r["cost"], base["cost"])


def test_it_never_drives_a_closed_road():
    for closed in all_closure_sets():
        r = run_replanning(NETWORK, "S", "G", closed)
        by_pair = {frozenset((e["source"], e["target"])): e["id"] for e in NETWORK["edges"]}
        used = {by_pair[frozenset(step)] for step in zip(r["route"], r["route"][1:])}
        assert not used & closed


def test_step_limit_stops_the_agent():
    r = run_replanning(NETWORK, "S", "G", set(), max_steps=1)
    assert r["outcome"] == "failure"
    assert len(r["route"]) - 1 == 1
