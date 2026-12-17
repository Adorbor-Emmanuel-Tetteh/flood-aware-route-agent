"""Tests for src/scenarios.py and the frozen test set in evaluation/."""
import math
from src.scenarios import (DEV_MAP_SEEDS, TEST_FILE, TEST_MAP_SEEDS, build_scenarios,
                           check_frozen_unchanged, check_no_leak, load_scenarios)


def test_same_seeds_give_same_scenarios():
    assert build_scenarios([5]) == build_scenarios([5])


def test_scenario_ids_are_unique():
    _, scenarios = build_scenarios([1, 2])
    ids = [s["scenario_id"] for s in scenarios]
    assert len(ids) == len(set(ids))


def test_goal_cut_off_scenarios_have_no_route():
    _, scenarios = build_scenarios([3])
    cut = [s for s in scenarios if s["kind"] == "goal_cut_off"]
    assert cut and not any(s["route_exists"] for s in cut)


def test_dev_and_test_map_seeds_do_not_overlap():
    assert not set(DEV_MAP_SEEDS) & set(TEST_MAP_SEEDS)


def test_frozen_test_set_has_not_been_edited():
    assert check_frozen_unchanged(), "evaluation/test_scenarios.json changed after freezing"


def test_frozen_test_set_matches_the_code_that_made_it():
    # if generate_map, closures or scenarios change, the frozen set can no longer be rebuilt.
    # Numbers are compared with a tiny tolerance so different computers still agree.
    maps, scenarios = build_scenarios(TEST_MAP_SEEDS)
    frozen_maps, frozen = load_scenarios(TEST_FILE)
    assert scenarios == frozen
    for seed, m in maps.items():
        f = frozen_maps[seed]
        assert [(e["id"], e["source"], e["target"]) for e in m["edges"]] == \
            [(e["id"], e["source"], e["target"]) for e in f["edges"]]
        for a, b in zip(m["edges"], f["edges"]):
            assert math.isclose(a["cost"], b["cost"], rel_tol=1e-9)
        for a, b in zip(m["nodes"], f["nodes"]):
            assert a["id"] == b["id"] and math.isclose(a["x"], b["x"]) and math.isclose(a["y"], b["y"])


def test_no_leak_between_development_and_test_sets():
    assert check_no_leak() == []
