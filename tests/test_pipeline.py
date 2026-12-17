"""Tests for the experiment runner on the frozen test set."""
import csv
from src.make_tables import build_table, failure_rows
from src.run_experiment import main, run_scenario
from src.scenarios import TEST_FILE, load_scenarios

MAPS, SCENARIOS = load_scenarios(TEST_FILE)


def test_oracle_is_never_costlier_than_plan_once_on_any_scenario():
    for s in SCENARIOS:
        results = run_scenario(s, MAPS[s["map_seed"]])
        if results["plan_once"]["outcome"] == "success":
            assert results["oracle"]["cost"] <= results["plan_once"]["cost"] + 1e-9


def test_oracle_agrees_with_the_route_exists_flag_in_the_scenario_file():
    for s in SCENARIOS:
        oracle = run_scenario(s, MAPS[s["map_seed"]])["oracle"]
        assert (oracle["outcome"] == "success") == s["route_exists"]


def test_nobody_succeeds_when_the_goal_is_cut_off():
    for s in [s for s in SCENARIOS if s["kind"] == "goal_cut_off"]:
        results = run_scenario(s, MAPS[s["map_seed"]])
        assert results["oracle"]["outcome"] == "no_route"
        assert results["plan_once"]["outcome"] != "success"


def test_running_twice_gives_identical_logs(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    main(out_path=str(a))
    main(out_path=str(b))
    assert a.read_text(encoding="utf-8") == b.read_text(encoding="utf-8")
    with open(a, newline="", encoding="utf-8") as f:
        trips = list(csv.DictReader(f))
    assert len(trips) == 2 * len(SCENARIOS)
    assert build_table(trips)
    assert all(r["scenario_id"] for r in failure_rows(trips))
