import numpy as np
import pandas as pd
from faker import Faker
from datetime import datetime, timedelta

fake = Faker("en_IN")
Faker.seed(42)
np.random.seed(42)

N_SELLERS = 500  # realistic marketplace seller count for this scale of orders

CITIES = [
    ("Mumbai", "Maharashtra", 12), ("Pune", "Maharashtra", 6),
    ("Bengaluru", "Karnataka", 12), ("Chennai", "Tamil Nadu", 8),
    ("Hyderabad", "Telangana", 8), ("Delhi", "Delhi", 12),
    ("Gurugram", "Haryana", 5), ("Noida", "Uttar Pradesh", 5),
    ("Kolkata", "West Bengal", 6), ("Patna", "Bihar", 3),
    ("Ahmedabad", "Gujarat", 5), ("Jaipur", "Rajasthan", 4),
    ("Lucknow", "Uttar Pradesh", 4), ("Bhopal", "Madhya Pradesh", 2),
    ("Guwahati", "Assam", 2), ("Kochi", "Kerala", 4),
    ("Chandigarh", "Punjab", 3), ("Indore", "Madhya Pradesh", 3),
    ("Nagpur", "Maharashtra", 3), ("Surat", "Gujarat", 3),
]

SELLER_SUFFIXES = ["Traders", "Enterprises", "Retail Co", "Wholesale", "Store",
                   "Mart", "Distributors", "Emporium", "Ventures", "Supplies"]

def generate_dim_sellers(n=N_SELLERS):
    cities, states, weights = zip(*CITIES)
    weights = np.array(weights, dtype=float)
    weights /= weights.sum()

    city_idx = np.random.choice(len(cities), size=n, p=weights)
    assigned_cities = np.array(cities)[city_idx]
    assigned_states = np.array(states)[city_idx]

    seller_names = [
        f"{fake.last_name()} {np.random.choice(SELLER_SUFFIXES)}" for _ in range(n)
    ]

    start = datetime(2021, 6, 1)
    end = datetime(2024, 6, 1)
    days_range = (end - start).days
    since_offsets = np.random.randint(0, days_range, size=n)
    seller_since = [start + timedelta(days=int(d)) for d in since_offsets]

    # Seller tier weighted: few Gold (high volume), more Silver, most Bronze
    tiers = np.random.choice(["Gold", "Silver", "Bronze"], size=n, p=[0.1, 0.3, 0.6])

    df = pd.DataFrame({
        "seller_name": seller_names,
        "city": assigned_cities,
        "state": assigned_states,
        "seller_since": [d.strftime("%Y-%m-%d") for d in seller_since],
        "seller_tier": tiers
    })

    return df

if __name__ == "__main__":
    df = generate_dim_sellers()
    output_path = "data/raw/dim_sellers.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df):,} rows -> {output_path}")
    print(df['seller_tier'].value_counts())