
import pandas as pd
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "outputs" / "quality"

PROCESSED.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

FILES = [
    "da_b2b_orders.csv",
    "da_product_catalogue.csv",
    "da_customer_profiles.csv"
]


def standardize_columns(df):
    """Standardize column names for easier analysis."""
    df.columns = [
        re.sub(r"_+", "_",
               re.sub(r"[^a-z0-9]+", "_", c.strip().lower())
        ).strip("_")
        for c in df.columns
    ]
    return df


def clean_dataset(file):
    print(f"\nProcessing: {file}")

    df = pd.read_csv(RAW / file)

    # Standardize column names
    df = standardize_columns(df)

    # Preserve row-level record for tracing
    df.insert(0, "source_row_number", range(2, len(df) + 2))

    # Detect duplicate rows (excluding the tracking column)
    duplicate_mask = df.drop(
        columns=["source_row_number"]
    ).duplicated(keep=False)

    # Flag duplicate records
    df["duplicate_flag"] = duplicate_mask

    # Missing value report
    missing = df.isnull().sum().to_frame("missing_count")
    missing["missing_percentage"] = (
        df.isnull().sum() / max(len(df), 1) * 100
    ).round(2)

    missing.to_csv(
        OUT / f"{file.replace('.csv', '_missing_report.csv')}"
    )

    # Flag rows containing missing data
    df["missing_data_flag"] = df.isnull().any(axis=1)

    # Preserve rows flagged for review
    flagged = df[
        df["duplicate_flag"] | df["missing_data_flag"]
    ].copy()

    flagged.to_csv(
        OUT / f"{file.replace('.csv', '_flagged.csv')}",
        index=False
    )

    # Save processed data, keeping flags
    df.to_csv(
        PROCESSED / f"{file.replace('.csv', '_processed.csv')}",
        index=False
    )

    print("Rows:", len(df))
    print("Duplicate rows flagged:", int(duplicate_mask.sum()))
    print("Rows with missing values:", int(df["missing_data_flag"].sum()))

    return {
        "dataset": file,
        "rows": len(df),
        "duplicate_rows_flagged": int(duplicate_mask.sum()),
        "missing_rows_flagged": int(df["missing_data_flag"].sum()),
        "missing_cells": int(missing["missing_count"].sum())
    }


def main():
    results = []

    for file in FILES:
        if not (RAW / file).exists():
            print(f"Missing file: {file}")
            continue

        results.append(clean_dataset(file))

    if results:
        report = pd.DataFrame(results)
        report.to_csv(OUT / "data_quality_summary.csv", index=False)
        print("\nData cleaning completed.")
        print(report)
    else:
        print("No datasets found to process.")


if __name__ == "__main__":
    main()
