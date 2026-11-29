
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "da_b2b_orders.csv"
OUTPUT_DIR = BASE_DIR / "outputs" / "visualizations"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_FILE)

df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
df = df.dropna(subset=["order_date"])

print("Creating TradeSight visualizations...")

# 1. Monthly Revenue Trend
monthly_revenue = (
    df.groupby(df["order_date"].dt.to_period("M"))["total_value_inr"]
    .sum()
)

plt.figure(figsize=(12, 6))
monthly_revenue.index = monthly_revenue.index.astype(str)
monthly_revenue.plot(kind="line", marker="o")
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue (INR)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "monthly_revenue.png")
plt.close()

# 2. Revenue by Category
category_revenue = (
    df.groupby("category")["total_value_inr"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))
category_revenue.plot(kind="bar")
plt.title("Revenue by Product Category")
plt.xlabel("Category")
plt.ylabel("Revenue (INR)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "revenue_by_category.png")
plt.close()

# 3. On-Time vs Late Deliveries
delivery_flag = (
    df["on_time_delivery"]
    .astype(str)
    .str.strip()
    .str.lower()
)

on_time = delivery_flag.isin(["1", "true", "yes", "on time"]).sum()
late = delivery_flag.isin(["0", "false", "no", "late"]).sum()

delivery_counts = pd.Series(
    {"On-Time": on_time, "Late": late}
)

plt.figure(figsize=(7, 5))
delivery_counts.plot(kind="bar")
plt.title("On-Time vs Late Deliveries")
plt.xlabel("Delivery Status")
plt.ylabel("Number of Orders")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "delivery_performance.png")
plt.close()

# 4. Top 10 Buyers by Revenue
top_buyers = (
    df.groupby("buyer_id")["total_value_inr"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

plt.figure(figsize=(10, 6))
top_buyers.plot(kind="bar")
plt.title("Top 10 Buyers by Revenue")
plt.xlabel("Buyer ID")
plt.ylabel("Revenue (INR)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "top_10_buyers.png")
plt.close()

# 5. Repeat vs Non-Repeat Orders
repeat_flag = (
    df["repeat_buyer"]
    .astype(str)
    .str.strip()
    .str.lower()
)

repeat_counts = pd.Series({
    "Repeat": repeat_flag.isin(["1", "true", "yes"]).sum(),
    "Non-Repeat": repeat_flag.isin(["0", "false", "no"]).sum()
})

plt.figure(figsize=(7, 5))
repeat_counts.plot(kind="bar")
plt.title("Repeat vs Non-Repeat Orders")
plt.xlabel("Buyer Type")
plt.ylabel("Number of Orders")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "repeat_orders.png")
plt.close()

# 6. Returns by Category
category_returns = (
    df.groupby("category")["return_qty"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))
category_returns.plot(kind="bar")
plt.title("Returns by Product Category")
plt.xlabel("Category")
plt.ylabel("Returned Quantity")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "returns_by_category.png")
plt.close()

print("\nAll 6 charts created successfully!")
print(f"Charts saved in: {OUTPUT_DIR}")
