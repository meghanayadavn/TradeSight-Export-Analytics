
import sqlite3
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "data" / "processed" / "tradesight.db"
OUTPUT_DIR = BASE_DIR / "outputs" / "business_insights"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Connect to database
connection = sqlite3.connect(DB_FILE)

df = pd.read_sql_query("SELECT * FROM b2b_orders", connection)
connection.close()

print("=" * 60)
print("TRADESIGHT - BUSINESS INSIGHTS")
print("=" * 60)

# KPI calculations
total_orders = len(df)
total_revenue = df["total_value_inr"].sum()
average_order_value = df["total_value_inr"].mean()
unique_buyers = df["buyer_id"].nunique()
unique_sellers = df["seller_id"].nunique()
average_delivery_days = df["delivery_days"].mean()
total_returns = df["return_qty"].sum()

# On-time delivery rate (assuming 1 = on-time, 0 = not on-time)
on_time_rate = df["on_time_delivery"].mean() * 100

# Repeat buyer order share (assuming 1 = repeat, 0 = not repeat)
repeat_order_share = df["repeat_buyer"].mean() * 100

# Revenue by category
category_revenue = (
    df.groupby("category")["total_value_inr"]
    .sum()
    .sort_values(ascending=False)
)

category_revenue.to_csv(
    OUTPUT_DIR / "category_revenue.csv"
)

# Monthly revenue
df["order_date"] = pd.to_datetime(
    df["order_date"], errors="coerce"
)

df["order_month"] = df["order_date"].dt.to_period("M").astype(str)

monthly_revenue = (
    df.groupby("order_month")["total_value_inr"]
    .sum()
    .sort_index()
)

monthly_revenue.to_csv(
    OUTPUT_DIR / "monthly_revenue.csv"
)

# KPI dictionary
kpis = {
    "Total Orders": total_orders,
    "Total Revenue INR": round(float(total_revenue), 2),
    "Average Order Value INR": round(float(average_order_value), 2),
    "Unique Buyers": int(unique_buyers),
    "Unique Sellers": int(unique_sellers),
    "On-Time Delivery Rate Percent": round(float(on_time_rate), 2),
    "Average Delivery Days": round(float(average_delivery_days), 2),
    "Total Return Quantity": int(total_returns),
    "Repeat Buyer Order Share Percent": round(float(repeat_order_share), 2)
}

# Save KPIs
pd.DataFrame(
    list(kpis.items()),
    columns=["KPI", "Value"]
).to_csv(
    OUTPUT_DIR / "kpi_summary.csv",
    index=False
)

# Generate text report
report = []

report.append("TRADESIGHT - BUSINESS INSIGHT REPORT")
report.append("=" * 50)

for name, value in kpis.items():
    report.append(f"{name}: {value}")

report.append("\nTOP REVENUE CATEGORY")
report.append("-" * 50)

if not category_revenue.empty:
    report.append(
        f"{category_revenue.index[0]}: "
        f"INR {category_revenue.iloc[0]:,.2f}"
    )

report.append("\nMONTHLY REVENUE")
report.append("-" * 50)

for month, value in monthly_revenue.items():
    report.append(f"{month}: INR {value:,.2f}")

report.append("\nINTERPRETATION")
report.append("-" * 50)

if on_time_rate < 90:
    report.append(
        "On-time delivery is below 90%. "
        "Review delivery operations and delay reasons."
    )
else:
    report.append(
        "On-time delivery is at or above 90%. "
        "Continue monitoring delivery performance."
    )

if repeat_order_share < 30:
    report.append(
        "Repeat buyer order share is below 30%. "
        "Review buyer retention and engagement."
    )
else:
    report.append(
        "Repeat buyer order share is at or above 30%. "
        "Continue monitoring buyer retention."
    )

# Save report
report_file = OUTPUT_DIR / "business_insight_report.txt"

with open(report_file, "w", encoding="utf-8") as file:
    file.write("\n".join(report))

# Display results
print("\nKPI SUMMARY")

for name, value in kpis.items():
    print(f"{name}: {value}")

print("\nTop category:")
if not category_revenue.empty:
    print(category_revenue.head(5))

print("\nReport saved to:")
print(report_file)

print("\nBusiness insight analysis completed.")
