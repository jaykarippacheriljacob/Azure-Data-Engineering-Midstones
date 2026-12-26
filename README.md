# Data Engineering Midstones

10 pipeline projects I built during a full-time Azure Data Engineering programme at Intellea (Oct 2026 – present).
Each midstone is a small end-to-end task with its own folder and README.

**Stack:** Python · Pandas · SQL · PySpark · Databricks · Unity Catalog · Delta Lake · Structured Streaming · Auto Loader · Airflow · Azure Data Factory

## Midstones

| # | Topic | Key skills | Completed |
|---|---|---|---|
| 01 | [Scope it: data plan for six business questions](01-scope-it/) | Requirements scoping, joins, metric definitions | 20 Nov 2026 |
| 02 | [Prepare the data: profiling messy order data](02-prepare-the-data/) | Pandas, data profiling, data quality checks | 23 Nov 2026 |
| 03 | [Clean one day: deduplicate, filter and fix formats](03-clean-one-day/) | Pandas, data cleaning, date parsing, validation | 24 Nov 2026 |
| 04 | [Land the data: Unity Catalog setup and 7 Bronze tables](04-land-the-data/) | Databricks, Unity Catalog, volumes, PySpark, Spark SQL | 10 Dec 2026 |
| 05 | [Apply the rules: Silver with quarantine and the first Gold table](05-apply-the-rules/) | PySpark, window functions, semi/anti joins, data quality, Silver and Gold layers | 13 Dec 2026 |
| 06 | [Model the data: star schema with SCD type 1 and type 2 dimensions](06-model-the-data/) | Dimensional modelling, SCD type 1 and 2, Delta MERGE, time travel, views | 18 Dec 2026 |
| 07 | [Run it daily: parameterised notebooks, Lakeflow jobs, backfill and schedule](07-run-it-daily/) | Lakeflow Jobs, task values, if/else and for-each tasks, replaceWhere, run logging | 18 Dec 2026 |
| 08 | _topic_ | _skills_ | ⏳ Upcoming |
| 09 | _topic_ | _skills_ | ⏳ Upcoming |
| 10 | _topic_ | _skills_ | ⏳ Upcoming |

## Folder layout

```
NN-topic/
├── README.md        problem, approach, decisions, results
├── code             notebooks or .py files
└── screenshots/     optional
```

## Notes

- Midstone briefs and datasets belong to Intellea and are not included. Each folder holds my own code and write-up.
- Graded work is my own; the course assistant gives hints only. Practice files written with AI help say so at the top.
- No credentials or tokens are stored in this repo.

## Next

Portfolio projects that combine these skills into end-to-end pipelines on public data. Coming after the programme.