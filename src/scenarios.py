"""Build and freeze the list of test scenarios.

Owner: Mimi. Working version so the baseline can run. Read it, change it, own it.

A scenario = one trip: which map, which closures, which start and goal.
Development seeds and final-evaluation seeds are different on purpose (no leakage):
we may tune on the development maps, but the frozen list uses only the final maps.
"""
import json
import math
import os
import random

from src.closures import roads_touching  # noqa: F401  (used by run_experiment)
from src.generate_map import generate_map

DEV_MAP_SEEDS = list(range(1, 6))        # for trying things out, never in the frozen list
FINAL_MAP_SEEDS = list(range(100, 110))  # the frozen evaluation maps
CLOSURE_RATES = [0.1, 0.2, 0.3]
PAIRS_PER_SETTING = 5
MIN_TRIP_DISTANCE = 0.5                  # start and goal at least this far apart (map is 1 by 1)
FROZEN_PATH = os.path.join("evaluation", "scenarios_frozen.json")


def _pick_pair(network, rng):
    """Pick a start and goal that are different and far enough apart."""
    ids = [n["id"] for n in network["nodes"]]
    pos = {n["id"]: (n["x"], n["y"]) for n in network["nodes"]}
    for _ in range(200):
        start, goal = rng.sample(ids, 2)
        if math.dist(pos[start], pos[goal]) >= MIN_TRIP_DISTANCE:
            return start, goal
    return rng.sample(ids, 2)   # very unlikely fallback


def build_scenarios(map_seeds=None, closure_rates=None, per_setting=PAIRS_PER_SETTING, cut_per_map=1):
    """Return a list of scenario dicts: scenario_id, map_seed, closure_seed, closure_rate, start, goal.

    Each map also gets `cut_per_map` "cut" scenarios where every road into the goal is closed,
    so we always have some trips with no valid route (to test "no route found").
    """
    map_seeds = FINAL_MAP_SEEDS if map_seeds is None else map_seeds
    closure_rates = CLOSURE_RATES if closure_rates is None else closure_rates
    scenarios = []
    for map_seed in map_seeds:
        network = generate_map(map_seed)
        for rate in closure_rates:
            rng = random.Random(map_seed * 1000 + round(rate * 100))
            for pair_index in range(per_setting):
                start, goal = _pick_pair(network, rng)
                scenarios.append({"map_seed": map_seed, "closure_rate": rate, "start": start, "goal": goal,
                                  "closure_seed": map_seed * 100000 + round(rate * 100) * 100 + pair_index})
        rng = random.Random(map_seed * 1000 + 999)
        for pair_index in range(cut_per_map):
            start, goal = _pick_pair(network, rng)
            scenarios.append({"map_seed": map_seed, "closure_rate": "cut", "start": start, "goal": goal,
                              "closure_seed": map_seed * 100000 + 99000 + pair_index})
    for number, scenario in enumerate(scenarios, start=1):
        scenario["scenario_id"] = f"S{number:03d}"
    return scenarios


def check_no_leakage(scenarios):
    """Raise if any scenario uses a development map. Call this before freezing."""
    used = {s["map_seed"] for s in scenarios}
    leaked = used & set(DEV_MAP_SEEDS)
    if leaked:
        raise ValueError(f"development maps leaked into the evaluation list: {sorted(leaked)}")


def freeze(path=FROZEN_PATH):
    """Build the list, check for leakage, and write it to evaluation/. Do not edit it afterwards."""
    scenarios = build_scenarios()
    check_no_leakage(scenarios)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(scenarios, f, indent=1)
    return scenarios


def load_frozen(path=FROZEN_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    frozen = freeze()
    print(f"Froze {len(frozen)} scenarios into {FROZEN_PATH}")
