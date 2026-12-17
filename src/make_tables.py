"""Turn the trip log into the baseline results table.

Owner: Valary. Working version so the first results table exists. Read it, change it, own it.

Rules (write these in the report too):
- A scenario is "valid" when the oracle found a route (the closures did not cut every route).
- Success rate = trips that reached the goal / valid scenarios.
- Scenarios with no valid route are counted separately, never as a failure of the agent.
- Extra cost over the oracle only uses completed trips.
"""
import csv
import os
from collections import defaultdict


def read_trips(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_table(trips):
    by_scenario = defaultdict(dict)
    for row in trips:
        by_scenario[row["scenario_id"]][row["agent"]] = row
    table = defaultdict(lambda: {"valid": 0, "success": 0, "no_route": 0, "extra": [], "nodes": []})
    for scenario_id, agents in by_scenario.items():
        oracle = agents["oracle"]
        rate = oracle["closure_rate"]
        for name, row in agents.items():
            if name == "oracle":
                continue
            cell = table[(name, rate)]
            if oracle["outcome"] == "no_route":
                cell["no_route"] += 1
                continue
            cell["valid"] += 1
            cell["nodes"].append(int(row["nodes_expanded"]))
            if row["outcome"] == "success":
                cell["success"] += 1
                cell["extra"].append(float(row["cost"]) - float(oracle["cost"]))
    return table


def write_tables(table, csv_path, md_path):
    header = ["agent", "closure_rate", "valid_trips", "successes", "success_rate",
              "mean_extra_cost_vs_oracle", "mean_nodes_expanded", "no_route_scenarios"]
    rows = []
    for (name, rate), c in sorted(table.items(), key=lambda kv: (kv[0][0], str(kv[0][1]))):
        rate_text = "cut" if rate == "cut" else f"{float(rate):.0%}"
        success_rate = "" if c["valid"] == 0 else f"{c['success'] / c['valid']:.1%}"
        extra = "" if not c["extra"] else f"{sum(c['extra']) / len(c['extra']):.4f}"
        nodes = "" if not c["nodes"] else f"{sum(c['nodes']) / len(c['nodes']):.1f}"
        rows.append([name, rate_text, c["valid"], c["success"], success_rate, extra, nodes, c["no_route"]])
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


def failure_rows(trips):
    """Trips where plan-once failed although a valid route existed (the oracle found one)."""
    by_scenario = defaultdict(dict)
    for row in trips:
        by_scenario[row["scenario_id"]][row["agent"]] = row
    rows = []
    for scenario_id, agents in sorted(by_scenario.items()):
        oracle, baseline = agents["oracle"], agents["plan_once"]
        if oracle["outcome"] == "success" and baseline["outcome"] == "failure":
            rows.append({"scenario_id": scenario_id, "closure_rate": oracle["closure_rate"],
                         "start": oracle["start"], "goal": oracle["goal"],
                         "oracle_cost": oracle["cost"], "plan_once_route_travelled": baseline["route"],
                         "plan_once_cost_spent": baseline["cost"], "steps_before_stopping": baseline["steps"]})
    return rows


def write_failures(rows, path):
    """Write every real failure to a file. Pick 5 from here for the Template B failure log."""
    fields = ["scenario_id", "closure_rate", "start", "goal", "oracle_cost",
              "plan_once_route_travelled", "plan_once_cost_spent", "steps_before_stopping"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main(trips_path=os.path.join("results", "trips.csv")):
    trips = read_trips(trips_path)
    failures = failure_rows(trips)
    write_failures(failures, os.path.join("results", "failures.csv"))
    print(f"{len(failures)} real failures written to results/failures.csv")
    table = build_table(trips)
    header, rows = write_tables(table, os.path.join("results", "baseline_table.csv"),
                                os.path.join("results", "baseline_table.md"))
    print(" | ".join(header))
    for r in rows:
        print(" | ".join(str(x) for x in r))


if __name__ == "__main__":
    main()
