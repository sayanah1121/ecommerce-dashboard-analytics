import numpy as np
import pandas as pd

np.random.seed(42)

N_ORDERS = 3_000_000
N_CUSTOMERS = 300_000
N_SELLERS = 500

# ---- Load reference data ----
dim_date = pd.read_csv("data/raw/dim_date.csv")
dim_customers = pd.read_csv("data/raw/dim_customers.csv")
dim_products = pd.read_csv("data/raw/dim_products.csv")

# City -> delivery baseline (must match dim_geography SQL seed exactly)
CITY_BASELINE = {
    "Mumbai": 2.5, "Pune": 3.0, "Bengaluru": 2.5, "Chennai": 3.0, "Hyderabad": 2.8,
    "Delhi": 2.2, "Gurugram": 2.5, "Noida": 2.8, "Kolkata": 3.5, "Patna": 4.5,
    "Ahmedabad": 3.2, "Jaipur": 3.8, "Lucknow": 4.0, "Bhopal": 4.2, "Guwahati": 5.5,
    "Kochi": 3.5, "Chandigarh": 3.0, "Indore": 4.0, "Nagpur": 3.8, "Surat": 3.5
}

# customer_id assumed 1-indexed matching dim_customers row order (auto_increment PK)
dim_customers["customer_id"] = np.arange(1, len(dim_customers) + 1)
dim_customers["delivery_baseline"] = dim_customers["city"].map(CITY_BASELINE)

# ---- Step 1: Pareto customer propensity ----
propensity = np.random.lognormal(mean=0, sigma=1.2, size=N_CUSTOMERS)
propensity_prob = propensity / propensity.sum()
customer_ids_pool = dim_customers["customer_id"].values

print("Assigning orders to customers...")
assigned_customer_idx = np.random.choice(len(customer_ids_pool), size=N_ORDERS, p=propensity_prob)
assigned_customers = customer_ids_pool[assigned_customer_idx]
assigned_baselines = dim_customers["delivery_baseline"].values[assigned_customer_idx]

# ---- Step 2: Order dates, weighted toward festive season ----
date_ids = dim_date["date_id"].values
is_festive = dim_date["is_festive_season"].values
full_dates = pd.to_datetime(dim_date["full_date"].values)
date_weights = np.where(is_festive == 1, 4.0, 1.0)
date_weights = date_weights / date_weights.sum()

print("Assigning order dates...")
order_date_idx = np.random.choice(len(date_ids), size=N_ORDERS, p=date_weights)
order_date_ids = date_ids[order_date_idx]
order_dates = full_dates[order_date_idx]
order_is_festive = is_festive[order_date_idx]

# ---- Step 3: Order status ----
statuses = np.random.choice(
    ["delivered", "cancelled", "returned", "shipped"],
    size=N_ORDERS, p=[0.85, 0.08, 0.05, 0.02]
)

# ---- Step 4: Delivery delay - now driven by REAL customer geography baseline ----
print("Generating geography-linked delivery delays...")
noise = np.random.gamma(shape=2.0, scale=0.6, size=N_ORDERS)
festive_penalty = np.where(order_is_festive == 1, np.random.gamma(1.5, 1.0, size=N_ORDERS), 0)
delivery_delay_days = np.round(assigned_baselines + noise + festive_penalty - 2.5).astype(int)
delivery_delay_days = np.clip(delivery_delay_days, 0, None)
delivery_delay_days = np.where(statuses == "cancelled", 0, delivery_delay_days)

expected_transit = 3
delivery_dates = order_dates + pd.to_timedelta(expected_transit + delivery_delay_days, unit="D")
delivery_date_ids = delivery_dates.strftime("%Y%m%d").astype(float)
delivery_date_ids = np.where(statuses == "cancelled", np.nan, delivery_date_ids)

# order_id assumed 1-indexed matching insert order (needed for order_items FK linkage)
order_ids = np.arange(1, N_ORDERS + 1)

# ---- Step 5: Generate order_items (1-4 items per order, weighted toward 1-2) ----
print("Generating order items...")
item_counts = np.random.choice([1, 2, 3, 4], size=N_ORDERS, p=[0.55, 0.28, 0.12, 0.05])
total_items = item_counts.sum()

item_order_ids = np.repeat(order_ids, item_counts)

product_pool = dim_products["product_id"].values if "product_id" in dim_products.columns else np.arange(1, len(dim_products) + 1)
price_pool = dim_products["unit_price"].values

item_product_idx = np.random.randint(0, len(product_pool), size=total_items)
item_product_ids = product_pool[item_product_idx]
item_unit_prices = price_pool[item_product_idx]
item_seller_ids = np.random.randint(1, N_SELLERS + 1, size=total_items)
item_quantities = np.random.choice([1, 2, 3], size=total_items, p=[0.7, 0.22, 0.08])
item_totals = np.round(item_unit_prices * item_quantities, 2)

order_items_df = pd.DataFrame({
    "order_id": item_order_ids,
    "product_id": item_product_ids,
    "seller_id": item_seller_ids,
    "quantity": item_quantities,
    "unit_price": item_unit_prices,
    "item_total": item_totals
})

# ---- Step 6: Derive real order_total from items ----
print("Aggregating order totals from items...")
order_totals = order_items_df.groupby("order_id")["item_total"].sum().reindex(order_ids, fill_value=0).values

orders_df = pd.DataFrame({
    "customer_id": assigned_customers,
    "order_date_id": order_date_ids,
    "delivery_date_id": delivery_date_ids,
    "order_status": statuses,
    "order_total": np.round(order_totals, 2),
    "delivery_delay_days": delivery_delay_days
})

orders_df.to_csv("data/raw/fact_orders.csv", index=False)
order_items_df.to_csv("data/raw/fact_order_items.csv", index=False)

print(f"Orders generated: {len(orders_df):,}")
print(f"Order items generated: {len(order_items_df):,}")
print(orders_df["order_status"].value_counts())
print(f"Avg delivery delay: {orders_df['delivery_delay_days'].mean():.2f} days")
print(f"Avg order total: ₹{orders_df['order_total'].mean():.2f}")