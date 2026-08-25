"""
CODSOFT — Task 3 : Data Visualization Dashboard
Step 1 : Build the dataset.

Creates a realistic 2-year retail sales dataset for a fictional Indian
home & lifestyle retailer ("Bhoomi Retail"). The data is synthetic but the
relationships inside it are real ones you would expect in retail:

  * festive-season demand spike (Oct-Nov), slow months in Feb & Jul
  * year-on-year growth
  * deep discounts eating into profit (and turning it negative past ~30%)
  * customer ratings falling as delivery time rises

Those built-in patterns are what the charts in visualizations.py uncover.

Run:  python src/generate_dataset.py
Out :  data/retail_sales.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)          # fixed seed -> reproducible output
N_ORDERS = 5000
START, END = "2023-01-01", "2024-12-31"

ROOT = Path(__file__).resolve().parents[1]
OUT_FILE = ROOT / "data" / "retail_sales.csv"

# ----------------------------------------------------------------------------
# Reference tables
# ----------------------------------------------------------------------------
CITIES = {
    # city:        (state,          region, share of orders)
    "Mumbai":      ("Maharashtra",  "West",  0.14),
    "Pune":        ("Maharashtra",  "West",  0.09),
    "Nagpur":      ("Maharashtra",  "West",  0.06),
    "Ahmedabad":   ("Gujarat",      "West",  0.06),
    "Delhi":       ("Delhi",        "North", 0.13),
    "Jaipur":      ("Rajasthan",    "North", 0.06),
    "Lucknow":     ("Uttar Pradesh","North", 0.05),
    "Bengaluru":   ("Karnataka",    "South", 0.13),
    "Hyderabad":   ("Telangana",    "South", 0.09),
    "Chennai":     ("Tamil Nadu",   "South", 0.08),
    "Kolkata":     ("West Bengal",  "East",  0.07),
    "Bhubaneswar": ("Odisha",       "East",  0.04),
}

SUB_CATEGORIES = {
    # sub-category:  (category,      avg order value, base margin, share)
    "Smartphones":   ("Electronics",  24000, 0.11, 0.09),
    "Laptops":       ("Electronics",  52000, 0.09, 0.05),
    "Headphones":    ("Electronics",   3200, 0.24, 0.10),
    "Smart Watches": ("Electronics",   7800, 0.19, 0.06),
    "Sofas":         ("Furniture",    31000, 0.16, 0.04),
    "Chairs":        ("Furniture",     6500, 0.21, 0.08),
    "Tables":        ("Furniture",    11000, 0.18, 0.05),
    "Mattresses":    ("Furniture",    17000, 0.22, 0.04),
    "Cookware":      ("Home Decor",    2400, 0.31, 0.11),
    "Lighting":      ("Home Decor",    1800, 0.35, 0.09),
    "Curtains":      ("Home Decor",    1500, 0.33, 0.08),
    "Wall Art":      ("Home Decor",    2100, 0.38, 0.05),
    "Men's Wear":    ("Apparel",       1900, 0.29, 0.07),
    "Women's Wear":  ("Apparel",       2300, 0.32, 0.09),
}

SEGMENTS = {"Consumer": 0.52, "Corporate": 0.31, "Home Office": 0.17}
PAYMENTS = {"UPI": 0.42, "Credit Card": 0.24, "Debit Card": 0.16,
            "Net Banking": 0.11, "Cash on Delivery": 0.07}

# Month multiplier: Diwali / wedding season lifts Oct-Nov, Feb & Jul are flat.
SEASONALITY = {1: 0.92, 2: 0.78, 3: 0.95, 4: 1.02, 5: 1.05, 6: 0.90,
               7: 0.82, 8: 1.00, 9: 1.12, 10: 1.48, 11: 1.35, 12: 1.10}


def _pick(mapping, size):
    """Sample keys of {key: weight} according to their weights."""
    keys = list(mapping)
    weights = np.array([mapping[k] for k in keys], dtype=float)
    return RNG.choice(keys, size=size, p=weights / weights.sum())


def build_dataframe() -> pd.DataFrame:
    # --- order dates, weighted by seasonality + year-on-year growth ----------
    days = pd.date_range(START, END, freq="D")
    weight = np.array([SEASONALITY[d.month] for d in days])
    weight *= np.where(days.year == 2024, 1.18, 1.0)          # 18% YoY growth
    weight *= np.where(days.dayofweek >= 5, 1.25, 1.0)        # busier weekends
    order_date = RNG.choice(days, size=N_ORDERS, p=weight / weight.sum())
    order_date = pd.to_datetime(sorted(order_date))

    # --- categorical columns -------------------------------------------------
    city = _pick({c: v[2] for c, v in CITIES.items()}, N_ORDERS)
    sub_category = _pick({s: v[3] for s, v in SUB_CATEGORIES.items()}, N_ORDERS)
    segment = _pick(SEGMENTS, N_ORDERS)
    payment_mode = _pick(PAYMENTS, N_ORDERS)

    state = np.array([CITIES[c][0] for c in city])
    region = np.array([CITIES[c][1] for c in city])
    category = np.array([SUB_CATEGORIES[s][0] for s in sub_category])

    # --- quantity ------------------------------------------------------------
    quantity = RNG.integers(1, 6, size=N_ORDERS)
    quantity = np.where(np.isin(category, ["Furniture"]),
                        RNG.integers(1, 3, size=N_ORDERS), quantity)

    # --- sales : lognormal around each sub-category's average order value ----
    base_value = np.array([SUB_CATEGORIES[s][1] for s in sub_category])
    noise = RNG.lognormal(mean=0.0, sigma=0.45, size=N_ORDERS)
    month_factor = np.array([SEASONALITY[d.month] for d in order_date])
    sales = base_value * noise * quantity * (0.85 + 0.15 * month_factor)

    # Corporate buys bigger, Home Office smaller.
    sales *= np.select([segment == "Corporate", segment == "Home Office"],
                       [1.22, 0.90], default=1.0)
    sales = np.round(sales, 2)

    # --- discount : festive months push discounts up ------------------------
    festive = np.isin([d.month for d in order_date], [10, 11])
    discount = RNG.choice([0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40],
                          size=N_ORDERS,
                          p=[0.20, 0.16, 0.16, 0.14, 0.12, 0.10, 0.07, 0.05])
    bump = RNG.choice([0, 0.05, 0.10], size=N_ORDERS, p=[0.5, 0.3, 0.2])
    discount = np.where(festive, np.minimum(discount + bump, 0.45), discount)

    # --- profit : margin shrinks fast once discount crosses ~25% ------------
    base_margin = np.array([SUB_CATEGORIES[s][2] for s in sub_category])
    margin = base_margin - discount * 0.85 + RNG.normal(0, 0.03, N_ORDERS)
    profit = np.round(sales * (1 - discount) * margin, 2)

    # --- shipping & rating : slower delivery -> unhappier customer ----------
    ship_days = RNG.integers(1, 9, size=N_ORDERS)
    ship_days = np.where(np.isin(category, ["Furniture"]),
                         ship_days + RNG.integers(2, 6, size=N_ORDERS),
                         ship_days)
    rating = 5.4 - 0.22 * ship_days + RNG.normal(0, 0.55, N_ORDERS)
    rating = np.round(np.clip(rating, 1.0, 5.0), 1)

    df = pd.DataFrame({
        "order_id": [f"ORD-{i:05d}" for i in range(1, N_ORDERS + 1)],
        "order_date": order_date,
        "ship_date": order_date + pd.to_timedelta(ship_days, unit="D"),
        "ship_days": ship_days,
        "city": city,
        "state": state,
        "region": region,
        "segment": segment,
        "category": category,
        "sub_category": sub_category,
        "payment_mode": payment_mode,
        "quantity": quantity,
        "sales": sales,
        "discount": discount,
        "profit": profit,
        "customer_rating": rating,
    })
    return df.sort_values("order_date").reset_index(drop=True)


def main() -> None:
    df = build_dataframe()
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_FILE, index=False)

    print(f"Saved {len(df):,} orders -> {OUT_FILE.relative_to(ROOT)}")
    print(f"Date range      : {df.order_date.min():%d %b %Y} to "
          f"{df.order_date.max():%d %b %Y}")
    print(f"Total revenue   : Rs {df.sales.sum():,.0f}")
    print(f"Total profit    : Rs {df.profit.sum():,.0f}")
    print(f"Columns         : {', '.join(df.columns)}")


if __name__ == "__main__":
    main()
