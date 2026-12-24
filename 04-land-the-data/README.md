# Midstone 04 · Land the data in Databricks

**Completed:** 10 Dec 2026
**Skills:** Databricks, Unity Catalog (catalog, schemas, volume), PySpark, Spark SQL, managed tables, Bronze layer

## Problem
The food-delivery team's raw files lived on laptops. They needed one safe, searchable place for 11 days of raw data, kept exactly as it arrived, so later cleaning steps can always go back to the original.

## What I built
1. Created the project's home in Unity Catalog: catalog `fooddelivery`, schemas `landing`, `bronze`, `silver`, `gold`, `ops`, and the volume `fooddelivery.landing.raw`.
2. Uploaded the raw zip to the volume and unzipped it there.
3. Counted the files in every table folder with a recursive `dbutils.fs.ls` function.
4. Loaded 7 Bronze tables (`customers`, `restaurants`, `menu_items`, `riders`, `orders`, `order_items`, `payments`) with no cleaning. The daily tables get a `day` column from their `day=DD` folder names.
5. Answered three business questions in SQL on Bronze: orders and revenue by city, repeat customers, and failed payments by city.

```
days01-11.zip ──upload──> volume  fooddelivery.landing.raw   (raw files)
                               │  spark.read.csv
                               ▼
                          bronze  fooddelivery.bronze.*       (7 tables, as arrived)
```

## Key decisions
- **`IF NOT EXISTS` on every CREATE**, so the setup cell can be rerun safely.
- **Recursive functions to list files**, so `day=DD` subfolders (or any deeper level) are found without hard-coding paths.
- **File-by-file load with the day taken from the path**: the first file of a table overwrites it and the rest append, so rerunning the load doesn't double the rows.
- **No cleaning in Bronze**: duplicates and bad rows are kept on purpose, so there is always an untouched copy to go back to.
- **One folder held back** (`restaurant_updates`) for a later midstone.

## Results
From my own run:

| Check | Result |
|---|---|
| Files per folder | `orders`, `order_items`, `payments`: 11 each; `customers`, `restaurants`, `menu_items`, `riders`, `restaurant_updates`: 1 each |
| Bronze tables created | 7 |
| `bronze.orders` rows vs raw files | 55,275 = 55,275 |
| Orders per day | 4,707 (lowest, day 6) to 5,379 (highest, day 9) |

**Q1 · Orders and revenue by city** (city of the restaurant)

| City | Orders | Revenue |
|---|---|---|
| Bengaluru | 12,057 | 11,858,865 |
| Chennai | 11,862 | 11,057,420 |
| Hyderabad | 10,205 | 9,363,540 |
| Mumbai | 8,761 | 7,462,330 |
| Pune | 6,589 | 6,044,880 |
| Delhi | 5,518 | 5,581,920 |
| *(no city)* | 283 | 262,010 |

**Q4 · Repeat customers:** 15,134 customer IDs with more than one order, out of 18,695 distinct customer IDs.

**Q5 · Failed payments by city:** Chennai 1,170 · Bengaluru 1,147 · Hyderabad 997 · Mumbai 856 · Pune 612 · Delhi 542 · *(no city)* 31.

These numbers are from raw Bronze, so they still include duplicate orders, unknown restaurants (the "no city" rows), orders with no customer, and every order status. That's expected: cleaning comes in Silver.

## What I learned
- Bronze is a safety copy, not a report: the "no city" and empty-customer rows in the results show exactly why a Silver layer is needed.
- In SQL, `COUNT(DISTINCT customer_id)` skips empty values, but `GROUP BY customer_id` keeps them as a `null` group. So the repeat-customer query also has a `null` row (111 orders with no customer). Next time I'd add `WHERE customer_id IS NOT NULL`.
- Reading a whole folder with `spark.read.csv(folder)` lets Spark add the `day` column by itself from the `day=DD` names (partition discovery). That would be a shorter alternative to my file-by-file loop.

## Files
| File | What it does |
|---|---|
| `Midstone4JayKJacob.ipynb` | Databricks notebook: setup, unzip, file counts, Bronze load, checks and the three SQL questions |

The raw dataset and the brief belong to the course provider and aren't included. No workspace address or token is stored here.
