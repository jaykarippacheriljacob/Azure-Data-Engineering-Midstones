# Midstone 02 · Prepare the data: profiling one day of messy order data

**Completed:** 23 Nov 2026
**Skills:** Python · Pandas · Data profiling · Data quality checks

## Problem
The app team warned that the food-delivery company's data has problems, but nobody had counted them.
Before anyone fixes anything, the business wanted to know **how big each problem is**.
My task: load one day of data (7 CSV files) and count the problems, without fixing them yet.

## What I built
A Jupyter notebook that:
1. Unzips the dataset and loads all 7 CSV files with pandas.
2. Counts the rows in each file.
3. Inspects `orders_01` with `info()` to see column types and empty values.
4. Counts five data-quality problems in the orders:

| # | Problem | Why it matters | Method |
|---|---|---|---|
| 1 | Order IDs that repeat | A repeated order counts the same sale twice | `groupby("order_id").count() > 1`, then count the IDs (an ID seen 3 times counts once) |
| 2 | Unknown restaurant | Without a known restaurant, an order can't be given a city | Empty `restaurant_id` + IDs not in `restaurants.csv` (`~isin`) |
| 3 | Total below 0 | A negative total wrongly lowers revenue | `total_amount < 0` (exactly 0 doesn't count) |
| 4 | Time written the other way | Two formats in one column break time calculations | Count `order_ts` values containing `/` (`01/03/2026 14:07` vs `2026-03-01 14:07:00`) |
| 5 | No customer | Worth knowing, though these orders still count | `customer_id.isna()` |

## Key decisions
- **Count the problems before cleaning.** The counts show which reports each problem would break, so fixing can be prioritised.
- **Count repeated IDs, not repeated rows.** Counting rows would roughly double the number.
- **Unknown restaurant = empty OR not in the list.** I checked it two ways: (a) empty IDs plus `~isin` on the non-empty IDs, and (b) `~isin` on the whole column. Both gave 19, because an empty value is never "in" the list, so `~isin` already counts it.
- **Find the second time format by a character only it has** (`/`), after looking at the first rows to spot the pattern.

## Results
All 12 numbers passed the checker.

| File | Rows |
|---|---|
| customers | 20,000 |
| restaurants | 500 |
| menu_items | 8,000 |
| riders | 300 |
| orders_01 | 5,112 |
| order_items_01 | 13,946 |
| payments_01 | 5,367 |

| Problem in orders_01 | Orders |
|---|---|
| Order IDs that repeat | 42 |
| Unknown restaurant | 19 |
| Total below 0 | 8 |
| Time written the other way | 776 |
| No customer | 17 |

The biggest problem is the mixed time format: 776 of 5,112 orders (about 15%) would break any time-based report, such as revenue by hour.

Passed the follow-up interview: 52/100 ("Good").

## What I learned
- `info()` is a quick first look: the non-null counts showed empty `customer_id`, `restaurant_id`, `rider_id` and `delivered_ts` straight away.
- `~isin()` treats an empty value as "not in the list", so it catches both kinds of unknown restaurant at once.
- **Next time:**
  - Read the files with `dtype=str`, so IDs like `0042` keep their leading zeros.
  - Use `str.contains("/")` instead of a Python loop for the time format check.
  - For "what if" questions, say exactly which line of code would change.

## Files
| File | What it does |
|---|---|
| `PrepareTheData.ipynb` | The notebook with all checks and outputs |

The dataset belongs to Intellea and is not included. To re-run, put the unzipped data folders next to the notebook.
