"""Turn the trip log into the baseline results table and the list of real failures.

Owner: Valary.

Rules (write these in the report too):
- A scenario is "valid" when the oracle found a route (the closures did not cut every route).
- Success rate = trips that reached the goal / valid scenarios.
- Scenarios with no valid route are counted separately, never as a failure of the agent.
- Extra cost over the oracle only uses completed trips.
- Rows are grouped by scenario kind (random, on_route, goal_cut_off) and closure rate.
"""
import csv
import os
from collections import defaultdict

KIND_ORDER = {"random": 0, "on_route": 1, "goal_cut_off": 2}


def read_trips(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _by_scenario(trips):
    by = defaultdict(dict)
    for row in trips:
        by[row["scenario_id"]][row["agent"]] = row
    return by


def build_table(trips):
    table = defaultdict(lambda: {"valid": 0, "success": 0, "no_route": 0, "extra": [], "nodes": []})
    for scenario_id, agents in _by_scenario(trips).items():
        oracle = agents["oracle"]
        kind = oracle["kind"]
        rate = "all" if kind == "goal_cut_off" else oracle["closure_rate"]
        for name, row in agents.items():
            if name == "oracle":
                continue
            cell = table[(name, kind, rate)]
            if oracle["outcome"] == "no_route":
                cell["no_route"] += 1
                continue
            cell["valid"] += 1
            cell["nodes"].append(int(row["nodes_expanded"]))
            if row["outcome"] == "success":
                cell["success"] += 1
                cell["extra"].append(float(row["cost"]) - float(oracle["cost"]))
    return table


def failure_rows(trips):
    """Trips where plan-once failed although a valid route existed (the oracle found one)."""
    rows = []
    for scenario_id, agents in sorted(_by_scenario(trips).items()):
        oracle, baseline = agents["oracle"], agents["plan_once"]
        if oracle["outcome"] == "success" and baseline["outcome"] == "failure":
            rows.append({"scenario_id": scenario_id, "kind": oracle["kind"],
                         "closure_rate": oracle["closure_rate"], "start": oracle["start"],
                         "goal": oracle["goal"], "oracle_cost": oracle["cost"],
                         "plan_once_route_travelled": baseline["route"],
                         "plan_once_cost_spent": baseline["cost"],
                         "steps_before_stopping": baseline["steps"]})
    return rows


def write_failures(rows, path):
    """Write every real failure. Pick 5 from here for the Template B failure log."""
    fields = ["scenario_id", "kind", "closure_rate", "start", "goal", "oracle_cost",
              "plan_once_route_travelled", "plan_once_cost_spent", "steps_before_stopping"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def write_tables(table, csv_path, md_path):
    header = ["agent", "kind", "closure_rate", "valid_trips", "successes", "success_rate",
              "mean_extra_cost_vs_oracle", "mean_nodes_expanded", "no_route_scenarios"]
    rows = []
    keys = sorted(table, key=lambda k: (k[0], KIND_ORDER.get(k[1], 9), str(k[2])))
    for (name, kind, rate) in keys:
        c = table[(name, kind, rate)]
        rate_text = rate if rate == "all" else f"{float(rate):.0%}"
        success_rate = "" if c["valid"] == 0 else f"{c['success'] / c['valid']:.1%}"
        extra = "" if not c["extra"] else f"{sum(c['extra']) / len(c['extra']):.4f}"
        nodes = "" if not c["nodes"] else f"{sum(c['nodes']) / len(c['nodes']):.1f}"
        rows.append([name, kind, rate_text, c["valid"], c["success"], success_rate, extra, nodes, c["no_route"]])
    os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n")
        for r in rows:
            f.write("| " + " | ".join(str(x) for x in r) + " |\n")
    return header, rows


def main(trips_path=os.path.join("results", "trips.csv")):
    trips = read_trips(trips_path)
    failures = failure_rows(trips)
    write_failures(failures, os.path.join("results", "failures.csv"))
    print(f"{len(failures)} real failures written to results/failures.csv")
    header, rows = write_tables(build_table(trips), os.path.join("results", "baseline_table.csv"),
                                os.path.join("results", "baseline_table.md"))
    print(" | ".join(header))
    for r in rows:
        print(" | ".join(str(x) for x in r))


if __name__ == "__main__":
    main()
