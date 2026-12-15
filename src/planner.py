"""A* search for the flood-aware route agent.

Owner: Gabriel.

A* finds the cheapest route between two junctions. For every junction it works out:
    g = the cost of the best way found so far from the start to this junction
    h = a guess of the cost still to go (straight-line distance to the goal)
    f = g + h, and A* always works on the junction with the lowest f next.

The guess h must never be higher than the real cost left. Straight-line distance is safe
because every road costs at least the straight line between its two junctions.
"""
import heapq
import math


def build_neighbours(network, blocked_roads):
    """Make a lookup: junction id -> list of (neighbour id, road cost, road id).

    Roads work both ways, so each road is added at both of its ends.
    Roads in blocked_roads are skipped (the agent thinks they are closed).
    """
    neighbours = {node["id"]: [] for node in network["nodes"]}
    for road in network["edges"]:
        if road["id"] in blocked_roads:
            continue
        a, b, cost = road["source"], road["target"], road["cost"]
        neighbours[a].append((b, cost, road["id"]))
        neighbours[b].append((a, cost, road["id"]))
    return neighbours


def estimate(positions, junction, goal):
    """h: straight-line distance from a junction to the goal."""
    return math.dist(positions[junction], positions[goal])


def rebuild_route(came_from, start, goal):
    """Walk backwards from the goal to the start, then flip the list round."""
    route = [goal]
    while route[-1] != start:
        route.append(came_from[route[-1]])
    return route[::-1]


def a_star(network, start, goal, blocked_roads):
    """Find the cheapest route from start to goal that avoids blocked_roads.

    Returns (route, cost, nodes_expanded), or None if there is no route.
    nodes_expanded counts the junctions taken off the waiting list (each one counted once).
    """
    neighbours = build_neighbours(network, blocked_roads)
    if start not in neighbours or goal not in neighbours:
        raise ValueError("start or goal is not a junction on the map")
    positions = {node["id"]: (node["x"], node["y"]) for node in network["nodes"]}

    best_cost = {start: 0}      # cheapest cost found so far to reach each junction
    came_from = {}              # junction -> the junction we came from on its best route
    waiting = [(estimate(positions, start, goal), 0, start)]    # entries are (f, g, junction)
    expanded = set()            # junctions we have already worked on
    nodes_expanded = 0

    while waiting:
        f, g, current = heapq.heappop(waiting)   # the entry with the lowest f
        if current in expanded:
            continue            # an old, worse entry for a junction we already did
        expanded.add(current)
        nodes_expanded += 1

        if current == goal:
            return rebuild_route(came_from, start, goal), g, nodes_expanded

        for neighbour, road_cost, _road_id in neighbours[current]:
            new_g = g + road_cost
            if new_g < best_cost.get(neighbour, math.inf):
                # found a cheaper way to reach this neighbour, so remember it
                best_cost[neighbour] = new_g
                came_from[neighbour] = current
                new_f = new_g + estimate(positions, neighbour, goal)
                heapq.heappush(waiting, (new_f, new_g, neighbour))

    return None                 # waiting list ran out and we never reached the goal
