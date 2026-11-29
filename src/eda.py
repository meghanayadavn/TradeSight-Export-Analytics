
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs" / "eda"
OUT.mkdir(parents=True, exist_ok=True)

files = [
    "da_b2b_orders.csv",
    "da_product_catalogue.csv",
    "da_customer_profiles.csv"
]

for file in files:
    print("\n" + "=" * 60)
    print("EDA:", file)
    print("=" * 60)

    df = pd.read_csv(RAW / file)

    # 1. Dataset dimensions
    print("\nShape:", df.shape)

    # 2. Column information
    print("\nColumns:")
    print(df.columns.tolist())

    # 3. Missing values
    missing = df.isnull().sum().to_frame("missing_count")
    missing["missing_percentage"] = (
        df.isnull().sum() / len(df) * 100
    ).round(2)

    print("\nMissing Values:")
    print(missing)

    # Save missing-value report
    missing.to_csv(
        OUT / f"{file.replace('.csv', '_missing.csv')}"
    )

    # 4. Duplicate rows
    print("\nDuplicate rows:", df.duplicated().sum())

    # 5. Numeric analysis
    numeric = df.select_dtypes(include="number")

    if not numeric.empty:
        print("\nNumeric Summary:")
        print(numeric.describe().T)

        numeric.describe().T.to_csv(
            OUT / f"{file.replace('.csv', '_numeric_summary.csv')}"
        )

        # Numeric distributions
        for column in numeric.columns[:5]:
            plt.figure(figsize=(8, 5))
            numeric[column].dropna().hist(bins=20)
            plt.title(f"{column} Distribution")
            plt.xlabel(column)
            plt.ylabel("Frequency")
            plt.tight_layout()

            plt.savefig(
                OUT / f"{file.replace('.csv', '')}_{column}_hist.png"
            )
            plt.close()

    # 6. Categorical analysis
    categorical = df.select_dtypes(
        include=["object", "category"]
    )

    for column in categorical.columns[:5]:
        counts = categorical[column].value_counts().head(10)

        print(f"\nTop values in {column}:")
        print(counts)

        counts.to_csv(
            OUT / f"{file.replace('.csv', '')}_{column}_counts.csv"
        )

        plt.figure(figsize=(8, 5))
        counts.plot(kind="bar")
        plt.title(f"Top 10 Values: {column}")
        plt.ylabel("Count")
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()

        plt.savefig(
            OUT / f"{file.replace('.csv', '')}_{column}_bar.png"
        )
        plt.close()

print("\nEDA completed successfully!")
print("Check the outputs/eda folder.")
