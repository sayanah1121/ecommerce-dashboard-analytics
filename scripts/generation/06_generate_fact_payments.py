import numpy as np
import pandas as pd

np.random.seed(42)

fact_orders = pd.read_csv("data/raw/fact_orders.csv")
N_ORDERS = len(fact_orders)
order_ids = np.arange(1, N_ORDERS + 1)

# Indian payment method distribution - UPI dominant, then cards, wallets, COD
payment_types = np.random.choice(
    ["UPI", "Credit Card", "Debit Card", "Wallet", "COD"],
    size=N_ORDERS,
    p=[0.42, 0.18, 0.15, 0.13, 0.12]
)

# Installments only make sense for credit card, and only on higher-value orders
installments = np.ones(N_ORDERS, dtype=int)
cc_mask = payment_types == "Credit Card"
high_value_mask = fact_orders["order_total"].values > 5000
eligible = cc_mask & high_value_mask
installments[eligible] = np.random.choice([1, 3, 6, 9, 12], size=eligible.sum(), p=[0.4, 0.25, 0.15, 0.1, 0.1])

df = pd.DataFrame({
    "order_id": order_ids,
    "payment_type": payment_types,
    "installments": installments,
    "payment_value": fact_orders["order_total"].values
})

df.to_csv("data/raw/fact_payments.csv", index=False)
print(f"Generated {len(df):,} rows -> data/raw/fact_payments.csv")
print(df["payment_type"].value_counts())