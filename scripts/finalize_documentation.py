"""Create README, submission checklist and recording scripts from calculated outputs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from analytics_pipeline import calculate_business_insights, calculate_kpis


ROOT = Path(__file__).resolve().parents[1]
RECORDING = ROOT / "recording"


def main() -> None:
    df = pd.read_csv(
        ROOT / "data" / "processed" / "superstore_cleaned.csv",
        parse_dates=["order_date", "ship_date"],
    )
    kpis = calculate_kpis(df)
    insights = calculate_business_insights(df)
    metrics = json.loads(
        (ROOT / "outputs" / "model_metrics.json").read_text(encoding="utf-8")
    )
    model = metrics["profit_model"]
    clusters = metrics["clustering"]
    forecast = metrics["time_series"]

    high = insights["highest_sales_category"]
    profit = insights["highest_profit_category"]
    region = insights["highest_sales_region"]
    worst = insights["worst_profit_subcategory"]
    month = insights["best_month_sales"]

    readme = f"""# ApexPlanet Data Analytics Internship

Complete five-task analytics project by **Soham Gaikwad**, B.Tech in Artificial
Intelligence and Data Science at Priyadarshini College of Engineering, Nagpur.

## Project objective

Build a reproducible pipeline for data cleaning, exploratory analysis, SQL extraction,
visualization, dashboarding, statistical testing, time-series analysis, customer
segmentation, predictive modelling and executive reporting.

## Dataset

**Tableau Sample Superstore Sales** - Orders, People and Returns sheets.  
Official source: https://public.tableau.com/app/sample-data/sample_-_superstore.xls  
Accessed: **23 July 2026**. Tableau describes Superstore as fictitious product, customer,
sales and profit data for identifying improvement areas.

The original workbook is preserved at
`data/raw/sample_superstore_official.xls`; its Orders sheet is stored as
`data/raw/superstore.csv` for reproducible Python and CI execution.

## Verified KPIs

| Metric | Result |
|---|---:|
| Order lines | {kpis['rows']:,} |
| Total sales | ${kpis['total_sales']:,.2f} |
| Total profit | ${kpis['total_profit']:,.2f} |
| Profit margin | {kpis['profit_margin']:.2%} |
| Orders | {kpis['orders']:,} |
| Customers | {kpis['customers']:,} |
| Products | {kpis['products']:,} |
| Date range | {kpis['date_min']} to {kpis['date_max']} |

![Executive dashboard](dashboards/dashboard_screenshot.png)

## Key insights

1. **{high['name']}** led category sales at **${high['value']:,.2f}**.
2. **{profit['name']}** led category profit at **${profit['value']:,.2f}**.
3. **{region['name']}** led regional sales at **${region['value']:,.2f}**.
4. **{worst['name']}** was the weakest sub-category at **${worst['value']:,.2f}** profit.
5. **{month['name']}** was the strongest sales month at **${month['value']:,.2f}**.
6. Discount-profit correlation was **{insights['discount_profit_correlation']:.3f}**;
   this is descriptive and does not prove causality.

## Tasks and deliverables

### Task 1 - Foundational setup and EDA

- [`task_1_eda.ipynb`](notebooks/task_1_eda.ipynb)
- [`clean_data.py`](scripts/clean_data.py)
- [`superstore_cleaned.csv`](data/processed/superstore_cleaned.csv)
- [Task 1 findings](reports/task_1_insights.md)

### Task 2 - SQL for data extraction

- [`task_2_sql_analysis.ipynb`](notebooks/task_2_sql_analysis.ipynb)
- [SQL query files](sql/)
- [`superstore.db`](database/superstore.db)
- [SQL results](reports/task_2_sql_results.md)

### Task 3 - Visualization and dashboarding

- [`task_3_visualization.ipynb`](notebooks/task_3_visualization.ipynb)
- [Interactive HTML dashboard](dashboards/executive_dashboard.html)
- [`dashboard_app.py`](dashboards/dashboard_app.py)
- [Exported visualizations](visualizations/task_3/)

### Task 4 - Advanced analytics

- [`task_4_advanced_analytics.ipynb`](notebooks/task_4_advanced_analytics.ipynb)
- Selected clusters: **k={clusters['selected_k']}**, silhouette
  **{clusters['selected_silhouette']:.3f}**
- Profit regression: **R² {model['r2']:.4f}**, **MAE ${model['mae']:,.2f}**,
  **RMSE ${model['rmse']:,.2f}**
- Moving-average forecast RMSE: **${forecast['rmse']:,.2f}**

