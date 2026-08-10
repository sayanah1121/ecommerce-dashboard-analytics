import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from dotenv import load_dotenv
import os

load_dotenv()

DB_USER = os.getenv("MYSQL_USER")
DB_PASS = os.getenv("MYSQL_PASSWORD")
DB_HOST = os.getenv("MYSQL_HOST")
DB_PORT = os.getenv("MYSQL_PORT")
DB_NAME = os.getenv("MYSQL_DATABASE")

# Debug check - remove after confirming values load correctly
print(f"User: {DB_USER}, Host: {DB_HOST}, Port: {DB_PORT}, DB: {DB_NAME}")
print(f"Password loaded: {'Yes' if DB_PASS else 'NO - CHECK .env FILE'}")

connection_url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASS,
    host=DB_HOST,
    port=int(DB_PORT) if DB_PORT else 3306,
    database=DB_NAME,
)

engine = create_engine(connection_url)

print("Fetching order data for RFM calculation...")
query = """
SELECT 
    o.customer_id,
    d.full_date AS order_date,
    o.order_total
FROM fact_orders o
JOIN dim_date d ON o.order_date_id = d.date_id
WHERE o.order_status IN ('delivered', 'returned')
"""
df = pd.read_sql(query, engine)
df["order_date"] = pd.to_datetime(df["order_date"])

# ---- Reference date: last order date in dataset + 1 day ----
snapshot_date = df["order_date"].max() + pd.Timedelta(days=1)
print(f"Snapshot date for recency calculation: {snapshot_date.date()}")

# ---- Aggregate RFM per customer ----
print("Aggregating RFM metrics...")
rfm = df.groupby("customer_id").agg(
    recency_days=("order_date", lambda x: (snapshot_date - x.max()).days),
    frequency=("order_date", "count"),
    monetary=("order_total", "sum")
).reset_index()

# ---- Quintile scoring (1-5, 5 = best) ----
# Recency: lower days = better = higher score (so we reverse the quantile direction)
rfm["r_score"] = pd.qcut(rfm["recency_days"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["m_score"] = pd.qcut(rfm["monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)

rfm["rfm_score"] = rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)

# ---- Segment mapping based on R/F/M score combinations ----
def segment_customer(row):
    r, f, m = row["r_score"], row["f_score"], row["m_score"]
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    elif r >= 3 and f >= 3 and m >= 3:
        return "Loyal Customers"
    elif r >= 4 and f <= 2:
        return "New Customers"
    elif r <= 2 and f >= 4 and m >= 4:
        return "At Risk"
    elif r <= 2 and f <= 2 and m <= 2:
        return "Lost"
    elif r >= 3 and f <= 2 and m <= 2:
        return "Promising"
    else:
        return "Needs Attention"

print("Assigning segments...")
rfm["customer_segment"] = rfm.apply(segment_customer, axis=1)

print(rfm["customer_segment"].value_counts())

# ---- Write back to MySQL: update dim_customers.customer_segment ----
print("Writing RFM results to staging table...")
rfm[["customer_id", "recency_days", "frequency", "monetary", "rfm_score", "customer_segment"]].to_csv(
    "data/raw/customer_rfm.csv", index=False, lineterminator="\n"
)
print("Saved to data/raw/customer_rfm.csv")