import pandas as pd

START_DATE = "2025-01-01"
END_DATE = "2025-01-15"

def generate_buffer_dates():
    dates = pd.date_range(start=START_DATE, end=END_DATE, freq="D")
    df = pd.DataFrame({"full_date": dates})
    df["date_id"] = df["full_date"].dt.strftime("%Y%m%d").astype(int)
    df["day"] = df["full_date"].dt.day
    df["month"] = df["full_date"].dt.month
    df["month_name"] = df["full_date"].dt.strftime("%B")
    df["quarter"] = df["full_date"].dt.quarter
    df["year"] = df["full_date"].dt.year
    df["day_of_week"] = df["full_date"].dt.strftime("%A")
    df["is_weekend"] = df["full_date"].dt.dayofweek.isin([5, 6]).astype(int)
    df["is_festive_season"] = 0  # no festive flag needed for buffer period

    df = df[["date_id", "full_date", "day", "month", "month_name",
             "quarter", "year", "day_of_week", "is_weekend", "is_festive_season"]]
    df["full_date"] = df["full_date"].dt.strftime("%Y-%m-%d")
    return df

if __name__ == "__main__":
    df = generate_buffer_dates()
    df.to_csv("data/raw/dim_date_buffer.csv", index=False, lineterminator="\n")
    print(f"Generated {len(df)} buffer rows -> data/raw/dim_date_buffer.csv")