### Task 5 - Final pipeline and report

- [`task_5_final_pipeline.ipynb`](notebooks/task_5_final_pipeline.ipynb)
- [`analytics_pipeline.py`](scripts/analytics_pipeline.py)
- [Two-page final report](reports/final_executive_report.pdf)
- [KPI workbook](outputs/key_kpis.xlsx)
- [Execution log](outputs/pipeline_execution_log.txt)
- [GitHub Actions workflow](.github/workflows/analytics_pipeline.yml)

## Repository structure

```text
data/           raw and processed datasets
notebooks/      five executed task notebooks
sql/            schema, business queries, views and advanced SQL
scripts/        cleaning, database, visualization, analytics and verification
database/       SQLite database
visualizations/ exported PNG and interactive HTML charts
dashboards/     Streamlit app, portable HTML dashboard and screenshot
reports/        task findings and final two-page report
outputs/        Excel KPIs, model metrics and execution log
recording/      five narration scripts and recording checklist
.github/        reproducible CI workflow
```

## Technologies

Python, pandas, NumPy, Matplotlib, Seaborn, Plotly, SQLite, SQLAlchemy, SciPy,
scikit-learn, statsmodels, Streamlit, openpyxl, Jupyter, ReportLab and GitHub Actions.

## Installation

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

On macOS/Linux, activate with `source .venv/bin/activate`.

## Execution order

```bash
python scripts/clean_data.py
python scripts/database_utility.py
python scripts/generate_visualizations.py
python scripts/analytics_pipeline.py
jupyter notebook
python scripts/verify_project.py
```

Run notebooks in numerical order from Task 1 through Task 5.

## Interactive dashboard

```bash
streamlit run dashboards/dashboard_app.py
```

Filters cover date, region, segment and category.

## Cleaning approach

Column labels are normalized, dates parsed, categories typed, missing values handled,
duplicates removed and invalid values checked. Sales and profit IQR outliers are flagged.
Original values remain intact for truthful business totals; capped copies support robust
charts and modelling.

## Limitations

This is a fictitious retail sample, not current operating data. It lacks product-cost,
inventory and campaign-spend detail. Statistical relationships are not causal. The moving
average is a baseline forecast, and the linear regression is not a production pricing model.

## Author

