
import pandas as pd
import json
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset path
DATA_FILE = BASE_DIR / "data" / "raw" / "da_b2b_orders.csv"

# Output directory
OUTPUT_DIR = BASE_DIR / "outputs" / "baseline"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_FILE)

print("=" * 50)
print("TRADESIGHT - BASELINE BUSINESS METRICS")
print("=" * 50)

metrics = {}

# Basic dataset metrics
metrics["total_records"] = int(len(df))
metrics["total_columns"] = int(len(df.columns))
metrics["duplicate_rows"] = int(df.duplicated().sum())

# Detect potential business fields
def find_column(candidates):
    for col in df.columns:
        normalized = col.lower().replace("_", " ").strip()
        if normalized in candidates:
            return col
    return None

# Potential column identification
order_id_col = find_column(["order id", "orderid", "id"])
buyer_col = find_column(["buyer id", "buyer", "customer id", "client id"])
seller_col = find_column(["seller id", "seller", "vendor id"])
value_col = find_column(["order value", "total amount", "sales", "revenue", "amount"])
quantity_col = find_column(["quantity", "order quantity", "qty"])
delivery_col = find_column(["delivery status", "status"])
return_col = find_column(["return quantity", "returned quantity", "return qty"])

# Unique orders
if order_id_col:
    metrics["unique_orders"] = int(df[order_id_col].nunique())

# Unique buyers
if buyer_col:
    metrics["unique_buyers"] = int(df[buyer_col].nunique())

# Unique sellers
if seller_col:
    metrics["unique_sellers"] = int(df[seller_col].nunique())

# Order value metrics
if value_col:
    values = pd.to_numeric(df[value_col], errors="coerce")
    metrics["total_order_value"] = round(float(values.sum()), 2)
    metrics["average_order_value"] = round(float(values.mean()), 2)

# Quantity metrics
if quantity_col:
    quantity = pd.to_numeric(df[quantity_col], errors="coerce")
    metrics["total_quantity"] = int(quantity.sum())

# Return metrics
if return_col:
    returns = pd.to_numeric(df[return_col], errors="coerce")
    metrics["total_return_quantity"] = int(returns.sum())

# Status distribution
if delivery_col:
    metrics["status_distribution"] = (
        df[delivery_col].value_counts(dropna=False).to_dict()
    )

# Save metrics
output_file = OUTPUT_DIR / "baseline_metrics.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=4, default=str)

print("\nDetected Dataset Columns:")
print(list(df.columns))

print("\nCalculated Metrics:")
for key, value in metrics.items():
    print(f"{key}: {value}")

print(f"\nMetrics saved to: {output_file}")
print("\nBaseline analysis completed.")
