"""One log line per trip, written to a CSV file.

Owner: Emmanuel. Working version so the baseline can run. Read it, change it, own it.
Nothing personal is ever logged (there is none in this project).
"""
import csv
import os

FIELDS = ["scenario_id", "agent", "closure_rate", "start", "goal", "outcome",
          "cost", "steps", "nodes_expanded", "replans", "route"]


def start_log(path):
    """Create the log file with a header row (replaces an old file)."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(FIELDS)


def log_trip(path, scenario_id, agent_name, result, extra=None):
    """Append one row. extra can hold closure_rate, start and goal."""
    extra = extra or {}
    row = [scenario_id, agent_name, extra.get("closure_rate", ""), extra.get("start", ""), extra.get("goal", ""),
           result["outcome"], "" if result["cost"] is None else round(result["cost"], 6),
           max(len(result["route"]) - 1, 0), result["nodes_expanded"], result["replans"],
           ">".join(result["route"])]
    with open(path, "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(row)
