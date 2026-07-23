# ApexPlanet Data Analytics Internship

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
| Order lines | 10,194 |
| Total sales | $2,326,534.35 |
| Total profit | $292,296.81 |
| Profit margin | 12.56% |
| Orders | 5,111 |
| Customers | 804 |
| Products | 1,862 |
| Date range | 2023-01-03 to 2026-12-30 |

![Executive dashboard](dashboards/dashboard_screenshot.png)

## Key insights

1. **Technology** led category sales at **$839,893.28**.
2. **Technology** led category profit at **$146,543.38**.
3. **West** led regional sales at **$739,813.61**.
4. **Tables** was the weakest sub-category at **$-17,753.21** profit.
5. **2026-11** was the strongest sales month at **$118,454.51**.
6. Discount-profit correlation was **-0.219**;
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
- Selected clusters: **k=2**, silhouette
  **0.255**
- Profit regression: **R² 0.4893**, **MAE $61.68**,
  **RMSE $214.07**
- Moving-average forecast RMSE: **$23,874.51**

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
.venv\Scripts\activate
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
