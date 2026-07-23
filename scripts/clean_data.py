"""Reusable cleaning utilities for the Tableau Sample Superstore dataset."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "raw" / "superstore.csv"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv"


def clean_column_name(name: str) -> str:
    """Convert a source column label to snake_case."""
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip().lower())
    return cleaned.strip("_")


def iqr_bounds(series: pd.Series) -> tuple[float, float]:
    """Return conventional 1.5*IQR lower and upper bounds."""
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    return float(q1 - 1.5 * iqr), float(q3 + 1.5 * iqr)


def clean_superstore_dataframe(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Clean Superstore order lines without deleting valid high-value orders.

    Original ``sales`` and ``profit`` are retained for truthful business totals.
    IQR flags and capped copies are added for robust modelling/visual diagnostics.
    """
    df = raw.copy()
    source_rows, source_columns = df.shape
    df.columns = [clean_column_name(column) for column in df.columns]

    required = {
        "order_id",
        "order_date",
        "ship_date",
        "customer_id",
        "product_id",
        "category",
        "sub_category",
        "sales",
        "quantity",
        "discount",
        "profit",
    }
    missing_required = sorted(required.difference(df.columns))
    if missing_required:
        raise ValueError(f"Missing required columns: {missing_required}")

    missing_before = {k: int(v) for k, v in df.isna().sum().items() if v}
    duplicates_before = int(df.duplicated().sum())

    for column in ("order_date", "ship_date"):
        df[column] = pd.to_datetime(df[column], errors="coerce")

    for column in ("ship_mode", "segment", "region", "category", "sub_category"):
        if column in df.columns:
            df[column] = df[column].astype("category")

    text_columns = df.select_dtypes(include=["object", "string"]).columns
    for column in text_columns:
        df[column] = df[column].fillna("Unknown").astype(str).str.strip()

    numeric_columns = df.select_dtypes(include=[np.number]).columns
    for column in numeric_columns:
        if df[column].isna().any():
            df[column] = df[column].fillna(df[column].median())

    if "postal_code" in df.columns:
        df["postal_code"] = df["postal_code"].astype("string").fillna("Unknown")

    df = df.dropna(subset=["order_date", "ship_date"])
    df = df.drop_duplicates().reset_index(drop=True)

    invalid_mask = (
        (df["sales"] <= 0)
        | (df["quantity"] <= 0)
        | ~df["discount"].between(0, 1)
        | (df["ship_date"] < df["order_date"])
    )
    invalid_rows = int(invalid_mask.sum())
    if invalid_rows:
        df = df.loc[~invalid_mask].copy()

    outlier_summary: dict[str, dict] = {}
    for column in ("sales", "profit"):
        lower, upper = iqr_bounds(df[column])
        flag_column = f"{column}_iqr_outlier"
        capped_column = f"{column}_capped"
        df[flag_column] = ~df[column].between(lower, upper)
        df[capped_column] = df[column].clip(lower=lower, upper=upper)
        outlier_summary[column] = {
            "lower_bound": round(lower, 4),
            "upper_bound": round(upper, 4),
            "count": int(df[flag_column].sum()),
            "method": "Retained original values; added IQR flag and capped copy.",
        }

    df["order_year"] = df["order_date"].dt.year
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["shipping_days"] = (df["ship_date"] - df["order_date"]).dt.days

    summary = {
        "source_rows": source_rows,
        "source_columns": source_columns,
        "clean_rows": int(len(df)),
        "clean_columns": int(df.shape[1]),
        "missing_before": missing_before,
        "missing_after": int(df.isna().sum().sum()),
        "duplicates_removed": duplicates_before,
        "invalid_rows_removed": invalid_rows,
        "outliers": outlier_summary,
        "date_range": [
            df["order_date"].min().date().isoformat(),
            df["order_date"].max().date().isoformat(),
        ],
    }
    return df, summary


def run_cleaning(input_path: Path = DEFAULT_INPUT, output_path: Path = DEFAULT_OUTPUT) -> dict:
    """Load, clean, save and summarize the dataset."""
    if not input_path.exists():
        raise FileNotFoundError(f"Raw dataset not found: {input_path}")
    raw = pd.read_csv(input_path)
    cleaned, summary = clean_superstore_dataframe(raw)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_path, index=False)
    print(
        f"Cleaning complete: {summary['source_rows']:,} -> "
        f"{summary['clean_rows']:,} rows; saved to {output_path}"
    )
    print(json.dumps(summary, indent=2))
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    try:
        run_cleaning(args.input, args.output)
        return 0
    except Exception as exc:
        print(f"Cleaning failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
