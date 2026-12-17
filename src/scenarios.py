"""Build the list of test scenarios and freeze it in evaluation/.

Owner: Mimi.

A scenario is one trip: a map, a start, a goal and the set of roads that are really closed.
Every agent (plan-once, oracle, later re-planning) is run on exactly the same scenarios.

Two separate sets, made from seeds that never overlap:
    development set  map seeds 0 to 99      -> evaluation/dev_scenarios.json
                     use it freely while writing and debugging code
    final test set   map seeds 1000 to 1009 -> evaluation/test_scenarios.json
                     FROZEN: made once, never edited, only used for the reported results

Scenario kinds:
    random        a share of roads (10, 20 or 30%) is closed at random
    on_route      the same, plus one road on the open-map best route is closed,
                  so the closure is sure to be met on the way
    goal_cut_off  the same, plus every road into the goal is closed, so no route exists.
                  This tests that agents say "no route found" instead of pretending.

Commands:
    python -m src.scenarios --dev        write the development set (can be redone any time)
    python -m src.scenarios --freeze     write and freeze the final test set (once only)
    python -m src.scenarios --check      check the frozen file is unchanged and does not leak
"""
import argparse
import hashlib
import json
import math
import random
from pathlib import Path

from src.closures import pick_closed_roads
from src.generate_map import generate_map
from src.planner import a_star

DEV_MAP_SEEDS = list(range(0, 100))
TEST_MAP_SEEDS = list(range(1000, 1010))
CLOSURE_RATES = [0.1, 0.2, 0.3]
PAIRS_PER_SETTING = 5           # start and goal pairs per map and closure rate
MIN_TRIP_LENGTH = 0.5           # start and goal at least this far apart (straight line)

EVAL_DIR = Path("evaluation")
DEV_FILE = EVAL_DIR / "dev_scenarios.json"
TEST_FILE = EVAL_DIR / "test_scenarios.json"
CHECKSUM_FILE = EVAL_DIR / "test_scenarios.sha256"


def closure_seed_for(map_seed, rate_index, pair_index):
    """Each scenario gets its own closure seed, worked out from the map seed.

    Because dev and test map seeds never overlap, their closure seeds never overlap either.
    """
    return map_seed * 1000 + rate_index * 100 + pair_index


def pick_start_goal_pairs(network, how_many, seed):
    """Pick start and goal junctions that are far enough apart to make a real trip."""
    rng = random.Random(seed)
    pos = {n["id"]: (n["x"], n["y"]) for n in network["nodes"]}
    ids = sorted(pos)
    pairs = []
    while len(pairs) < how_many:
        start, goal = rng.sample(ids, 2)
        if math.dist(pos[start], pos[goal]) >= MIN_TRIP_LENGTH and (start, goal) not in pairs:
            pairs.append((start, goal))
    return pairs


def _scenario(number, kind, map_seed, closure_seed, rate, start, goal, closed, network):
    return {
        "scenario_id": f"S{number:03d}",
        "kind": kind,
        "map_seed": map_seed,
        "closure_seed": closure_seed,
        "closure_rate": rate,
        "start": start,
        "goal": goal,
        "closed_roads": sorted(closed),
        # True if some route avoids every closed road. Worked out with A* knowing all closures.
        "route_exists": a_star(network, start, goal, set(closed)) is not None,
    }


def build_scenarios(map_seeds, closure_rates=CLOSURE_RATES, per_setting=PAIRS_PER_SETTING):
    """Return (maps, scenarios) for the given map seeds.

    maps is {map_seed: map}. scenarios is a list of dicts with: scenario_id, kind, map_seed,
    closure_seed, closure_rate, start, goal, closed_roads, route_exists.
    """
    maps, scenarios = {}, []
    for map_seed in map_seeds:
        network = generate_map(seed=map_seed)
        maps[map_seed] = network
        road_ids = [e["id"] for e in network["edges"]]
        pairs = pick_start_goal_pairs(network, per_setting, seed=map_seed * 1000 + 999)

        for r, rate in enumerate(closure_rates):
            # kind "random": closures picked at random, start and goal vary
            for p, (start, goal) in enumerate(pairs):
                cs = closure_seed_for(map_seed, r, p)
                closed = pick_closed_roads(road_ids, rate, cs)
                scenarios.append(_scenario(len(scenarios) + 1, "random", map_seed, cs, rate,
                                           start, goal, closed, network))

            # kind "on_route": also close one road on the best route of the open map
            start, goal = pairs[0]
            cs = closure_seed_for(map_seed, r, 50)
            closed = pick_closed_roads(road_ids, rate, cs)
            route, _, _ = a_star(network, start, goal, set())
            on_route = _roads_on_route(network, route)
            closed.add(random.Random(cs).choice(on_route))
            scenarios.append(_scenario(len(scenarios) + 1, "on_route", map_seed, cs, rate,
                                       start, goal, closed, network))

        # kind "goal_cut_off": one per map, so about 10 percent of scenarios have no route
        start, goal = pairs[1 % len(pairs)]
        cs = closure_seed_for(map_seed, 0, 60)
        closed = pick_closed_roads(road_ids, closure_rates[0], cs)
        closed |= {e["id"] for e in network["edges"] if goal in (e["source"], e["target"])}
        scenarios.append(_scenario(len(scenarios) + 1, "goal_cut_off", map_seed, cs,
                                   closure_rates[0], start, goal, closed, network))
    return maps, scenarios


