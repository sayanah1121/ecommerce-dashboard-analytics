import numpy as np
import pandas as pd
from faker import Faker
import uuid
from datetime import datetime, timedelta

fake = Faker("en_IN")
Faker.seed(42)
np.random.seed(42)

N_CUSTOMERS = 300_000  # adjust between 200K-500K as needed

# City list matching dim_geography (city, state, weight - metros get higher weight)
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

def generate_dim_customers(n=N_CUSTOMERS):
    cities, states, weights = zip(*CITIES)
    weights = np.array(weights, dtype=float)
    weights /= weights.sum()

    city_idx = np.random.choice(len(cities), size=n, p=weights)
    assigned_cities = np.array(cities)[city_idx]
    assigned_states = np.array(states)[city_idx]

    # Signup dates spread across 2022-2024, weighted slightly toward earlier years
    # (so customers exist before their later orders — important for realistic order generation)
    start = datetime(2022, 1, 1)
    end = datetime(2024, 10, 1)  # leave room for orders after signup
    days_range = (end - start).days
    signup_offsets = np.random.exponential(scale=days_range/3, size=n).astype(int)
    signup_offsets = np.clip(signup_offsets, 0, days_range)
    signup_dates = [start + timedelta(days=int(d)) for d in signup_offsets]

    # Bulk generate names/emails - this is the slowest part at scale
    print("Generating names/emails (this may take a few minutes for large N)...")
    names = [fake.name() for _ in range(n)]
    emails = [f"{name.lower().replace(' ', '.')}{np.random.randint(1,999)}@{fake.free_email_domain()}"
              for name in names]

    zip_codes = [f"{np.random.randint(100000, 999999)}" for _ in range(n)]

    df = pd.DataFrame({
        "customer_unique_id": [str(uuid.uuid4()) for _ in range(n)],
        "customer_name": names,
        "email": emails,
        "city": assigned_cities,
        "state": assigned_states,
        "zip_code": zip_codes,
        "signup_date": [d.strftime("%Y-%m-%d") for d in signup_dates],
        "customer_segment": [None] * n  # populated later via RFM analysis
    })

    return df

if __name__ == "__main__":
    df = generate_dim_customers()
    output_path = "data/raw/dim_customers.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df):,} rows -> {output_path}")
    print(df.head())
    print(f"\nCity distribution:\n{df['city'].value_counts().head()}")