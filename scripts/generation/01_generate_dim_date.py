import pandas as pd
import numpy as np

START_DATE = "2022-01-01"
END_DATE = "2024-12-31"

# Indian festive/sale season windows (major e-commerce sale periods)
FESTIVE_WINDOWS = [
    # (start, end) - Republic Day sale
    ("2022-01-20", "2022-01-26"), ("2023-01-20", "2023-01-26"), ("2024-01-20", "2024-01-26"),
    # Summer sale (April-May)
    ("2022-04-15", "2022-04-25"), ("2023-04-15", "2023-04-25"), ("2024-04-15", "2024-04-25"),
    # Independence Day sale
    ("2022-08-10", "2022-08-18"), ("2023-08-10", "2023-08-18"), ("2024-08-10", "2024-08-18"),
    # Big Billion Days / Great Indian Festival (Sept-Oct, pre-Diwali)
    ("2022-09-23", "2022-10-05"), ("2023-09-23", "2023-10-05"), ("2024-09-23", "2024-10-05"),
    # Diwali sale
    ("2022-10-20", "2022-10-27"), ("2023-11-08", "2023-11-15"), ("2024-10-28", "2024-11-04"),
    # Year-end sale (Dec 25 - Jan 1)
    ("2022-12-25", "2023-01-01"), ("2023-12-25", "2023-12-31"), ("2024-12-25", "2024-12-31"),
]

def is_festive(date):
    for start, end in FESTIVE_WINDOWS:
        if pd.Timestamp(start) <= date <= pd.Timestamp(end):
            return True
    return False

def generate_dim_date():
    dates = pd.date_range(start=START_DATE, end=END_DATE, freq="D")
    
    df = pd.DataFrame({"full_date": dates})
    df["date_id"] = df["full_date"].dt.strftime("%Y%m%d").astype(int)
    df["day"] = df["full_date"].dt.day
    df["month"] = df["full_date"].dt.month
    df["month_name"] = df["full_date"].dt.strftime("%B")
    df["quarter"] = df["full_date"].dt.quarter
    df["year"] = df["full_date"].dt.year
    df["day_of_week"] = df["full_date"].dt.strftime("%A")
    df["is_weekend"] = df["full_date"].dt.dayofweek.isin([5, 6])
    df["is_festive_season"] = df["full_date"].apply(is_festive)
    
    # Reorder columns to match table schema
    df = df[["date_id", "full_date", "day", "month", "month_name",
             "quarter", "year", "day_of_week", "is_weekend", "is_festive_season"]]
    
    df["full_date"] = df["full_date"].dt.strftime("%Y-%m-%d")
    df["is_weekend"] = df["is_weekend"].astype(int)
    df["is_festive_season"] = df["is_festive_season"].astype(int)
    
    return df

if __name__ == "__main__":
    df = generate_dim_date()
    output_path = "data/raw/dim_date.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} rows -> {output_path}")
    print(f"Festive days: {df['is_festive_season'].sum()}")