**Soham Gaikwad**  
B.Tech in Artificial Intelligence and Data Science  
Priyadarshini College of Engineering, Nagpur  
Data Analytics Intern - ApexPlanet Software Pvt. Ltd.
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    submission = """# Submission Summary

- [x] Task 1 completed
- [x] Task 2 completed
- [x] Task 3 completed
- [x] Task 4 completed
- [x] Task 5 completed
- [x] All notebooks executed without stored errors
- [x] Cleaning, database, visualization and analytics scripts verified
- [x] Final two-page PDF report generated
- [x] Streamlit and portable HTML dashboards generated
- [ ] GitHub repository URL: pending publication
- [ ] Final commit hash: pending publication
- [ ] Release/tag: v1.0.0 pending publication
- [ ] Five screen recordings captured

## Planned recording filenames

1. `Soham_Gaikwad_ApexPlanet_Task1_EDA.mp4`
2. `Soham_Gaikwad_ApexPlanet_Task2_SQL.mp4`
3. `Soham_Gaikwad_ApexPlanet_Task3_Dashboard.mp4`
4. `Soham_Gaikwad_ApexPlanet_Task4_Analytics.mp4`
5. `Soham_Gaikwad_ApexPlanet_Task5_Final_Project.mp4`

## Manual/optional step

Power BI Desktop was not installed. No fake PBIX file was created. The required functional
browser dashboard is implemented with Streamlit and Plotly.

## Publication boundaries

This project must not be posted to LinkedIn or submitted through the ApexPlanet portal under
the current instruction set.
"""
    (ROOT / "SUBMISSION_SUMMARY.md").write_text(submission, encoding="utf-8")

    RECORDING.mkdir(parents=True, exist_ok=True)
    common = """Before recording: close unrelated tabs, hide notifications, zoom to readable
text, clear the terminal, open only the project files, then press **Windows + Alt + R**.
Do not show credentials, email, tokens, autofill, OTPs or unrelated windows.
"""
    scripts = {
        "VIDEO_SCRIPT_TASK_1.md": f"""# Task 1 Recording Script

{common}

## Introduction

"Hello, I am Soham Gaikwad. This is Task 1 of my Data Analytics Internship at
ApexPlanet Software Pvt. Ltd."

## Demonstration sequence

1. Show the repository structure and official raw Tableau workbook.
2. Open `task_1_eda.ipynb` and run it from top to bottom.
3. Explain the {kpis['rows']:,} rows, missing/duplicate checks and date conversion.
4. Show the IQR method and explain why originals were retained while flags/capped copies were added.
5. Show histograms, boxplots, category, region, trend, correlation and product charts.
6. State: {high['name']} led sales at ${high['value']:,.2f}; {worst['name']} produced
   ${worst['value']:,.2f} profit.
7. Show `superstore_cleaned.csv` and Task 1 report.
""",
        "VIDEO_SCRIPT_TASK_2.md": f"""# Task 2 Recording Script

{common}

## Introduction

"This is Task 2: SQL for Data Extraction."

## Demonstration sequence

1. Show `superstore.db` and the three SQL files.
2. Execute `task_2_sql_analysis.ipynb`.
3. Demonstrate SELECT, WHERE, ORDER BY, LIMIT, GROUP BY and HAVING.
4. Show LEFT JOIN to regional managers and INNER JOIN to returned orders.
5. Show the CTE plus ROW_NUMBER, RANK, LAG and LEAD examples.
6. Explain the top-products, monthly-trend, customer-value and loss queries.
7. Show `reports/task_2_sql_results.md`.
""",
        "VIDEO_SCRIPT_TASK_3.md": f"""# Task 3 Recording Script

{common}

## Introduction

"This is Task 3: Data Visualization and Dashboarding."

## Demonstration sequence

1. Execute `task_3_visualization.ipynb`.
2. Show the Matplotlib, Seaborn and Plotly exports.
3. Open `executive_dashboard.html`.
4. Run `streamlit run dashboards/dashboard_app.py`.
5. Demonstrate date, region, segment and category filters.
6. Point out total sales ${kpis['total_sales']:,.2f}, total profit
   ${kpis['total_profit']:,.2f}, {kpis['orders']:,} orders and {kpis['customers']:,} customers.
7. Show monthly trend, category, region, product and state visuals.
""",
        "VIDEO_SCRIPT_TASK_4.md": f"""# Task 4 Recording Script

{common}

## Introduction

"This is Task 4: Advanced Analytics."

## Demonstration sequence

1. Execute `task_4_advanced_analytics.ipynb`.
2. Explain descriptive statistics and the 95% confidence interval.
3. Show the Welch t-test and chi-square decisions with their actual p-values.
4. Show seasonal decomposition and the moving-average forecast (RMSE ${forecast['rmse']:,.2f}).
5. Show the elbow curve and selected k={clusters['selected_k']} with silhouette
   {clusters['selected_silhouette']:.3f}.
6. Show PCA customer clusters and profile recommendations.
7. Explain the leakage-controlled linear model: R² {model['r2']:.4f},
   MAE ${model['mae']:,.2f}, RMSE ${model['rmse']:,.2f}.
""",
        "VIDEO_SCRIPT_TASK_5.md": f"""# Task 5 Recording Script

{common}

## Introduction

"This is Task 5: Final Report, Automation and Presentation."

## Demonstration sequence

1. Run `python scripts/analytics_pipeline.py`.
2. Show the cleaned CSV, SQLite database, visualizations and KPI workbook.
3. Open `pipeline_execution_log.txt`.
4. Open the two-page `final_executive_report.pdf`.
5. Show the GitHub Actions workflow.
6. Execute `python scripts/verify_project.py` and show the passing result.
7. Show the public GitHub repository, final commit and v1.0.0 tag after publication.
""",
    }
    for name, content in scripts.items():
        (RECORDING / name).write_text(content, encoding="utf-8")

    checklist = """# Recording Checklist

For each of Tasks 1-5:

- [ ] Close unrelated browser tabs and applications.
- [ ] Hide private notifications.
- [ ] Increase editor/notebook/terminal text size.
- [ ] Clear the terminal.
- [ ] Open only the files listed in the task script.
- [ ] Press `Windows + Alt + R` and confirm recording started.
- [ ] Execute the notebook or script live.
- [ ] Move slowly through outputs and calculated findings.
- [ ] Avoid credentials, email, tokens, OTPs and autofill.
- [ ] Press `Windows + Alt + R` to stop.
- [ ] Play the resulting MP4 and verify video, audio and readability.
- [ ] Rename using the professional task filename.
"""
    (RECORDING / "RECORDING_CHECKLIST.md").write_text(checklist, encoding="utf-8")
    print("Documentation and recording scripts finalized.")


if __name__ == "__main__":
    main()
