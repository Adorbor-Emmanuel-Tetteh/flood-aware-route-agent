# Data datasheet

All data in this repository is synthetic and simulated only. The maps do not represent real
Accra roads or live traffic. This project is a classroom simulation, not real navigation software.
Owner: Mimi (Data and Evaluation).

## How the data is made

| Step | File | What it does |
| :--- | :--- | :--- |
| Map | `src/generate_map.py` | A random geometric graph. 25 junctions are placed at random points in a 1 x 1 square. Each junction is joined to its 3 nearest neighbours (duplicates removed, the 10 test maps have 45 to 50 roads each). A road costs its straight-line length. If the map comes out in separate pieces, the closest pair of junctions between pieces is joined until it is one piece. |
| Closures | `src/closures.py` | From its own seed, closes `round(rate x number of roads)` roads, at rates 10%, 20% and 30%. |
| Scenarios | `src/scenarios.py` | For each map: 5 start and goal pairs (at least 0.5 apart in a straight line) x 3 closure rates, plus extra scenarios described below. Each scenario stores the closed roads and whether any route still exists. |

The same seed always gives the same map, closures and scenarios. Seeds are fixed in `src/scenarios.py`.

## Scenario kinds

| Kind | Per map | What it is for |
| :--- | :--- | :--- |
| `random` | 15 (5 pairs x 3 rates) | Main experiment: closures picked at random, found on arrival. |
| `on_route` | 3 (one per rate) | Random closures plus one closed road on the open-map best route, so the agent is sure to meet a closure. |
| `goal_cut_off` | 1 | Every road into the goal is closed, so no route exists. Tests the "no route found" safeguard. |

When the agent learns of a closure is set by the agent, not by the data: found on arrival
(plan-once and re-planning agents) or known in advance (oracle reference).

## Development set and final test set (no leakage)

| Set | Map seeds | File | Rule |
| :--- | :--- | :--- | :--- |
| Development | 0 to 99 (file uses 0 to 9) | `evaluation/dev_scenarios.json` | Use freely while writing and debugging code. Unit tests also use seeds in this range. |
| Final test | 1000 to 1009 | `evaluation/test_scenarios.json` | **Frozen** on 17 Dec 2026. Only used for reported results. Never edited. |

Closure seeds are worked out as `map_seed x 1000 + rate_index x 100 + pair_index`, so the two
sets cannot share closure seeds either. Each file holds its maps as well as its scenarios, so the
frozen set does not depend on re-running the generator.

Integrity checks (all automated in `tests/test_scenarios.py`):
- `evaluation/test_scenarios.sha256` records the checksum made at freezing. A test fails if the file changes.
- A test fails if the current code can no longer rebuild exactly the frozen set (catches silent changes to the generator).
- A leak check confirms no shared map seeds, closure seeds or map layouts between the two sets.
- `python -m src.scenarios --check` runs the checksum and leak checks by hand.

If the frozen set ever has to change, the team writes a dated note here explaining why first.

## Final test set: what is in it

| | Count |
| :--- | :--- |
| Maps | 10 |
| Scenarios | 190 (150 `random`, 30 `on_route`, 10 `goal_cut_off`) |
| Scenarios with no valid route | 44 (23%): 10 `goal_cut_off`, 24 `random`, 10 `on_route` |

The M2 proposal planned about 10% no-route scenarios. Random closures at 20% and 30% cut more
maps than expected, because each junction has only about 4 roads. No-route scenarios are reported
separately, as the proposal says: a correct "no route found" counts as success of the safeguard,
not of the trip.

## How to rebuild

```
python -m src.scenarios --dev       # development set
python -m src.scenarios --check     # confirm the frozen set is unchanged and does not leak
python -m pytest                    # all tests
```
`--freeze` refuses to overwrite the frozen file.

## Allowed use
Classroom project only.

## Known limits
- Simulated maps only; results may not carry over to real roads or real flooding.
- All roads work both ways and closures do not change during a trip (mid-trip closures are a stretch goal).
- Road cost is straight-line length only; it does not model traffic, road type or flood depth.

## Older prototype
`src/generate_data.py` and `data/sample_network_seed42.json` are the 6 x 6 grid prototype from M2.
They showed that seeded data could be generated. They are not used for any results.

## Personal data
None. No human participants.
