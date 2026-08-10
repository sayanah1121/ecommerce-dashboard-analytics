import numpy as np
import pandas as pd

np.random.seed(42)

fact_orders = pd.read_csv("data/raw/fact_orders.csv")
fact_order_items = pd.read_csv("data/raw/fact_order_items.csv")
dim_products = pd.read_csv("data/raw/dim_products.csv")
dim_date = pd.read_csv("data/raw/dim_date.csv")

fact_orders["order_id"] = np.arange(1, len(fact_orders) + 1)

# Only delivered/returned orders can be reviewed
reviewable = fact_orders[fact_orders["order_status"].isin(["delivered", "returned"])].copy()

# ~60% of reviewable orders actually get reviewed
review_mask = np.random.rand(len(reviewable)) < 0.60
reviewed_orders = reviewable[review_mask].copy()

# Pick one product per order to attach the review to (first item in that order)
first_item_per_order = fact_order_items.drop_duplicates(subset="order_id", keep="first")
reviewed_orders = reviewed_orders.merge(
    first_item_per_order[["order_id", "product_id"]], on="order_id", how="left"
)

# Category-level review bias (some categories run worse naturally)
CATEGORY_BIAS = {
    "Electronics": -0.3, "Fashion": -0.4, "Home & Kitchen": 0.0,
    "Beauty & Personal Care": 0.1, "Books": 0.3, "Sports & Fitness": 0.0,
    "Toys & Baby Products": 0.1, "Grocery": 0.2
}
dim_products_idx = dim_products.copy()
dim_products_idx["product_id"] = np.arange(1, len(dim_products_idx) + 1)
reviewed_orders = reviewed_orders.merge(
    dim_products_idx[["product_id", "category"]], on="product_id", how="left"
)
reviewed_orders["category_bias"] = reviewed_orders["category"].map(CATEGORY_BIAS).fillna(0)

# ---- Core scoring logic ----
# Base score 4.2, minus delay penalty, minus returned penalty, plus category bias, plus noise
base_score = 4.2
delay_penalty = reviewed_orders["delivery_delay_days"] * 0.15
returned_penalty = np.where(reviewed_orders["order_status"] == "returned", 0.8, 0)
noise = np.random.normal(0, 0.5, size=len(reviewed_orders))

raw_score = base_score - delay_penalty - returned_penalty + reviewed_orders["category_bias"] + noise
review_score = np.clip(np.round(raw_score), 1, 5).astype(int)

# Review dates: a few days after delivery date
review_offset = np.random.randint(1, 10, size=len(reviewed_orders))
review_date_ids = (reviewed_orders["delivery_date_id"].fillna(0).astype(float).astype(int))
# Convert date_id back to actual date, add offset, convert back - safer via dim_date lookup
date_lookup = dict(zip(dim_date["date_id"], pd.to_datetime(dim_date["full_date"])))
review_actual_dates = [
    date_lookup.get(d, pd.NaT) + pd.Timedelta(days=int(o))
    if d in date_lookup else pd.NaT
    for d, o in zip(review_date_ids, review_offset)
]
review_date_ids_final = [
    int(d.strftime("%Y%m%d")) if pd.notna(d) else np.nan for d in review_actual_dates
]

# Simple review text templates based on score (keeps it lightweight, avoids needing NLP gen at scale)
TEXT_TEMPLATES = {
    5: ["Excellent product, very happy!", "Great quality and fast delivery.", "Exceeded expectations, highly recommend."],
    4: ["Good product, minor issues.", "Satisfied with the purchase.", "Works well, decent value."],
    3: ["Average, nothing special.", "Okay product but delivery was slow.", "Met basic expectations only."],
    2: ["Disappointed with quality.", "Delivery took too long.", "Not as described, subpar experience."],
    1: ["Very poor quality, do not recommend.", "Terrible delivery delay, product damaged.", "Waste of money."]
}
review_texts = [np.random.choice(TEXT_TEMPLATES[s]) for s in review_score]

df = pd.DataFrame({
    "order_id": reviewed_orders["order_id"].values,
    "product_id": reviewed_orders["product_id"].values,
    "review_score": review_score,
    "review_date_id": review_date_ids_final,
    "review_text": review_texts
})

df.to_csv("data/raw/fact_reviews.csv", index=False)
print(f"Generated {len(df):,} reviews -> data/raw/fact_reviews.csv")
print(df["review_score"].value_counts().sort_index())