def _roads_on_route(network, route):
    by_pair = {frozenset((e["source"], e["target"])): e["id"] for e in network["edges"]}
    return [by_pair[frozenset(step)] for step in zip(route, route[1:])]


def _to_json(set_name, map_seeds, maps, scenarios):
    data = {
        "metadata": {
            "data_origin": "SYNTHETIC_SIMULATED_ONLY",
            "set": set_name,
            "map_seeds": map_seeds,
            "closure_rates": CLOSURE_RATES,
            "scenario_count": len(scenarios),
            "note": "Simulated maps. They do not represent real Accra roads or live traffic.",
        },
        "maps": {str(seed): m for seed, m in maps.items()},
        "scenarios": scenarios,
    }
    return json.dumps(data, indent=1, sort_keys=True)


def write_dev_set():
    maps, scenarios = build_scenarios(DEV_MAP_SEEDS[:10])
    EVAL_DIR.mkdir(exist_ok=True)
    DEV_FILE.write_text(_to_json("development", DEV_MAP_SEEDS[:10], maps, scenarios), encoding="utf-8")
    return scenarios


def freeze_test_set(force=False):
    """Write the final test set once and record its checksum. Refuses to overwrite."""
    if TEST_FILE.exists() and not force:
        raise FileExistsError(f"{TEST_FILE} is frozen. Do not change it without a written note.")
    maps, scenarios = build_scenarios(TEST_MAP_SEEDS)
    EVAL_DIR.mkdir(exist_ok=True)
    TEST_FILE.write_text(_to_json("final_test", TEST_MAP_SEEDS, maps, scenarios), encoding="utf-8")
    CHECKSUM_FILE.write_text(_sha256(TEST_FILE) + "\n", encoding="utf-8")
    return scenarios


def load_scenarios(path=TEST_FILE):
    """Load a scenario file. Returns (maps keyed by int seed, list of scenarios)."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return {int(k): v for k, v in data["maps"].items()}, data["scenarios"]


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_frozen_unchanged():
    """True if the frozen test file still matches the checksum written when it was frozen."""
    return _sha256(TEST_FILE) == CHECKSUM_FILE.read_text(encoding="utf-8").strip()


def check_no_leak(dev_path=DEV_FILE, test_path=TEST_FILE):
    """Return a list of problems. Empty list = development and test sets do not overlap."""
    dev_maps, dev = load_scenarios(dev_path)
    test_maps, test = load_scenarios(test_path)
    problems = []
    if set(dev_maps) & set(test_maps):
        problems.append("same map seed in both sets")
    if {s["closure_seed"] for s in dev} & {s["closure_seed"] for s in test}:
        problems.append("same closure seed in both sets")
    if set(test_maps) & set(DEV_MAP_SEEDS):
        problems.append("a test map seed is inside the development seed range")
    dev_layouts = {json.dumps(m["nodes"], sort_keys=True) for m in dev_maps.values()}
    if any(json.dumps(m["nodes"], sort_keys=True) in dev_layouts for m in test_maps.values()):
        problems.append("a test map has the same layout as a development map")
    return problems


def main():
    parser = argparse.ArgumentParser(description="Build, freeze and check scenario sets.")
    parser.add_argument("--dev", action="store_true", help="write the development set")
    parser.add_argument("--freeze", action="store_true", help="write and freeze the test set")
    parser.add_argument("--check", action="store_true", help="check the frozen set and leakage")
    args = parser.parse_args()
    if args.dev:
        print(f"Wrote {len(write_dev_set())} development scenarios to {DEV_FILE}")
    if args.freeze:
        print(f"Froze {len(freeze_test_set())} test scenarios in {TEST_FILE}")
    if args.check:
        print("Frozen file unchanged:", check_frozen_unchanged())
        problems = check_no_leak()
        print("Leak check:", "no overlap found" if not problems else problems)


if __name__ == "__main__":
    main()
