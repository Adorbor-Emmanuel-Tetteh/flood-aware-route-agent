# Data datasheet

All data in this repository is synthetic and simulated only. This project is a simulation, not real navigation software.
There are no human participants and no personal data.

## Source and how it is created
- Maps are made by `src/generate_map.py`: a seeded random geometric graph. The same seed always gives the same map.
- 25 junctions at random positions in a 1 by 1 square. Each junction is joined to its 3 nearest neighbours.
- A road costs its straight-line length, so a straight-line estimate never overestimates the real cost left (needed for A*).
- If a map falls into separate pieces, the closest pieces are joined, so every map is connected before closures.
- Closures are chosen by `src/closures.py` from a separate seed. A closure rate of 10, 20 or 30 percent closes that share of the roads.
- "Cut" scenarios close every road that touches the goal, so they have no valid route (they test the "no route found" case).
- `src/generate_data.py` is the older prototype grid generator from M2. It is not used for the evaluation.

## Test set
- Built by `src/scenarios.py`, frozen in `evaluation/scenarios_frozen.json` (do not edit it after M3).
- 10 final maps (seeds 100 to 109) x 3 closure rates x 5 start and goal pairs = 150 scenarios, plus 10 cut scenarios = 160.
- Start and goal are different junctions at least 0.5 apart.
- Development maps (seeds 1 to 5) are never in the frozen list. `check_no_leakage` and a test enforce this.

## Seeds
- Map seed: 100 to 109 for evaluation, 1 to 5 for development.
- Closure seed: made from the map seed, the closure rate and the pair number (see `src/scenarios.py`).

## Allowed use
Classroom project only.

## Quality checks
- Same seed gives the same map and the same closures (automated tests).
- Every map is connected; every road costs at least its straight-line distance (automated tests).
- Running the experiment twice gives identical results files.

## Known limits
- Maps do not represent real Accra roads or live traffic, so results may not carry over to real conditions.
- Maps are sparse (about 3 neighbours per junction), so at high closure rates many scenarios have no valid route. These are reported separately.
- Small sample: one frozen list of 160 scenarios and one baseline strategy so far.

## Personal data
None.
