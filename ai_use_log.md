# AI Use Log (M2)

| Date | Tool | What It Helped With | How I Checked / Verified It |
| :--- | :--- | :--- | :--- |
| 2026-11-22 | Gemini | Structuring M2 folders, PowerShell commands, `.gitignore`, `pytest.ini`, 4 starter test stubs (`not written yet`), and synthetic data script | Inspected files in PowerShell, ran `python -m pytest` to confirm the 4 starter tests fail with `not written yet`, and verified Git status and push |
| 2026-11-23 | Claude | Reviewed the repo against the handbook, fixed the README command and file encodings, wrote starter module files (TODO stubs) and replaced the 4 failing placeholder tests with real tests | Ran `python -m pytest` on a clone of the repo; team reads every file before committing |

# AI Use Log (M3)

| Date | Tool | What It Helped With | How I Checked / Verified It |
| :--- | :--- | :--- | :--- |
| 2026-12-12 | Claude | Wrote and explained `src/planner.py` (A*) and its tests | Traced A* by hand on a small map, ran `pytest`, read every line |
| 2026-12-14 | Claude | Wrote `src/agent.py` (plan-once baseline and oracle) and its tests | Ran `pytest`; checked the oracle is never costlier than plan-once |
| 2026-12-15 | Claude | Wrote working versions of `generate_map`, `closures`, `scenarios`, `logger`, `run_experiment` and `make_tables` so the baseline could run before the deadline | Ran `pytest` (32 passed); ran the pipeline twice and got identical files; reproduced the table on a second computer |
| 2026-12-16 | Claude | Drafted the M3 report and data sheet from the real run output | Compared every number with `results/baseline_table.csv` and `failures.csv` |
| 2026-12-17 | Claude | Mimi: helped understand the code, explain difficult parts and review the data implementation (`generate_map`, `closures`, `scenarios`) | Mimi reviewed the files with Claude, ran `python -m pytest` (41 passed) and `python -m src.scenarios --check` (frozen file unchanged, no leak) |
| 2026-12-17 | Claude | Gabriel: adapted `logger`, `run_experiment`, `make_tables` and `test_pipeline` to Mimi's scenario format, re-ran the baseline on the frozen test set and rebuilt the M3 report from the new output | Ran `python -m pytest` (45 passed); ran the experiment twice and got identical files; compared every number in the report with `results/baseline_table.csv` and `failures.csv` |
| 2026-12-18 | Claude | Wrote run_replanning, its tests and the third agent in run_experiment | Traced it by hand on the S, A, B, G map; ran pytest (57 passed); re-ran the experiment and got identical files |