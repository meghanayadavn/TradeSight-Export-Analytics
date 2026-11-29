
import pandas as pd
from pathlib import Path

# Project root
ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw"

files = [
    "da_b2b_orders.csv",
    "da_product_catalogue.csv",
    "da_customer_profiles.csv"
]

for file in files:
    print("\n" + "=" * 60)
    print("DATASET:", file)
    print("=" * 60)

    df = pd.read_csv(DATA_PATH / file)

    # Display dimensions
    print("\nRows and Columns:")
    print(df.shape)

    # Display column names
    print("\nColumn Names:")
    print(df.columns.tolist())

    # Display first 5 records
    print("\nFirst 5 Records:")
    print(df.head())

    # Data types
    print("\nData Types:")
    print(df.dtypes)

    # Missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Duplicate records
    print("\nDuplicate Rows:")
    print(df.duplicated().sum())

    # Summary statistics
    print("\nStatistical Summary:")
    print(df.describe(include="all").T)
