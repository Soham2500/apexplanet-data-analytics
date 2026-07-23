"""Verify that every required project artifact exists and is executable/readable."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import nbformat
import pandas as pd
from openpyxl import load_workbook
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DIRS = [
    "data/raw",
    "data/processed",
    "notebooks",
    "sql",
    "scripts",
    "database",
    "visualizations/task_1",
    "visualizations/task_3",
    "visualizations/task_4",
    "dashboards",
    "reports",
    "outputs",
    "recording",
    ".github/workflows",
]

REQUIRED_FILES = [
    "data/raw/superstore.csv",
    "data/raw/returns.csv",
    "data/raw/people.csv",
    "data/processed/superstore_cleaned.csv",
    "notebooks/task_1_eda.ipynb",
    "notebooks/task_2_sql_analysis.ipynb",
    "notebooks/task_3_visualization.ipynb",
    "notebooks/task_4_advanced_analytics.ipynb",
    "notebooks/task_5_final_pipeline.ipynb",
    "sql/create_database.sql",
    "sql/business_queries.sql",
    "sql/views_and_advanced_queries.sql",
    "scripts/clean_data.py",
    "scripts/database_utility.py",
    "scripts/generate_visualizations.py",
    "scripts/analytics_pipeline.py",
    "database/superstore.db",
    "dashboards/executive_dashboard.html",
    "dashboards/dashboard_app.py",
    "dashboards/dashboard_screenshot.png",
    "reports/task_1_insights.md",
    "reports/task_2_sql_results.md",
    "reports/task_4_model_results.md",
    "reports/final_executive_report.pdf",
    "reports/final_executive_report.md",
    "outputs/key_kpis.xlsx",
    "outputs/model_metrics.json",
    "outputs/pipeline_execution_log.txt",
    "README.md",
    "requirements.txt",
    ".gitignore",
    "LICENSE",
    "SUBMISSION_SUMMARY.md",
]


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)
    print(f"[FAIL] {message}")


def check_notebooks(errors: list[str]) -> None:
    for path in sorted((ROOT / "notebooks").glob("task_*.ipynb")):
        notebook = nbformat.read(path, as_version=4)
        code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
        if not code_cells:
            fail(f"{path.name}: no code cells", errors)
            continue
        unexecuted = [i for i, cell in enumerate(code_cells) if cell.execution_count is None]
        if unexecuted:
            fail(f"{path.name}: {len(unexecuted)} unexecuted code cells", errors)
        error_outputs = [
            output
            for cell in code_cells
            for output in cell.get("outputs", [])
            if output.get("output_type") == "error"
        ]
        if error_outputs:
            fail(f"{path.name}: contains {len(error_outputs)} execution errors", errors)
        else:
            print(f"[OK] {path.name}: executed without stored errors")


def main() -> int:
    errors: list[str] = []
    for relative in REQUIRED_DIRS:
        path = ROOT / relative
        if not path.is_dir():
            fail(f"Missing directory: {relative}", errors)
    for relative in REQUIRED_FILES:
        path = ROOT / relative
        if not path.is_file() or path.stat().st_size == 0:
            fail(f"Missing or empty file: {relative}", errors)

    cleaned_path = ROOT / "data" / "processed" / "superstore_cleaned.csv"
    if cleaned_path.exists():
        cleaned = pd.read_csv(cleaned_path)
        expected = {"order_id", "order_date", "sales", "profit", "sales_iqr_outlier"}
        missing = expected.difference(cleaned.columns)
        if missing:
            fail(f"Cleaned dataset missing columns: {sorted(missing)}", errors)
        elif cleaned.empty:
            fail("Cleaned dataset is empty", errors)
        else:
            print(f"[OK] Cleaned dataset: {len(cleaned):,} rows")

    db_path = ROOT / "database" / "superstore.db"
    if db_path.exists():
        try:
            with sqlite3.connect(db_path) as connection:
                count = connection.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
                connection.execute(
                    "SELECT category, SUM(sales) FROM orders GROUP BY category"
                ).fetchall()
            if count <= 0:
                fail("SQLite orders table is empty", errors)
            else:
                print(f"[OK] SQLite database: {count:,} order lines")
        except Exception as exc:
            fail(f"SQLite query failed: {exc}", errors)

    pngs = list((ROOT / "visualizations").rglob("*.png"))
    htmls = list((ROOT / "visualizations").rglob("*.html"))
    if len(pngs) < 10:
        fail(f"Expected at least 10 PNG visualizations; found {len(pngs)}", errors)
    if len(htmls) < 2:
        fail(f"Expected at least 2 interactive HTML visualizations; found {len(htmls)}", errors)
    print(f"[OK] Visualization outputs: {len(pngs)} PNG, {len(htmls)} HTML")

    try:
        workbook = load_workbook(ROOT / "outputs" / "key_kpis.xlsx", read_only=True)
        if "KPIs" not in workbook.sheetnames:
            fail("Excel output lacks KPIs sheet", errors)
        else:
            print(f"[OK] Excel output sheets: {workbook.sheetnames}")
    except Exception as exc:
        fail(f"Excel output invalid: {exc}", errors)

    try:
        metrics = json.loads(
            (ROOT / "outputs" / "model_metrics.json").read_text(encoding="utf-8")
        )
        model = metrics["profit_model"]
        for key in ("r2", "mae", "rmse"):
            if key not in model:
                fail(f"Model metric missing: {key}", errors)
        print("[OK] Model metrics JSON")
    except Exception as exc:
        fail(f"Model metrics invalid: {exc}", errors)

    try:
        report = PdfReader(ROOT / "reports" / "final_executive_report.pdf")
        if len(report.pages) != 2:
            fail(f"Final report must have 2 pages; found {len(report.pages)}", errors)
        else:
            print("[OK] Final executive report: 2 pages")
    except Exception as exc:
        fail(f"Final PDF invalid: {exc}", errors)

    check_notebooks(errors)
    if errors:
        print(f"\nVerification failed with {len(errors)} issue(s).")
        return 1
    print("\nVERIFICATION PASSED: all required deliverables are present and valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
