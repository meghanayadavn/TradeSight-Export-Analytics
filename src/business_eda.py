
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "da_b2b_orders.csv"
OUTPUT_DIR = BASE_DIR / "outputs" / "business_eda"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load dataset
df = pd.read_csv(DATA_FILE)

print("=" * 60)
print("TRADESIGHT - EXPLORATORY BUSINESS ANALYSIS")
print("=" * 60)

print("\nDataset shape:", df.shape)
print("\nColumn names:")
print(df.columns.tolist())

# 1. Basic information
df.info()

# 2. Numeric summary
numeric_summary = df.describe(include="number").T
numeric_summary.to_csv(OUTPUT_DIR / "numeric_summary.csv")

# 3. Categorical analysis
categorical_columns = df.select_dtypes(
    include=["object", "str", "category"]
).columns

for column in categorical_columns:
    summary = df[column].value_counts(dropna=False).reset_index()
    summary.columns = [column, "count"]

    safe_name = "".join(
        c if c.isalnum() else "_" for c in column
    )

    summary.to_csv(
        OUTPUT_DIR / f"{safe_name}_distribution.csv",
        index=False
    )

# 4. Missing value analysis
missing = df.isnull().sum().reset_index()
missing.columns = ["column", "missing_count"]
missing["missing_percentage"] = (
    missing["missing_count"] / len(df) * 100
    if len(df) > 0 else 0
)

missing.to_csv(
    OUTPUT_DIR / "missing_analysis.csv",
    index=False
)

# 5. Correlation analysis
numeric_df = df.select_dtypes(include="number")

if numeric_df.shape[1] >= 2:
    correlation = numeric_df.corr()
    correlation.to_csv(OUTPUT_DIR / "correlation_matrix.csv")

# 6. Numeric histograms
for column in numeric_df.columns:
    plt.figure(figsize=(8, 5))
    numeric_df[column].dropna().hist(bins=20)
    plt.title(f"Distribution of {column}")
    plt.xlabel(column)
    plt.ylabel("Frequency")
    plt.tight_layout()

    safe_name = "".join(
        c if c.isalnum() else "_" for c in column
    )

    plt.savefig(
        OUTPUT_DIR / f"{safe_name}_histogram.png"
    )
    plt.close()

# 7. Top categories charts
for column in categorical_columns:
    counts = df[column].value_counts().head(10)

    if counts.empty:
        continue

    plt.figure(figsize=(9, 5))
    counts.plot(kind="bar")
    plt.title(f"Top 10 Categories - {column}")
    plt.xlabel(column)
    plt.ylabel("Count")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    safe_name = "".join(
        c if c.isalnum() else "_" for c in column
    )

    plt.savefig(
        OUTPUT_DIR / f"{safe_name}_top10.png"
    )
    plt.close()

# 8. Possible date analysis
for column in df.columns:
    if "date" in column.lower():
        dates = pd.to_datetime(df[column], errors="coerce")

        valid_dates = dates.dropna()

        if len(valid_dates) > 0:
            date_summary = {
                "column": column,
                "valid_dates": len(valid_dates),
                "invalid_dates": int(dates.isna().sum()),
                "earliest_date": str(valid_dates.min()),
                "latest_date": str(valid_dates.max())
            }

            pd.DataFrame([date_summary]).to_csv(
                OUTPUT_DIR / "date_summary.csv",
                index=False
            )

            print("\nDate analysis:", date_summary)

# 9. Export analysis overview
overview = {
    "total_rows": len(df),
    "total_columns": len(df.columns),
    "numeric_columns": len(numeric_df.columns),
    "categorical_columns": len(categorical_columns),
    "duplicate_rows": int(df.duplicated().sum())
}

pd.DataFrame(
    [overview]
).to_csv(
    OUTPUT_DIR / "analysis_overview.csv",
    index=False
)

print("\nOverview:")
for key, value in overview.items():
    print(f"{key}: {value}")

print("\nEDA reports saved to:", OUTPUT_DIR)
print("\nBusiness EDA completed.")
