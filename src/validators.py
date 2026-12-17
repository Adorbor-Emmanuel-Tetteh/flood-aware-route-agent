
"""Input checks and safe failure.

Owner: Cindy.
"""

MAX_STEPS = 200  # step limit so the agent can never loop forever


def validate_request(network, start, goal):
    """Raise ValueError with a clear message if the request is not valid."""

    # Check that a network was provided.
    if not isinstance(network, dict):
        raise ValueError("Network must be a valid dictionary.")

    # Check that the network contains junctions.
    nodes = network.get("nodes")

    if not isinstance(nodes, list) or not nodes:
        raise ValueError("Network must contain at least one junction.")

    # Check that every junction has an ID.
    if any(not isinstance(node, dict) or "id" not in node for node in nodes):
        raise ValueError("Network contains an invalid junction.")

    # Collect all junction IDs.
    junction_ids = {node["id"] for node in nodes}

    # Check the starting junction.
    if start not in junction_ids:
        raise ValueError(f"Starting junction '{start}' does not exist.")

    # Check the destination junction.
    if goal not in junction_ids:
        raise ValueError(f"Destination junction '{goal}' does not exist.")


def no_route_message():
    """Text shown when no route exists. Must say it is a simulation."""

    return "No route was found in this simulated scenario."
