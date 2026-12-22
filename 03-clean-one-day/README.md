# Midstone 03 · Clean one day: fixing the problems found in Midstone 02

**Completed:** 24 Nov 2026
**Skills:** Python · Pandas · Data cleaning · Deduplication · Date parsing · Validation

## Problem
In [Midstone 02](../02-prepare-the-data/) I counted the problems in one day of orders. Now the business wanted them
**fixed**, with the numbers before and after, so it could trust every report built on top.

## What I built
A Jupyter notebook that cleans `orders_01.csv` and saves `orders_01_new.csv`, following five rules:

| Rule | What it means | How I did it |
|---|---|---|
| 1. Every order is there once | Keep only the newest copy of a repeated `order_id` | Sort by `order_id`, then `updated_at` newest first; keep the first row of each ID |
| 2. Bad orders are taken out | Remove unknown or empty restaurants and totals below 0 | `total_amount < 0` filter; `isin()` against `restaurants.csv` |
| 3. Everything else stays | An empty `customer_id` is fine, because the order still happened | No other filters |
| 4. Nothing is changed | Cleaning removes rows, it never edits values | Compared every `total_amount` with the raw file |
| 5. One time format | Every `order_ts` written like `2026-03-01 14:07:00` | `pd.to_datetime` with the first format, then `fillna` with the second (`%d/%m/%Y %H:%M`) |

## Key decisions
- **Sort before removing repeats.** The older copy isn't always first in the file, so I sort by `updated_at` (newest first) and only then drop the later rows.
- **Check that `updated_at` has one format first.** I sorted it as text, which only works if every value is written the same way. I confirmed none contain `/` before sorting.
- **Remove repeats first, then bad orders.** This order makes the before/after counts add up cleanly.
- **Parse both time formats explicitly.** I gave pandas each exact format, rather than letting it guess. `01/03` could be read as 3 January instead of 1 March.
- **Validate after every step.** After each removal I re-counted to confirm the problem was gone (0 repeats, 0 negative totals, 0 unknown restaurants, 0 unparsed times).

## Results
All 6 automatic checks passed.

| Step | Rows |
|---|---|
| Rows at start | 5,112 |
| Repeats removed (older copies) | − 42 |
| Bad orders removed: total below 0 | − 8 |
| Bad orders removed: unknown or empty restaurant | − 19 |
| **Rows in the cleaned file** | **5,043** |

- **Check:** 5,112 − 42 − 8 − 19 = 5,043, matching the cleaned file.
- **Totals:** 0 `total_amount` values changed.
- **Orders kept:** all 17 orders with no customer.
- **Times:** 762 times in the other format were converted, and all 5,043 are now written one way.

## What I learned
- `drop_duplicates` (or `~duplicated()`) keeps whichever row comes first, so the sort decides which copy survives.
- `errors="coerce"` turns values that don't match a format into empty times, which `fillna` can then fill from the second format.
- Checking "nothing changed" needs a join back to the raw data on `order_id` + `updated_at`.
- **Next time:**
  - Use `drop_duplicates(subset="order_id", keep="first")` and plain boolean masks instead of `np.where(..., True, False)`, which is simpler to read.
  - Read the files with `dtype=str`, so no value changes on load.

## Files
| File | What it does |
|---|---|
| `CleanOneDay.ipynb` | The notebook with every cleaning step and check |

The dataset and cleaned output belong to Intellea's course data and are not included. To re-run, put the unzipped data folders next to the notebook.