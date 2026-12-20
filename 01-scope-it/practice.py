"""
Midstone 01 · Scope it: practice code for the six answers.

Written after submission (the graded task was a plan only, no code),
with AI assistance, and tested on small sample tables.
File names are assumed; Midstone 02 used the real data.
"""

import pandas as pd

customers = pd.read_csv("customers.csv")
restaurants = pd.read_csv("restaurants.csv")
orders = pd.read_csv("orders.csv")
payments = pd.read_csv("payments.csv")


# Q1 · Orders and revenue per city
# City of an order = city of its restaurant
orders_with_city = orders.merge(restaurants, on="restaurant_id", how="left")

# Orders: all orders, whatever their status
orders_per_city = (
    orders_with_city
    .groupby("city")["order_id"]
    .nunique()
    .reset_index(name="orders")
)

# Revenue: delivered orders only
delivered_with_city = orders_with_city[orders_with_city["status"] == "delivered"]
revenue_per_city = (
    delivered_with_city
    .groupby("city")["total_amount"]
    .sum()
    .reset_index(name="revenue")
)

q1 = (
    orders_per_city
    .merge(revenue_per_city, on="city", how="left")
    .fillna({"revenue": 0})          # a city with no delivered orders
    .sort_values("revenue", ascending=False)
)


# Q2 · Top 5 restaurants by revenue in each city
restaurant_revenue = (
    delivered_with_city
    .groupby(["city", "restaurant_id", "name"])["total_amount"]
    .sum()
    .reset_index(name="revenue")
)
restaurant_revenue = restaurant_revenue.sort_values(
    ["city", "revenue"],
    ascending=[True, False],
)
q2 = restaurant_revenue.groupby("city").head(5)


# Q3 · Average delivery minutes per restaurant (delivered orders only)
delivered = delivered_with_city.copy()
delivered["order_ts"] = pd.to_datetime(delivered["order_ts"])
delivered["delivered_ts"] = pd.to_datetime(delivered["delivered_ts"])

delivery_time = delivered["delivered_ts"] - delivered["order_ts"]
delivered["delivery_minutes"] = delivery_time.dt.total_seconds() / 60

q3 = (
    delivered
    .groupby(["restaurant_id", "name"])["delivery_minutes"]
    .mean()
    .round(1)
    .reset_index(name="avg_delivery_minutes")
)


# Q4 · Customers who order more than once (all statuses)
orders_with_customer = orders.merge(customers, on="customer_id", how="left")

orders_per_customer = (
    orders_with_customer
    .groupby(["customer_id", "full_name"])["order_id"]   # group by ID, show the name
    .nunique()
    .reset_index(name="orders")
)
q4 = (
    orders_per_customer[orders_per_customer["orders"] > 1]
    .sort_values("orders", ascending=False)
)


# Q5 · Failed payments by city
# Payments have no city: payments -> orders -> restaurants
order_restaurant = orders[["order_id", "restaurant_id"]]
restaurant_city = restaurants[["restaurant_id", "city"]]

payments_with_city = (
    payments
    .merge(order_restaurant, on="order_id", how="left")
    .merge(restaurant_city, on="restaurant_id", how="left")
)

failed_payments = payments_with_city[payments_with_city["status"] == "failed"]   # payments.status

q5 = (
    failed_payments
    .groupby("city")
    .size()                          # one row = one try at paying
    .reset_index(name="failed_payments")
    .sort_values("failed_payments", ascending=False)
)


# Q6 · Revenue by hour, and how it builds up over the day
delivered_orders = orders[orders["status"] == "delivered"].copy()
delivered_orders["order_hour"] = pd.to_datetime(delivered_orders["order_ts"]).dt.hour

q6 = (
    delivered_orders
    .groupby("order_hour")["total_amount"]
    .sum()
    .reindex(range(24), fill_value=0)   # show all 24 hours, even empty ones
    .rename_axis("order_hour")
    .reset_index(name="revenue")         # sorted 0 -> 23
)
q6["cumulative_revenue"] = q6["revenue"].cumsum()   # running total


if __name__ == "__main__":
    answers = {"Q1": q1, "Q2": q2, "Q3": q3, "Q4": q4, "Q5": q5, "Q6": q6}
    for name, table in answers.items():
        print(f"\n{name}")
        print(table.to_string(index=False))
