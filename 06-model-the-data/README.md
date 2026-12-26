# Midstone 06 · Model the data: star schema with history

**Completed:** 18 Dec 2026
**Skills:** Dimensional modelling (fact and dimension tables), SCD type 1, SCD type 2, surrogate keys, Delta Lake MERGE, point-in-time joins, Delta time travel, views

## Problem
On day 10, three restaurants moved up a tier. The business wanted to know two things:
- did the tier change affect what those restaurants earn?
- when looking at revenue by tier, is each order counted under the tier the restaurant had **on the day of the order**, not the tier it has today?

A plain join to the current restaurant table can't answer this. After day 10 it would count every old order under the new tier. So the data needed a model that remembers history.

## What I built
```
gold.dim_customer  (SCD type 1)        gold.dim_restaurant  (SCD type 2)
one row per customer                   one row per restaurant VERSION
              \                        restaurant_sk, valid_from, valid_to, is_current
               \                               /
                gold.fact_orders --------------
                one row per silver order, pointing at the restaurant
                version that was valid on the order date
                        │
                        ▼
                gold.revenue_by_tier  ──>  view gold.v_revenue_by_tier
```

1. **`gold.dim_customer` (SCD type 1)**: loaded with a Delta `MERGE` from `bronze.customers`. A changed value overwrites the old one, and a new customer is inserted. Before merging, I checked there were no duplicate `customer_id`s.
2. **`gold.dim_restaurant` (SCD type 2)**:
   1. Compared Bronze with the day 10 file **before** any merge to find the restaurants whose tier changed. I collected their IDs into a list.
   2. First load: every restaurant gets a surrogate key `restaurant_sk`, `valid_from = 2026-03-01`, `valid_to = null` and `is_current = true`.
   3. `MERGE` closes the old row of each changed restaurant: `valid_to = 2026-03-10` and `is_current = false`.
   4. Appended the new version with `valid_from = 2026-03-10` and the next `restaurant_sk`, taken from `max(restaurant_sk)` rather than a count so a gap can't cause duplicate keys.
3. **`gold.fact_orders`**: one row per Silver order, joined to the restaurant version valid on its date: `order_date >= valid_from AND (valid_to IS NULL OR order_date < valid_to)`. I used a left join so no order can be lost, then checked that no order has a null `restaurant_sk`.
4. **`gold.revenue_by_tier`**: `fact_orders` joined to `dim_restaurant` on `restaurant_sk`. Each order is labelled `before day 10` or `from day 10`, with order counts and delivered revenue per tier and period.
5. **`gold.v_revenue_by_tier`**: a view for analysts, so the table underneath can be rebuilt without breaking their queries.
6. **Time travel**: used `DESCRIBE HISTORY` and `VERSION AS OF` to read `dim_restaurant` as it was before and after the MERGE.

## Key decisions
- **Find the changes before the MERGE**: once the old row is closed, the current tier is already the new one, so the comparison has to happen first.
- **Old `valid_to` = new `valid_from`** (both 2026-03-10), so versions never overlap or leave a gap. The join uses `>=` on `valid_from` and `<` on `valid_to`, so each order matches exactly one version.
- **Surrogate key per version**: `restaurant_sk` lets an order point at one exact version, while `restaurant_id` stays the business key.
- **SCD type 1 for customers, type 2 for restaurants**: customer history wasn't needed for the question, but restaurant tier history was.
- **Revenue counts delivered orders only**, the same rule as the Gold table in Midstone 05.

## Results
These are the numbers from my own run.

| Check | Result |
|---|---|
| `dim_customer` | 20,000 rows, no duplicate `customer_id` |
| Restaurants whose tier changed on day 10 | 3 (R0283, R0302, R0305): all basic → plus |
| `dim_restaurant` | 503 rows = 500 restaurants + 3 new versions |
| `fact_orders` | 54,367 rows = one per Silver order |
| Orders with no restaurant version | 0 |
| Orders pointing at the new versions | all dated 2026-03-10 or later |

**Revenue by tier** (delivered revenue, each order under the tier it had that day):

| Tier | Period | Orders | Revenue |
|---|---|---|---|
| basic | before day 10 | 21,626 | 13,553,735 |
| basic | from day 10 | 4,619 | 2,849,545 |
| plus | before day 10 | 16,252 | 15,490,890 |
| plus | from day 10 | 3,500 | 3,371,740 |
| premium | before day 10 | 6,948 | 9,468,695 |
| premium | from day 10 | 1,422 | 2,016,935 |

**The three upgraded restaurants** (delivered orders only):

| Restaurant | Before day 10 (basic) | From day 10 (plus) |
|---|---|---|
| R0283 | 88 orders over 9 days, 6,179 per day | 12 orders over 2 days, 2,893 per day |
| R0302 | 78 orders over 9 days, 5,819 per day | 16 orders over 2 days, 5,665 per day |
| R0305 | 90 orders over 9 days, 6,824 per day | 22 orders over 2 days, 8,163 per day |

**Answer:** the results are mixed: revenue per day went down for R0283, stayed about the same for R0302 and went up for R0305. With only 2 days of data after the change, it's too early to say the tier change moved revenue. More days are needed before drawing a conclusion.

## What I learned
- SCD type 2 is really about the **join**: storing versions is only half of it. The fact table has to match each event to the version valid on its date.
- The order of steps matters: find the changes, close the old rows, then add the new ones. If you do it the other way round, the history is lost.
- Delta time travel is a free safety net: `DESCRIBE HISTORY` shows every write, and `VERSION AS OF` lets you check what a table looked like before a change.
- A small sample can mislead: 2 days after a change isn't enough to judge its effect.

## Files
| File | What it does |
|---|---|
| `Midstone6JayKJacob.ipynb` | Databricks notebook: dimensions (SCD 1 and 2), fact table, revenue by tier, view, time travel and the answer |

The raw dataset and the brief belong to the course provider and aren't included. No workspace address or token is stored here, and the account email in the history output is masked.
