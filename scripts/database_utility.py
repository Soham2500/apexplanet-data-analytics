"""Create and query the project's SQLite database."""

from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv"
RAW_WORKBOOK = PROJECT_ROOT / "data" / "raw" / "sample_superstore_official.xls"
RETURNS_CSV = PROJECT_ROOT / "data" / "raw" / "returns.csv"
PEOPLE_CSV = PROJECT_ROOT / "data" / "raw" / "people.csv"
DB_PATH = PROJECT_ROOT / "database" / "superstore.db"


def create_database(
    data_path: Path = DATA_PATH,
    db_path: Path = DB_PATH,
    workbook_path: Path = RAW_WORKBOOK,
) -> dict:
    if not data_path.exists():
        raise FileNotFoundError(f"Cleaned dataset not found: {data_path}")
    orders = pd.read_csv(data_path, parse_dates=["order_date", "ship_date"])
    db_path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{db_path}")
    orders.to_sql("orders", engine, if_exists="replace", index=False)

    if RETURNS_CSV.exists() and PEOPLE_CSV.exists():
        returns = pd.read_csv(RETURNS_CSV)
        people = pd.read_csv(PEOPLE_CSV)
        returns.columns = ["returned", "order_id"]
        people.columns = ["person", "region"]
        returns.to_sql("returns", engine, if_exists="replace", index=False)
        people.to_sql("region_managers", engine, if_exists="replace", index=False)
    elif workbook_path.exists():
        returns = pd.read_excel(workbook_path, sheet_name="Returns")
        people = pd.read_excel(workbook_path, sheet_name="People")
        returns.columns = ["returned", "order_id"]
        people.columns = ["person", "region"]
        returns.to_sql("returns", engine, if_exists="replace", index=False)
        people.to_sql("region_managers", engine, if_exists="replace", index=False)

    with engine.begin() as connection:
        connection.exec_driver_sql(
            """
            CREATE VIEW IF NOT EXISTS customer_value AS
            SELECT customer_id, customer_name,
                   COUNT(DISTINCT order_id) AS order_count,
                   SUM(sales) AS total_sales,
                   SUM(profit) AS total_profit
            FROM orders
            GROUP BY customer_id, customer_name
            """
        )
        connection.exec_driver_sql(
            """
            CREATE VIEW IF NOT EXISTS monthly_performance AS
            SELECT substr(order_date, 1, 7) AS order_month,
                   SUM(sales) AS total_sales,
                   SUM(profit) AS total_profit,
                   COUNT(DISTINCT order_id) AS order_count
            FROM orders
            GROUP BY substr(order_date, 1, 7)
            """
        )

    return {
        "database": str(db_path),
        "orders": int(len(orders)),
        "customers": int(orders["customer_id"].nunique()),
        "products": int(orders["product_id"].nunique()),
    }


def read_query(sql: str, db_path: Path = DB_PATH) -> pd.DataFrame:
    if not db_path.exists():
        raise FileNotFoundError(f"Database not found: {db_path}")
    with sqlite3.connect(db_path) as connection:
        return pd.read_sql_query(sql, connection)


def execute_sql_file(path: Path, db_path: Path = DB_PATH) -> None:
    with sqlite3.connect(db_path) as connection:
        connection.executescript(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_PATH)
    parser.add_argument("--database", type=Path, default=DB_PATH)
    args = parser.parse_args()
    try:
        result = create_database(args.data, args.database)
        print(f"SQLite database ready: {result}")
        return 0
    except Exception as exc:
        print(f"Database creation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
