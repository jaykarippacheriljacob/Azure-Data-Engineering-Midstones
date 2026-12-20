# Midstone 01 · Scope it: planning the data for six business questions

**Completed:** 20 Nov 2026
**Skills:** Requirements scoping · Data modelling · Joins · Metric definitions · Pandas

## Problem
A food-delivery company runs on gut feeling and spreadsheets. Its Head of Operations asked six questions
she wants answered from the order, payment and delivery files every morning. Before writing any code,
I had to plan which tables and columns each answer needs, and how to calculate it using her definitions.

## What I built
A scoping plan for the six questions (the graded part), with the exact `table.column` picks, joins and method for each. Practice code for the answers came after (`practice.py`, see Files).

| # | Question | Tables | Join path |
|---|---|---|---|
| Q1 | Orders and revenue per city | orders, restaurants | orders → restaurants on `restaurant_id` |
| Q2 | Top 5 restaurants by revenue in each city | orders, restaurants | orders → restaurants |
| Q3 | Average delivery minutes per restaurant | orders, restaurants | orders → restaurants |
| Q4 | Customers who order more than once | orders, customers | orders → customers on `customer_id` |
| Q5 | Failed payments by city | payments, orders, restaurants | payments → orders → restaurants |
| Q6 | Revenue by hour, with a running total | orders | none |

Plus two scope notes:
- **Out of scope:** live automation. The plan runs on the existing files and can be re-run each morning.
- **Data can't answer yet:** *why* things happen. There's no reason column for cancellations or failed payments, and no traffic, distance or kitchen-time data to explain slow hours.

## Key decisions
- **City comes from the restaurant, not the customer or rider**, because the business defines an order's city as its restaurant's city. So Q1, Q2 and Q5 always use `restaurants.city`.
- **Revenue and delivery minutes use delivered orders only; order counts use all orders.** Same column (`status`), different filter per metric.
- **Group by IDs, show names.** Two customers or restaurants can share a name, so I group by `customer_id` or `restaurant_id` and only display the name.
- **Q5 needs two joins**, because payments have no city: payments → orders → restaurants. It filters on `payments.status`, not `orders.status`.
- **"Builds up over the day" means a running total**, sorted by hour 0 → 23, not by revenue.
- **Only the columns each answer needs.** Extra tables were left out on purpose.

## Results
- Column picks accepted by the checker for all six questions. Q4 needed a second try: my first pick left out `orders.order_id`, which is needed to count each customer's orders.
- Passed the follow-up interview: 65/100 ("Good").

## What I learned
- The same word (`city`, `status`) can live in several tables. The business definition decides which one is right.
- Next time, when explaining a choice, I'll name the exact column and the metric it builds, e.g. "`total_amount` of delivered orders gives revenue".

## Files
| File | What it does |
|---|---|
| `README.md` | This plan |
| `practice.py` | Pandas code for the six answers. Written after submission(the graded task was a plan only) and tested on small sample tables |
