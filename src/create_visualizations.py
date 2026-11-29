
import pandas as pd
import matplotlib.pyplot as plt
import os

# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_PATH = os.path.join(BASE_DIR, "data", "raw", "da_b2b_orders.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs", "visualizations")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load data
df = pd.read_csv(DATA_PATH)

df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

print("Data loaded successfully")
print("Rows:", len(df))


# 1. Monthly Revenue Trend
monthly_revenue = (
    df.dropna(subset=["order_date"])
    .groupby(df["order_date"].dt.to_period("M"))["total_value_inr"]
    .sum()
)

plt.figure(figsize=(10, 5))
monthly_revenue.index = monthly_revenue.index.astype(str)
monthly_revenue.plot(kind="line", marker="o")
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue (INR)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "monthly_revenue_trend.png"))
plt.close()


# 2. Revenue by Category
category_revenue = df.groupby("category")["total_value_inr"].sum().sort_values()

plt.figure(figsize=(10, 6))
category_revenue.plot(kind="barh")
plt.title("Revenue by Product Category")
plt.xlabel("Revenue (INR)")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "revenue_by_category.png"))
plt.close()


# 3. On-Time vs Late Delivery
delivery_counts = df["on_time_delivery"].value_counts(dropna=False)

plt.figure(figsize=(7, 5))
delivery_counts.plot(kind="bar")
plt.title("On-Time vs Late Delivery")
plt.xlabel("Delivery Status (1 = On-Time, 0 = Late)")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "delivery_performance.png"))
plt.close()


# 4. Top 10 Buyers by Revenue
top_buyers = (
    df.groupby("buyer_id")["total_value_inr"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .sort_values()
)

plt.figure(figsize=(10, 6))
top_buyers.plot(kind="barh")
plt.title("Top 10 Buyers by Revenue")
plt.xlabel("Revenue (INR)")
plt.ylabel("Buyer ID")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "top_10_buyers.png"))
plt.close()


# 5. Repeat vs Non-Repeat Orders
repeat_counts = df["repeat_buyer"].value_counts(dropna=False)

plt.figure(figsize=(7, 5))
repeat_counts.plot(kind="bar")
plt.title("Repeat vs Non-Repeat Orders")
plt.xlabel("Repeat Buyer Flag (1 = Repeat, 0 = Non-Repeat)")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "repeat_buyer_analysis.png"))
plt.close()


# 6. Returns by Category
category_returns = df.groupby("category")["return_qty"].sum().sort_values()

plt.figure(figsize=(10, 6))
category_returns.plot(kind="barh")
plt.title("Returned Quantity by Category")
plt.xlabel("Returned Quantity")
plt.ylabel("Category")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "returns_by_category.png"))
plt.close()


print("\nAll 6 charts created successfully!")
print("Charts saved in:", OUTPUT_DIR)
