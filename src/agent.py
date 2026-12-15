"""The agents: plan-once baseline, oracle reference and (later) the re-planning agent.

Owner: Gabriel.

Every function returns a dict with the same keys:
    outcome         "success", "failure" or "no_route"
    route           the junctions the agent actually travelled (a list of ids)
    cost            total cost of the roads travelled (None when no route exists)
    nodes_expanded  how many junctions A* worked on while planning
    replans         how many times the agent planned again (always 0 for these two)

closed_roads is the set of road ids that are REALLY closed in this scenario.
Only the oracle gets to see it before the trip. The plan-once agent finds out on arrival.
"""
from src.planner import a_star


def _roads_by_pair(network):
    """Lookup: the two junctions at the ends of a road -> that road (cheapest if there are two)."""
    lookup = {}
    for road in network["edges"]:
        key = frozenset((road["source"], road["target"]))
        if key not in lookup or road["cost"] < lookup[key]["cost"]:
            lookup[key] = road
    return lookup


def _result(outcome, route, cost, nodes_expanded, replans=0):
    return {"outcome": outcome, "route": route, "cost": cost,
            "nodes_expanded": nodes_expanded, "replans": replans}


def run_oracle(network, start, goal, closed_roads):
    """Reference run: A* that knows every closure from the start.

    Nobody can travel for less than this, so it is the cost floor. It is not a competitor.
    """
    found = a_star(network, start, goal, closed_roads)
    if found is None:
        return _result("no_route", [], None, 0)      # the closures cut every route
    route, cost, nodes_expanded = found
    return _result("success", route, cost, nodes_expanded)


def run_plan_once(network, start, goal, closed_roads, max_steps=200):
    """Baseline: plan once with A* as if nothing is closed, then follow the route.

    If the next road on the route is really closed, stop. That trip counts as a failure,
    and cost is what was spent before stopping. The agent never plans again.
    """
    planned = a_star(network, start, goal, set())    # plans knowing NO closures
    if planned is None:
        return _result("no_route", [], None, 0)      # no route even on the fully open map
    route, _planned_cost, nodes_expanded = planned

    roads = _roads_by_pair(network)
    travelled = [route[0]]
    cost_so_far = 0.0
    for here, there in zip(route, route[1:]):
        if len(travelled) - 1 >= max_steps:          # step limit, so it can never loop forever
            return _result("failure", travelled, cost_so_far, nodes_expanded)
        road = roads[frozenset((here, there))]
        if road["id"] in closed_roads:               # only now does the agent find out
            return _result("failure", travelled, cost_so_far, nodes_expanded)
        cost_so_far += road["cost"]
        travelled.append(there)
    return _result("success", travelled, cost_so_far, nodes_expanded)


def run_replanning(network, start, goal, closed_roads, max_steps):
    """Our improvement (M4): same as plan-once, but on a closed road mark it, then plan again."""
    raise NotImplementedError("run_replanning is for M4")
