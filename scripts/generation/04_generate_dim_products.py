import numpy as np
import pandas as pd
import uuid

np.random.seed(42)

N_PRODUCTS = 8_000

# Category -> subcategories -> realistic price range (min, max)
CATEGORY_MAP = {
    "Electronics": {
        "subcats": ["Smartphones", "Laptops", "Headphones", "Smartwatches", "Cameras"],
        "price_range": (999, 89999)
    },
    "Fashion": {
        "subcats": ["Men's Clothing", "Women's Clothing", "Footwear", "Watches", "Bags"],
        "price_range": (299, 4999)
    },
    "Home & Kitchen": {
        "subcats": ["Cookware", "Furniture", "Home Decor", "Storage", "Appliances"],
        "price_range": (199, 24999)
    },
    "Beauty & Personal Care": {
        "subcats": ["Skincare", "Haircare", "Makeup", "Fragrances", "Grooming"],
        "price_range": (99, 2999)
    },
    "Books": {
        "subcats": ["Fiction", "Non-Fiction", "Academic", "Children's Books", "Comics"],
        "price_range": (99, 1499)
    },
    "Sports & Fitness": {
        "subcats": ["Gym Equipment", "Sportswear", "Outdoor Gear", "Yoga", "Cycling"],
        "price_range": (199, 19999)
    },
    "Toys & Baby Products": {
        "subcats": ["Toys", "Baby Care", "Baby Gear", "Educational", "Diapers"],
        "price_range": (149, 5999)
    },
    "Grocery": {
        "subcats": ["Staples", "Snacks", "Beverages", "Personal Hygiene", "Household Supplies"],
        "price_range": (29, 999)
    },
}

def generate_dim_products(n=N_PRODUCTS):
    categories = list(CATEGORY_MAP.keys())
    # Weight categories - electronics/fashion typically higher order volume
    cat_weights = np.array([0.15, 0.20, 0.12, 0.13, 0.08, 0.10, 0.10, 0.12])
    cat_weights /= cat_weights.sum()

    chosen_categories = np.random.choice(categories, size=n, p=cat_weights)

    sub_categories = []
    unit_prices = []
    for cat in chosen_categories:
        info = CATEGORY_MAP[cat]
        sub_categories.append(np.random.choice(info["subcats"]))
        low, high = info["price_range"]
        # log-normal-ish skew: more cheaper products, fewer expensive ones
        price = np.random.triangular(low, low + (high-low)*0.2, high)
        unit_prices.append(round(price, 2))

    product_skus = [f"SKU-{uuid.uuid4().hex[:10].upper()}" for _ in range(n)]
    product_names = [
        f"{sub} Item {i+1}" for i, sub in enumerate(sub_categories)
    ]
    weights_g = np.random.randint(50, 15000, size=n)

    df = pd.DataFrame({
        "product_sku": product_skus,
        "product_name": product_names,
        "category": chosen_categories,
        "sub_category": sub_categories,
        "unit_price": unit_prices,
        "weight_grams": weights_g
    })

    return df

if __name__ == "__main__":
    df = generate_dim_products()
    output_path = "data/raw/dim_products.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df):,} rows -> {output_path}")
    print(df['category'].value_counts())
    print(df.groupby('category')['unit_price'].mean())