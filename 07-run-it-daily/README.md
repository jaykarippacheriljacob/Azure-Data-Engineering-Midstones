# Midstone 07 · Run it daily: jobs, backfill and schedule

**Completed:** 18 Dec 2026
**Skills:** Lakeflow Jobs (Databricks Workflows), notebook parameters, task values, if/else and for-each tasks, Delta `replaceWhere`, run logging, schedules, handling schema changes

## Problem
Until now the notebooks were run by hand. The business wanted fresh numbers every morning without anyone pressing a button. It also needed any single day to be safe to rerun when something breaks at night, without counting anything twice. Day 12 was broken on purpose: the app team renamed `total_amount` to `order_total`.

## What I built
```
fooddelivery_daily   (one run_date per run)

  ingest ──> has_rows  (row_count > 0 ?)
                 │ True  ──> silver ──> gold
                 │ False ──> no_data  (log it and stop)

fooddelivery_backfill   (for-each over 2026-03-08 … 2026-03-14, concurrency 1)
  └── runs fooddelivery_daily with run_date = {{input}}
```

1. **Three notebooks that each process one day**, given the parameter `run_date`:
   - **ingest**: loads that day's orders, order items and payments into Bronze. It renames `order_total` back to `total_amount` if the column appears, then passes the day's order count on as the task value `row_count`.
   - **silver**: reuses the cleaning functions from Midstone 05 (cast, keep latest, add city, quarantine, child rows checked against their parent order) for that day only.
   - **gold**: rebuilds `daily_city_summary` for that date.
2. **Rerun-safe writes**: every table write uses Delta `replaceWhere` on the day, so a rerun replaces that day's rows instead of adding to them.
3. **Daily job `fooddelivery_daily`**: `ingest` → if/else `has_rows` → `silver` → `gold`. The false branch runs a `no_data` notebook that logs the day and stops.
4. **Backfill job `fooddelivery_backfill`**: a for-each task runs the daily job for 8 to 14 March, one day at a time.
5. **Run log**: every task writes a row to `fooddelivery.ops.run_log` (run_date, step, status, rows) through the course's `log_run()` helper.
6. **Schedule**: daily at 02:00 (Asia/Kolkata). I let it run once from the schedule, then paused it because Free Edition has a daily compute limit.

![Daily job run: ingest, has_rows, then silver on the True branch, with no_data skipped](screenshots/daily_job_run.png)

## Key decisions
- **`replaceWhere` instead of plain overwrite**: only the day being processed is replaced, so reruns and backfills never double or wipe other days.
- **Handle the rename in code**: `ingest` checks for `order_total` and renames it back, so day 12 runs like any other day and silver keeps one column name.
- **Exit cleanly when a day has no files**: `ingest` checks the folder in try/except, sets `row_count = 0` and exits, so the job takes the `no_data` branch instead of failing.
- **`row_count` counts only that day's rows**, and the same number goes to the task value and the run log.
- **Concurrency 1 in the backfill**, so days run in order and don't compete for the same tables.

## Results
These are the numbers from my own run.

| run_date | ingest (orders read) | silver (good orders) | gold (city rows) | Status |
|---|---|---|---|---|
| 2026-03-08 | 4,999 | 4,908 | 6 | success |
| 2026-03-09 | 5,379 | 5,289 | 6 | success |
| 2026-03-10 | 4,767 | 4,686 | 6 | success |
| 2026-03-11 | 4,940 | 4,855 | 6 | success |
| 2026-03-12 | 5,213 | 5,126 | 6 | success |
| 2026-03-13 | 4,691 | 4,619 | 6 | success |
| 2026-03-14 | 5,368 | 5,277 | 6 | success |

Silver is slightly lower than ingest every day because duplicates are removed and bad rows go to quarantine.

| Check | Result |
|---|---|
| `daily_city_summary` | 14 dates × 6 cities |
| `silver.orders` | days 1–11 total 54,367 (same as Midstone 05); days 8–14 match the run log |
| Day 12 (renamed column) | 5,126 orders in silver, all with `total_amount` |
| Rerun safety | day 8 ran three times (two tests and the backfill) with the same numbers each time |
| Run log, days 8–14 | ingest, silver and gold all `success` |
| Backfill | all 7 days succeeded in 15 min 53 s |

## Lessons from things that went wrong
- **A plain `mode("overwrite")` replaced the whole Bronze table with one day.** Delta time travel couldn't restore it, because the old files were older than the 7-day retention, so I rebuilt Bronze from the raw files. Since then, every one-day write uses `replaceWhere`.
- **`ingest` first logged the whole table's count (55,275) instead of the day's.** I fixed it by filtering on the day before counting.
- **A date with no files made `ingest` fail** with "path does not exist". I fixed it with the folder check and a clean exit.
- **Day 14 took over 6 minutes**, but only because it waited for Free Edition serverless compute. The queries themselves took seconds.

## Files
| File | What it does |
|---|---|
| `Midstone7JayKJacob-unzip.ipynb` | Unzips the new raw days into the landing volume (asks before overwriting) |
| `Midstone7JayKJacob-ingest.ipynb` | Task `ingest`: one day into Bronze, rename fix, `row_count`, run log |
| `Midstone7JayKJacob-silver.ipynb` | Task `silver`: one day cleaned into Silver with quarantine |
| `Midstone7JayKJacob-gold.ipynb` | Task `gold`: `daily_city_summary` for one date |
| `Midstone7JayKJacob-no_data.ipynb` | False branch: logs `no_data` for the date |
| `screenshots/daily_job_run.png` | A successful daily job run |

The raw dataset, the brief and the course's `helpers.py` belong to the course provider and aren't included. No workspace address, token or account email is stored here.
