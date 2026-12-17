"""Run every agent on every frozen scenario and write the trip log.

Owner: Gabriel and Emmanuel. Working version so the baseline can run. Read it, change it, own it.

Run it from the repo folder:
    python -m src.scenarios         (freezes the test list into evaluation/)
    python -m src.run_experiment    (writes results/trips.csv)
    python -m src.make_tables       (writes results/baseline_table.md and .csv)
"""
import argparse
import os

from src.agent import run_oracle, run_plan_once
from src.closures import pick_closed_roads, roads_touching
from src.generate_map import generate_map
from src.logger import log_trip, start_log
from src.scenarios import FROZEN_PATH, freeze, load_frozen

MAX_STEPS = 200


def closed_roads_for(scenario, network):
    """Work out which roads are really closed in this scenario."""
    if scenario["closure_rate"] == "cut":
        return roads_touching(network, scenario["goal"])
    road_ids = [road["id"] for road in network["edges"]]
    return pick_closed_roads(road_ids, scenario["closure_rate"], scenario["closure_seed"])


def run_scenario(scenario, log_path=None):
    """Run the oracle and the plan-once baseline on one scenario. Returns {agent name: result}."""
    network = generate_map(scenario["map_seed"])
    closed = closed_roads_for(scenario, network)
    start, goal = scenario["start"], scenario["goal"]
    results = {
        "oracle": run_oracle(network, start, goal, closed),
        "plan_once": run_plan_once(network, start, goal, closed, MAX_STEPS),
    }
    if log_path:
        extra = {"closure_rate": scenario["closure_rate"], "start": start, "goal": goal}
        for name, result in results.items():
            log_trip(log_path, scenario["scenario_id"], name, result, extra)
    return results


def main(scenarios_path=FROZEN_PATH, out_path=os.path.join("results", "trips.csv")):
    if not os.path.exists(scenarios_path):
        print("No frozen list found, building it now.")
        freeze(scenarios_path)
    scenarios = load_frozen(scenarios_path)
    start_log(out_path)
    for scenario in scenarios:
        run_scenario(scenario, out_path)
    print(f"Ran {len(scenarios)} scenarios. Trip log: {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenarios", default=FROZEN_PATH)
    parser.add_argument("--out", default=os.path.join("results", "trips.csv"))
    args = parser.parse_args()
    main(args.scenarios, args.out)
