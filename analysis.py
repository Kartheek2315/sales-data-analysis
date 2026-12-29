"""Sales data analysis: cleaning, KPIs, breakdowns and charts.

Run:  python generate_data.py   (once, creates data/sales_data.csv)
      python analysis.py        (prints findings, saves charts to charts/)
"""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update({"figure.figsize": (9, 4.6), "axes.titlesize": 12, "axes.labelsize": 10})
BLUE = "#2c9cdb"

# ---------- Load & clean ----------
df = pd.read_csv("data/sales_data.csv", parse_dates=["order_date"])
raw_rows = len(df)
df = df.drop_duplicates(subset="order_id")
dupes_removed = raw_rows - len(df)
df["city"] = df["city"].fillna("Unknown")
df["discount_pct"] = df["discount_pct"].fillna(0)
df["payment_method"] = df["payment_method"].fillna("Unknown")
df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()

# ---------- KPIs ----------
kpis = {
    "total_orders": int(len(df)),
    "total_revenue_inr": round(float(df["revenue"].sum()), 2),
    "total_profit_inr": round(float(df["profit"].sum()), 2),
    "profit_margin_pct": round(100 * df["profit"].sum() / df["revenue"].sum(), 1),
    "avg_order_value_inr": round(float(df["revenue"].mean()), 2),
    "unique_customers": int(df["customer_id"].nunique()),
    "duplicates_removed": int(dupes_removed),
}

monthly = df.groupby("month").agg(revenue=("revenue", "sum"), orders=("order_id", "count"))
by_category = df.groupby("category").agg(revenue=("revenue", "sum"), profit=("profit", "sum")).sort_values("revenue", ascending=False)
by_region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
by_channel = df.groupby("channel")["revenue"].sum()
top_products = df.groupby("product")["revenue"].sum().sort_values(ascending=False).head(8)
discount_effect = df.groupby("discount_pct").agg(orders=("order_id", "count"), avg_revenue=("revenue", "mean"),
                                                  margin_pct=("profit", lambda s: 100 * s.sum() / df.loc[s.index, "revenue"].sum()))
payment_mix = df["payment_method"].value_counts(normalize=True).mul(100).round(1)

findings = {
    **kpis,
    "best_month": monthly["revenue"].idxmax().strftime("%B %Y"),
    "best_month_revenue_inr": round(float(monthly["revenue"].max()), 2),
    "top_category": by_category.index[0],
    "top_category_share_pct": round(100 * by_category["revenue"].iloc[0] / df["revenue"].sum(), 1),
    "top_region": by_region.index[0],
    "top_region_share_pct": round(100 * by_region.iloc[0] / df["revenue"].sum(), 1),
    "online_share_pct": round(100 * by_channel.get("Online", 0) / df["revenue"].sum(), 1),
    "top_product": top_products.index[0],
    "top_product_revenue_inr": round(float(top_products.iloc[0]), 2),
    "upi_share_pct": float(payment_mix.get("UPI", 0)),
}
print(json.dumps(findings, indent=2))
print("\nMonthly revenue:\n", monthly.round(0).to_string())
print("\nBy category:\n", by_category.round(0).to_string())
print("\nDiscount effect:\n", discount_effect.round(1).to_string())

# ---------- Charts ----------
fig, ax = plt.subplots()
ax.plot(monthly.index, monthly["revenue"] / 1e5, marker="o", color=BLUE, linewidth=2)
ax.fill_between(monthly.index, monthly["revenue"] / 1e5, alpha=0.15, color=BLUE)
ax.set_title("Monthly Revenue Trend (2025)")
ax.set_ylabel("Revenue (₹ lakh)")
fig.autofmt_xdate(rotation=30)
fig.tight_layout(); fig.savefig("charts/monthly_revenue_trend.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots()
by_category["revenue"].div(1e5).plot(kind="bar", ax=ax, color=BLUE)
ax.set_title("Revenue by Category"); ax.set_ylabel("Revenue (₹ lakh)"); ax.set_xlabel("")
plt.xticks(rotation=20, ha="right"); fig.tight_layout()
fig.savefig("charts/revenue_by_category.png", dpi=150); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
by_region.plot(kind="bar", ax=axes[0], color=BLUE)
axes[0].set_title("Revenue by Region"); axes[0].set_ylabel("Revenue (₹)"); axes[0].tick_params(axis="x", rotation=20)
by_channel.plot(kind="pie", ax=axes[1], autopct="%1.1f%%", colors=[BLUE, "#203a43"])
axes[1].set_title("Revenue by Channel"); axes[1].set_ylabel("")
fig.tight_layout(); fig.savefig("charts/revenue_by_region_channel.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots()
top_products.div(1e5).sort_values().plot(kind="barh", ax=ax, color=BLUE)
ax.set_title("Top 8 Products by Revenue"); ax.set_xlabel("Revenue (₹ lakh)")
fig.tight_layout(); fig.savefig("charts/top_products.png", dpi=150); plt.close(fig)

with open("findings.json", "w") as f:
    json.dump(findings, f, indent=2)
print("\nCharts saved to charts/, KPIs saved to findings.json")
