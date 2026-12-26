"""Run every agent on every frozen test scenario and write the trip log.

Owner: Gabriel and Emmanuel.

Run it from the repo folder:
    python -m src.scenarios --check   (confirm the frozen set is unchanged and does not leak)
    python -m src.run_experiment      (writes results/trips.csv)
    python -m src.make_tables         (writes the results tables and results/failures.csv)

The scenario file already holds each map and the roads that are really closed, so the
agents are run on exactly the same trips every time. Only the oracle knows the closures
before the trip. The plan-once agent finds out on arrival.
"""
import argparse
import os

from src.agent import run_oracle, run_plan_once, run_replanning
from src.logger import log_trip, start_log
from src.scenarios import TEST_FILE, check_frozen_unchanged, load_scenarios

MAX_STEPS = 200


def run_scenario(scenario, network, log_path=None):
    """Run the oracle, the plan-once baseline and the re-planning agent on one scenario. Returns {agent name: result}."""
    closed = set(scenario["closed_roads"])
    start, goal = scenario["start"], scenario["goal"]
    results = {
        "oracle": run_oracle(network, start, goal, closed),
        "plan_once": run_plan_once(network, start, goal, closed, MAX_STEPS),
        "replanning": run_replanning(network, start, goal, closed, MAX_STEPS),
    }
    if log_path:
        extra = {"kind": scenario["kind"], "closure_rate": scenario["closure_rate"],
                 "start": start, "goal": goal}
        for name, result in results.items():
            log_trip(log_path, scenario["scenario_id"], name, result, extra)
    return results


def main(scenarios_path=TEST_FILE, out_path=os.path.join("results", "trips.csv")):
    if str(scenarios_path) == str(TEST_FILE) and not check_frozen_unchanged():
        raise SystemExit("The frozen test file changed after freezing. Stop and tell the team.")
    maps, scenarios = load_scenarios(scenarios_path)
    start_log(out_path)
    for scenario in scenarios:
        run_scenario(scenario, maps[scenario["map_seed"]], out_path)
    print(f"Ran {len(scenarios)} scenarios from {scenarios_path}. Trip log: {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", default=str(TEST_FILE))
    parser.add_argument("--out", default=os.path.join("results", "trips.csv"))
    args = parser.parse_args()
    main(args.scenarios, args.out)
