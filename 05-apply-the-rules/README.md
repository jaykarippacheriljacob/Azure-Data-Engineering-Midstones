# Midstone 05 · Apply the rules: Silver and the first Gold table

**Completed:** 13 Dec 2026
**Skills:** PySpark, data types and casting, window functions, left semi / left anti joins, data quality, quarantine tables, Silver and Gold layers, rerunnable pipelines

## Problem
Bronze (from Midstone 04) holds every row exactly as it arrived, mistakes included: repeated orders, two date formats, unknown restaurants and negative totals. The business needed numbers it could trust. So the task was to clean Bronze into Silver, set bad rows aside with a reason (never just delete them), and build a daily summary per city in Gold.

## What I built
```
bronze (raw) ──clean──> silver (trusted) ──summarise──> gold.daily_city_summary
                  │
                  └──> quarantine tables (bad rows + reason)
```

1. **Reusable functions** for every cleaning step (`cast_orders`, `keep_latest`, `add_city`, `split_bad_orders`, `split_by_parent`, `add_order_columns`, `build_daily_city_summary`, `save`). Later midstones reuse them.
2. **`silver.orders`**:
   - casts every column to the right type;
   - reads `order_ts` in both formats (`yyyy-MM-dd HH:mm:ss` and `dd/MM/yyyy HH:mm`);
   - keeps the newest copy of each `order_id` by `updated_at`, using a `row_number()` window;
   - adds `city` from `restaurants`;
   - keeps the `day` column.
3. **`silver.orders_quarantine`**: orders with an unknown restaurant (`unknown_restaurant`) or a total below 0 (`negative_total`).
4. **`silver.order_items` and `silver.payments`**: a left semi join keeps rows whose order made it into `silver.orders`. A left anti join sends the rest to `*_quarantine` with reason `parent_rejected`.
5. **New columns**: `delivery_minutes`, `late_minutes`, `is_late`, `order_hour`, `value_band` and `order_date`.
6. **`gold.daily_city_summary`**: one row per `order_date` and `city`, with:
   - `orders`: all statuses;
   - `delivered_orders`;
   - `revenue`: delivered orders only;
   - `avg_delivery_minutes`: delivered orders only, 2 decimals;
   - `late_share`: late delivered ÷ delivered, 4 decimals.
7. **Reconciliation and rebuild test**: proved no row was lost, then dropped Silver and Gold and ran everything again.

## Key decisions
- **Overwrite only, with `overwriteSchema`**: a rerun replaces the tables instead of adding rows, so the same input always gives the same numbers.
- **Quarantine instead of delete**: every removed row is kept with a reason, so the counts always add up and bad data can be traced.
- **`try_to_timestamp` + `coalesce`** to read two date formats in one column without failing on the other format.
- **`row_number()` over `updated_at desc`** to keep exactly one copy of each order (not `dropDuplicates`, which keeps a random copy).
- **Child tables checked against Silver, not Bronze**: an item or payment for a quarantined order would make totals wrong, so it is quarantined as `parent_rejected`.
- **Delivered-only metrics in Gold**: revenue and delivery time only count delivered orders, while `orders` counts all statuses.
- **A `REBUILD` flag (default `False`)** guards the DROP cell, so a normal "Run all" never deletes tables by accident.

## Results
These are the numbers from my own run.

| Check | Result |
|---|---|
| Repeats removed from orders | 525 (55,275 → 54,750) |
| Orders quarantined | 383 (283 `unknown_restaurant`, 100 `negative_total`) |
| `silver.orders` | 54,367 rows, 0 repeated `order_id` |
| `order_items` good / quarantine | 149,971 / 1,089 |
| `payments` good / quarantine | 57,490 / 407 |
| `gold.daily_city_summary` | 66 rows (11 dates × 6 cities) |

**Nothing lost:**

| Table | Bronze | = Silver + Quarantine (+ repeats) |
|---|---|---|
| orders | 55,275 | 54,367 + 383 + 525 ✅ |
| order_items | 151,060 | 149,971 + 1,089 ✅ |
| payments | 57,897 | 57,490 + 407 ✅ |

**Rebuild test:** after dropping all Silver and Gold tables and running everything again, the same numbers came out.

## What I learned
- A quarantine table makes data quality visible: the counts prove the pipeline didn't quietly lose rows.
- Semi and anti joins are the cleanest way to split child rows by "does the parent exist?". There are no duplicate columns and no extra filters.
- Writing each step as a function makes the notebook short to read and easy to reuse in later midstones.
- "Rerunnable" has to be tested: dropping the tables and running everything again is the only real proof.

## Files
| File | What it does |
|---|---|
| `Midstone5JayKJacob.ipynb` | Databricks notebook: functions, Silver and quarantine tables, Gold summary, reconciliation, rebuild test |

The raw dataset and the brief belong to the course provider and aren't included. No workspace address or token is stored here.
