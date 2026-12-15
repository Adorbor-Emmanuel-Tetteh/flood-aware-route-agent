"""Tests for src/agent.py: the oracle and the plan-once baseline, on the S, A, B, G map."""
import math
from src.agent import run_oracle, run_plan_once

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


def test_oracle_with_no_closures_finds_the_cheapest_route():
    r = run_oracle(NETWORK, "S", "G", set())
    assert r["outcome"] == "success"
    assert r["route"] == ["S", "A", "B", "G"]
    assert math.isclose(r["cost"], 4)


def test_oracle_goes_around_a_closed_road():
    r = run_oracle(NETWORK, "S", "G", {"BG"})
    assert r["outcome"] == "success"
    assert r["route"] == ["S", "A", "G"]
    assert math.isclose(r["cost"], 6)


def test_oracle_reports_no_route_when_closures_cut_every_route():
    r = run_oracle(NETWORK, "S", "G", {"AG", "BG"})
    assert r["outcome"] == "no_route"
    assert r["cost"] is None


def test_with_no_closures_plan_once_matches_the_oracle():
    # the 0 percent closures sanity check: if these ever differ, there is a bug
    oracle = run_oracle(NETWORK, "S", "G", set())
    baseline = run_plan_once(NETWORK, "S", "G", set())
    assert baseline["outcome"] == "success"
    assert baseline["route"] == oracle["route"]
    assert math.isclose(baseline["cost"], oracle["cost"])


def test_plan_once_stops_at_the_first_closed_road():
    r = run_plan_once(NETWORK, "S", "G", {"BG"})
    assert r["outcome"] == "failure"
    assert r["route"] == ["S", "A", "B"]          # it got as far as B
    assert math.isclose(r["cost"], 3)             # and spent 1 + 2 getting there
    assert r["replans"] == 0


def test_plan_once_is_fine_when_the_closure_is_not_on_its_route():
    r = run_plan_once(NETWORK, "S", "G", {"SB"})
    assert r["outcome"] == "success"
    assert math.isclose(r["cost"], 4)


def test_plan_once_is_never_cheaper_than_the_oracle():
    for closed in [set(), {"SB"}, {"AG"}, {"SB", "AG"}]:
        baseline = run_plan_once(NETWORK, "S", "G", closed)
        oracle = run_oracle(NETWORK, "S", "G", closed)
        if baseline["outcome"] == "success":
            assert baseline["cost"] >= oracle["cost"] - 1e-9


def test_start_equal_to_goal_costs_nothing():
    r = run_plan_once(NETWORK, "S", "S", set())
    assert r["outcome"] == "success"
    assert r["route"] == ["S"]
    assert r["cost"] == 0


def test_step_limit_stops_the_agent():
    r = run_plan_once(NETWORK, "S", "G", set(), max_steps=1)
    assert r["outcome"] == "failure"
    assert len(r["route"]) - 1 == 1
