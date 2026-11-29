
import pandas as pd
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "da_b2b_orders.csv"
OUTPUT_DIR = BASE_DIR / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_FILE)

print("=" * 60)
print("TRADESIGHT - DATA VALIDATION")
print("=" * 60)

print(f"Total rows: {len(df)}")
print(f"Total columns: {len(df.columns)}")

# Standardize column names for matching
normalized_columns = {
    col: col.lower().replace("_", " ").strip()
    for col in df.columns
}

# Missing value report
missing_report = pd.DataFrame({
    "column": df.columns,
    "missing_count": df.isnull().sum().values,
    "missing_percentage": (
        df.isnull().sum().values / len(df) * 100
        if len(df) > 0 else 0
    )
})

missing_report.to_csv(
    OUTPUT_DIR / "missing_values_report.csv",
    index=False
)

# Duplicate report
duplicate_count = int(df.duplicated().sum())

# Create issue flags
issues = pd.DataFrame(index=df.index)
issues["duplicate_row"] = df.duplicated()

# Missing data flag
issues["missing_data"] = df.isnull().any(axis=1)

# Helper function
def get_column(candidates):
    for original, normalized in normalized_columns.items():
        if normalized in candidates:
            return original
    return None

# Find potential quantity fields
quantity_col = get_column([
    "quantity", "order quantity", "qty", "ordered quantity"
])

return_col = get_column([
    "return quantity", "returned quantity", "return qty"
])

value_col = get_column([
    "order value", "total amount", "sales", "revenue", "amount"
])

# Negative quantity validation
if quantity_col:
    quantity = pd.to_numeric(df[quantity_col], errors="coerce")
    issues["negative_quantity"] = quantity < 0
else:
    issues["negative_quantity"] = False

# Return quantity greater than ordered quantity
if quantity_col and return_col:
    quantity = pd.to_numeric(df[quantity_col], errors="coerce")
    returns = pd.to_numeric(df[return_col], errors="coerce")

    issues["return_exceeds_quantity"] = returns > quantity
else:
    issues["return_exceeds_quantity"] = False

# Negative order value validation
if value_col:
    order_value = pd.to_numeric(df[value_col], errors="coerce")
    issues["negative_order_value"] = order_value < 0
else:
    issues["negative_order_value"] = False

# Records with at least one issue
issues["any_issue"] = issues.drop(
    columns=["any_issue"], errors="ignore"
).any(axis=1)

# Save all issue flags
issues.to_csv(
    OUTPUT_DIR / "validation_flags.csv",
    index=False
)

# Save records that need review
flagged_records = df.loc[issues["any_issue"]].copy()

flagged_records.to_csv(
    OUTPUT_DIR / "flagged_records.csv",
    index=False
)

# Validation summary
summary = {
    "total_records": len(df),
    "total_columns": len(df.columns),
    "duplicate_rows": duplicate_count,
    "rows_with_missing_data": int(issues["missing_data"].sum()),
    "negative_quantity_rows": int(issues["negative_quantity"].sum()),
    "return_exceeds_quantity_rows": int(
        issues["return_exceeds_quantity"].sum()
    ),
    "negative_order_value_rows": int(
        issues["negative_order_value"].sum()
    ),
    "rows_flagged_for_review": int(issues["any_issue"].sum())
}

summary_df = pd.DataFrame(
    list(summary.items()),
    columns=["validation_check", "result"]
)

summary_df.to_csv(
    OUTPUT_DIR / "validation_summary.csv",
    index=False
)

print("\nValidation Summary:")
for key, value in summary.items():
    print(f"{key}: {value}")

print("\nReports created:")
print("1. missing_values_report.csv")
print("2. validation_flags.csv")
print("3. flagged_records.csv")
print("4. validation_summary.csv")

print("\nValidation completed.")
