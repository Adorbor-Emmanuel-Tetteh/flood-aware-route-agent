
"""Three traced demo cases.

Owner: Cindy.

All examples use synthetic, simulated scenarios.
"""

from src.scenarios import load_scenarios, TEST_FILE
from src.agent import run_oracle, run_plan_once
from src.planner import a_star
from src.validators import validate_request


def say(message):
    """Print one line clearly labelled as simulated."""
    print(f"[SIMULATED] {message}")


def get_road_lookup(network):
    """Find the road connecting each pair of junctions."""
    roads = {}

    for road in network["edges"]:
        key = frozenset((road["source"], road["target"]))

        if key not in roads or road["cost"] < roads[key]["cost"]:
            roads[key] = road

    return roads


def show_success(scenario, network):
    """Demonstrate a trip that successfully reaches its destination."""
    say("CASE 1: NORMAL JOURNEY")
    say(f"Scenario: {scenario['scenario_id']}")
    say(f"Input: {scenario['start']} -> {scenario['goal']}")

    validate_request(network, scenario["start"], scenario["goal"])

    say("Decision: Request validation passed.")
    say("Decision: Plan once using A* while assuming all roads are open.")

    result = run_plan_once(
        network,
        scenario["start"],
        scenario["goal"],
        set(scenario["closed_roads"]),
    )

    roads = get_road_lookup(network)

    for here, there in zip(result["route"], result["route"][1:]):
        road = roads[frozenset((here, there))]
        say(f"Decision: Road {road['id']} from {here} to {there} is open. Travel.")

    correct = result["outcome"] == "success" and result["route"][-1] == scenario["goal"]

    say(f"Output: {result}")
    say(f"Correct result: {correct} - the agent reached the destination.")
    say("END CASE 1")


def show_incomplete(network):
    """Demonstrate safe handling of an incomplete request."""
    say("CASE 2: INCOMPLETE REQUEST")
    say("Input: A valid network and starting junction, but no destination.")

    try:
        validate_request(network, "N8", None)
        correct = False
        say("Decision: Request unexpectedly passed validation.")

    except ValueError as error:
        correct = True
        say(f"Decision: Reject the incomplete request. Reason: {error}")

    say(f"Output: Request rejected safely.")
    say(f"Correct result: {correct} - an incomplete request must not proceed.")
    say("END CASE 2")


def show_failure(scenario, network):
    """Demonstrate a genuine plan-once failure."""
    say("CASE 3: CLOSED ROAD FAILURE")
    say(f"Scenario: {scenario['scenario_id']}")
    say(f"Input: {scenario['start']} -> {scenario['goal']}")

    oracle = run_oracle(
        network,
        scenario["start"],
        scenario["goal"],
        set(scenario["closed_roads"]),
    )

    say(f"Decision: Oracle confirms a valid route exists: {oracle['outcome']}.")

    planned = a_star(network, scenario["start"], scenario["goal"], set())
    planned_route = planned[0]
    roads = get_road_lookup(network)
    closed_roads = set(scenario["closed_roads"])

    say(f"Decision: Plan once with all roads assumed open. Planned route: {planned_route}")

    for here, there in zip(planned_route, planned_route[1:]):
        road = roads[frozenset((here, there))]

        if road["id"] in closed_roads:
            say(f"Decision: Road {road['id']} from {here} to {there} is closed.")
            say("Decision: Stop. The plan-once agent does not replan.")
            break

        say(f"Decision: Road {road['id']} from {here} to {there} is open. Travel.")

    result = run_plan_once(
        network,
        scenario["start"],
        scenario["goal"],
        closed_roads,
    )

    correct = oracle["outcome"] == "success" and result["outcome"] == "failure"

    say(f"Output: {result}")
    say(f"Correct result: {correct} - a valid route existed, but the agent failed.")
    say("END CASE 3")


def main():
    """Run three demonstrations using the frozen test scenarios."""
    maps, scenarios = load_scenarios(TEST_FILE)
    by_id = {scenario["scenario_id"]: scenario for scenario in scenarios}

    normal = by_id["S002"]
    failure = by_id["S001"]

    normal_network = maps[normal["map_seed"]]
    failure_network = maps[failure["map_seed"]]

    say("FLOOD-AWARE ROUTE AGENT DEMONSTRATION")
    say("All maps, roads, closures and journeys are synthetic simulations.")

    show_success(normal, normal_network)
    show_incomplete(normal_network)
    show_failure(failure, failure_network)

    say("DEMONSTRATION COMPLETE")


if __name__ == "__main__":
    main()
