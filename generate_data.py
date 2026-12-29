"""Generate a realistic synthetic retail sales dataset (seeded, reproducible).

The data is synthetic and created for portfolio/learning purposes.
It mimics an Indian retail chain selling across regions and channels in 2025,
with seasonal patterns, a few missing values and duplicate rows so the
cleaning steps in the analysis are meaningful.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 5200

products = {
    "Electronics": [("Wireless Earbuds", 2499), ("Smart Watch", 4999), ("Bluetooth Speaker", 1999), ("Laptop Stand", 1299)],
    "Clothing": [("Cotton T-Shirt", 799), ("Denim Jeans", 1799), ("Running Shoes", 2999), ("Hoodie", 1499)],
    "Home & Kitchen": [("Air Fryer", 6499), ("Mixer Grinder", 3499), ("Dinner Set", 2199), ("LED Lamp", 999)],
    "Beauty": [("Face Serum", 899), ("Hair Dryer", 1599), ("Sunscreen SPF 50", 549), ("Perfume", 1299)],
    "Sports": [("Yoga Mat", 699), ("Dumbbell Set", 2499), ("Cricket Bat", 2799), ("Water Bottle", 499)],
}
regions = ["South", "North", "West", "East", "Central"]
region_p = [0.32, 0.27, 0.20, 0.12, 0.09]
channels = ["Online", "Store"]
cities = {
    "South": ["Hyderabad", "Bengaluru", "Chennai"],
    "North": ["Delhi", "Lucknow", "Jaipur"],
    "West": ["Mumbai", "Pune", "Ahmedabad"],
    "East": ["Kolkata", "Patna", "Guwahati"],
    "Central": ["Indore", "Bhopal", "Nagpur"],
}

# Dates across 2025 with festive-season lift (Oct-Nov) and weekend lift
days = pd.date_range("2025-01-01", "2025-12-31", freq="D")
weights = np.ones(len(days))
for i, d in enumerate(days):
    if d.month in (10, 11):
        weights[i] *= 1.9          # Diwali / festive season
    if d.month == 12:
        weights[i] *= 1.35         # year-end sale
    if d.dayofweek >= 5:
        weights[i] *= 1.25         # weekends
weights /= weights.sum()
order_dates = rng.choice(days, size=N, p=weights)

categories = list(products.keys())
rows = []
for i in range(N):
    cat = rng.choice(categories, p=[0.30, 0.26, 0.18, 0.14, 0.12])
    product, base_price = products[cat][rng.integers(0, 4)]
    region = rng.choice(regions, p=region_p)
    city = rng.choice(cities[region])
    channel = rng.choice(channels, p=[0.62, 0.38])
    quantity = int(rng.choice([1, 1, 1, 2, 2, 3]))
    discount = float(rng.choice([0, 0, 5, 10, 10, 15, 20, 25]))
    unit_price = round(base_price * rng.uniform(0.95, 1.05), 2)
    revenue = round(quantity * unit_price * (1 - discount / 100), 2)
    cost = round(revenue * rng.uniform(0.55, 0.78), 2)
    rows.append({
        "order_id": f"ORD{10001 + i}",
        "order_date": pd.Timestamp(order_dates[i]).date(),
        "customer_id": f"CUST{rng.integers(1000, 2600)}",
        "region": region,
        "city": city,
        "channel": channel,
        "category": cat,
        "product": product,
        "quantity": quantity,
        "unit_price": unit_price,
        "discount_pct": discount,
        "revenue": revenue,
        "cost": cost,
        "profit": round(revenue - cost, 2),
        "payment_method": rng.choice(["UPI", "Card", "Cash", "Net Banking"], p=[0.52, 0.28, 0.12, 0.08]),
    })

df = pd.DataFrame(rows)

# Introduce realistic messiness: duplicates + missing values
df = pd.concat([df, df.sample(35, random_state=1)], ignore_index=True)
for col, n in [("city", 25), ("discount_pct", 40), ("payment_method", 18)]:
    idx = rng.choice(df.index, size=n, replace=False)
    df.loc[idx, col] = np.nan

df = df.sample(frac=1, random_state=7).reset_index(drop=True)
df.to_csv("data/sales_data.csv", index=False)
print(f"Wrote data/sales_data.csv with {len(df)} rows")
