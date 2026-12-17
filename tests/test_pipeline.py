"""Tests for closures, scenarios (frozen list, no leakage) and the experiment runner."""
import pytest
from src.closures import pick_closed_roads
from src.generate_map import generate_map
from src.run_experiment import closed_roads_for, run_scenario
from src.scenarios import DEV_MAP_SEEDS, build_scenarios, check_no_leakage


def test_same_closure_seed_gives_same_closed_roads():
    ids = [f"E{i}" for i in range(40)]
    assert pick_closed_roads(ids, 0.2, seed=5) == pick_closed_roads(ids, 0.2, seed=5)
    assert len(pick_closed_roads(ids, 0.2, seed=5)) == 8


def test_scenario_list_is_repeatable_and_ids_are_unique():
    a = build_scenarios(map_seeds=[100, 101])
    assert a == build_scenarios(map_seeds=[100, 101])
    assert len({s["scenario_id"] for s in a}) == len(a)
    assert all(s["start"] != s["goal"] for s in a)


def test_development_maps_cannot_leak_into_the_frozen_list():
    with pytest.raises(ValueError):
        check_no_leakage(build_scenarios(map_seeds=[DEV_MAP_SEEDS[0]]))


def test_cut_scenarios_have_no_route_and_both_agents_cope():
    cut = [s for s in build_scenarios(map_seeds=[100]) if s["closure_rate"] == "cut"][0]
    results = run_scenario(cut)
    assert results["oracle"]["outcome"] == "no_route"
    assert results["plan_once"]["outcome"] != "success"


def test_oracle_is_never_costlier_than_plan_once_on_any_scenario():
    for scenario in build_scenarios(map_seeds=[100, 101]):
        results = run_scenario(scenario)
        if results["plan_once"]["outcome"] == "success":
            assert results["oracle"]["cost"] <= results["plan_once"]["cost"] + 1e-9
