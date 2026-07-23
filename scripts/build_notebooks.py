"""Generate the five professional, executable internship notebooks."""

from pathlib import Path

import nbformat as nbf


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ROOT / "notebooks"


def markdown(text: str):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text: str):
    return nbf.v4.new_code_cell(text.strip())


def metadata() -> dict:
    return {
        "kernelspec": {
            "display_name": "ApexPlanet Data Analytics",
            "language": "python",
            "name": "apexplanet-data-analytics",
        },
        "language_info": {"name": "python", "version": "3"},
    }


def save(name: str, cells: list) -> None:
    notebook = nbf.v4.new_notebook(cells=cells, metadata=metadata())
    nbf.write(notebook, NOTEBOOKS / name)


def build_task1() -> None:
    cells = [
        markdown(
            """
# Task 1 - Foundational Setup and Exploratory Data Analysis

**Student:** Soham Gaikwad  
**Degree:** B.Tech in Artificial Intelligence and Data Science  
**Internship:** Data Analytics - ApexPlanet Software Pvt. Ltd.  
**Dataset:** Tableau Sample Superstore  

## Objective and problem statement

Build a reproducible data-cleaning and exploratory-analysis workflow that preserves truthful
business totals, identifies statistical extremes, and converts transaction data into
actionable sales and profit insights.
"""
        ),
        markdown(
            """
## Dataset source and description

The Orders sheet comes from Tableau Public's official **Sample Superstore Sales** workbook:
https://public.tableau.com/app/sample-data/sample_-_superstore.xls  
Accessed: **23 July 2026**.

Each row is an order line with order/ship dates, customer, product, geography, sales,
quantity, discount and profit.
"""
        ),
        code(
            """
from pathlib import Path
import sys
import pandas as pd
import numpy as np
from IPython.display import display, Image, Markdown

PROJECT_ROOT = Path.cwd().resolve().parent if Path.cwd().name == "notebooks" else Path.cwd().resolve()
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
from clean_data import clean_superstore_dataframe
from generate_visualizations import generate_task1_charts

RAW_PATH = PROJECT_ROOT / "data" / "raw" / "superstore.csv"
CLEAN_PATH = PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv"
raw = pd.read_csv(RAW_PATH)
print("Raw shape:", raw.shape)
print("Columns:", raw.columns.tolist())
display(raw.head())
display(raw.tail())
"""
        ),
        markdown("## Data types, DataFrame information and descriptive statistics"),
        code(
            """
display(raw.dtypes.to_frame("dtype"))
raw.info()
display(raw.describe(include="all").T)
"""
        ),
        markdown("## Missing values, duplicates and invalid-value preparation"),
        code(
            """
missing = raw.isna().sum().sort_values(ascending=False)
display(missing[missing > 0].to_frame("missing_values"))
print("Duplicate rows:", raw.duplicated().sum())
print("Raw date examples:", raw[["Order Date", "Ship Date"]].head().to_dict("records"))
"""
        ),
        markdown(
            """
## Cleaning strategy

- Convert labels to snake_case.
- Parse order and shipping dates.
- Use categorical dtype for repeated business dimensions.
- Fill text gaps with `Unknown` and numeric gaps with the median.
- Remove exact duplicates and genuinely invalid records only.
- Detect sales and profit outliers with Q1, Q3 and the 1.5×IQR rule.
- Retain original high-value orders because they may be genuine business events.
- Add outlier flags and capped copies for robust charts/modelling without changing official totals.
"""
        ),
        code(
            """
cleaned, cleaning_summary = clean_superstore_dataframe(raw)
CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
cleaned.to_csv(CLEAN_PATH, index=False)
display(pd.DataFrame({
    "before": [raw.shape[0], raw.shape[1], raw.isna().sum().sum(), raw.duplicated().sum()],
    "after": [cleaned.shape[0], cleaned.shape[1], cleaned.isna().sum().sum(), cleaned.duplicated().sum()],
}, index=["rows", "columns", "missing_cells", "duplicate_rows"]))
display(pd.DataFrame(cleaning_summary["outliers"]).T)
print("Cleaned dataset saved to:", CLEAN_PATH)
"""
        ),
        markdown("## Statistical summary after cleaning"),
        code(
            """
display(cleaned[["sales", "quantity", "discount", "profit", "shipping_days"]].describe().T)
display(cleaned[["sales", "profit"]].agg(["mean", "median", "std", "min", "max", "skew"]).T)
"""
        ),
        markdown("## Exploratory visualizations"),
        code(
            """
paths = generate_task1_charts(cleaned)
for path in paths:
    display(Markdown(f"### {path.stem.replace('_', ' ').title()}"))
    display(Image(filename=str(path), width=900))
"""
        ),
        code(
            """
category = cleaned.groupby("category")[["sales", "profit"]].sum()
region = cleaned.groupby("region")[["sales", "profit"]].sum()
sub = cleaned.groupby("sub_category")[["sales", "profit"]].sum()
monthly = cleaned.set_index("order_date").resample("MS")[["sales", "profit"]].sum()
product = cleaned.groupby("product_name")[["sales", "profit"]].sum()
corr = cleaned[["discount", "profit"]].corr().iloc[0, 1]

insights = [
    f"{category['sales'].idxmax()} led category sales at ${category['sales'].max():,.2f}; this is the largest revenue pool.",
    f"{category['profit'].idxmax()} led category profit at ${category['profit'].max():,.2f}; budget should consider profitability, not only sales.",
    f"{region['sales'].idxmax()} led regional sales at ${region['sales'].max():,.2f}; its commercial practices merit comparison with other regions.",
    f"{sub['profit'].idxmin()} was the weakest sub-category at ${sub['profit'].min():,.2f} profit; pricing and discount controls should be reviewed.",
    f"{monthly['sales'].idxmax():%Y-%m} was the peak sales month at ${monthly['sales'].max():,.2f}; it informs inventory and staffing plans.",
    f"Discount-profit correlation was {corr:.3f}; correlation is descriptive and does not prove causality.",
    f"The largest cumulative product loss came from {product['profit'].idxmin()} at ${product['profit'].min():,.2f}.",
]
display(Markdown("## Calculated insights\\n" + "\\n".join(f"{i+1}. {v}" for i, v in enumerate(insights))))
"""
        ),
        markdown(
            """
## Business recommendations

1. Require approval and post-promotion review for discounts at or above 40%.
2. Protect availability of the highest-sales category while steering mix toward profitable products.
3. Publish a monthly exception list for loss-making products and sub-categories.

## Limitations

The Superstore data is fictitious and transactional. It lacks explicit product cost,
marketing spend and inventory availability. Correlation does not establish causal effects,
and IQR outliers are unusual values rather than confirmed data errors.
"""
        ),
    ]
    save("task_1_eda.ipynb", cells)


def build_task2() -> None:
    cells = [
        markdown(
            """
# Task 2 - SQL for Data Extraction

**Student:** Soham Gaikwad  
**Internship:** Data Analytics - ApexPlanet Software Pvt. Ltd.

## Objective

Load the cleaned Sample Superstore dataset into SQLite, answer genuine business questions,
and demonstrate basic SQL, joins, subqueries, CTEs, views and window functions through
Python/SQL integration.
"""
        ),
        code(
            """
from pathlib import Path
import sys, sqlite3
import pandas as pd
from IPython.display import display, Markdown

PROJECT_ROOT = Path.cwd().resolve().parent if Path.cwd().name == "notebooks" else Path.cwd().resolve()
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
from database_utility import create_database, DB_PATH, read_query, execute_sql_file

result = create_database()
print(result)
execute_sql_file(PROJECT_ROOT / "sql" / "create_database.sql")
execute_sql_file(PROJECT_ROOT / "sql" / "views_and_advanced_queries.sql")
"""
        ),
        markdown("## Ten business questions and verified SQL results"),
        code(
            """
questions = [
("1. Which five products generate the most sales?",
 "SELECT product_name, ROUND(SUM(sales),2) total_sales FROM orders GROUP BY product_name ORDER BY total_sales DESC LIMIT 5"),
("2. Which five products generate the most profit?",
 "SELECT product_name, ROUND(SUM(profit),2) total_profit FROM orders GROUP BY product_name ORDER BY total_profit DESC LIMIT 5"),
("3. What is the monthly sales trend?",
 "SELECT order_month, ROUND(total_sales,2) total_sales FROM monthly_performance ORDER BY order_month"),
("4. What is the monthly profit trend?",
 "SELECT order_month, ROUND(total_profit,2) total_profit FROM monthly_performance ORDER BY order_month"),
("5. How do sales compare by category?",
 "SELECT category, ROUND(SUM(sales),2) total_sales FROM orders GROUP BY category ORDER BY total_sales DESC"),
("6. Which sub-categories produce cumulative losses?",
 "SELECT sub_category, ROUND(SUM(profit),2) total_profit FROM orders GROUP BY sub_category HAVING SUM(profit)<0 ORDER BY total_profit"),
("7. How do sales compare by region?",
 "SELECT region, ROUND(SUM(sales),2) total_sales FROM orders GROUP BY region ORDER BY total_sales DESC"),
("8. How can customers be segmented by spend?",
 "SELECT customer_name,total_sales,CASE WHEN total_sales>=10000 THEN 'High value' WHEN total_sales>=5000 THEN 'Medium value' ELSE 'Standard value' END value_segment FROM customer_value ORDER BY total_sales DESC LIMIT 20"),
("9. Who are the highest-value customers?",
 "SELECT customer_name,ROUND(total_sales,2) total_sales,order_count FROM customer_value ORDER BY total_sales DESC LIMIT 10"),
("10. Which categories or products produce losses?",
 "SELECT product_name,ROUND(SUM(profit),2) total_profit FROM orders GROUP BY product_name HAVING SUM(profit)<0 ORDER BY total_profit LIMIT 10"),
]
query_results = {}
for question, sql in questions:
    display(Markdown(f"### {question}\\n```sql\\n{sql}\\n```"))
    result = read_query(sql)
    query_results[question] = result
    display(result.head(20))
"""
        ),
        markdown("## JOIN demonstrations"),
        code(
            """
left_join = read_query('''
SELECT o.region, rm.person AS regional_manager, ROUND(SUM(o.sales),2) total_sales
FROM orders o LEFT JOIN region_managers rm ON o.region=rm.region
GROUP BY o.region, rm.person ORDER BY total_sales DESC
''')
inner_join = read_query('''
SELECT o.region, COUNT(DISTINCT o.order_id) returned_orders
FROM orders o INNER JOIN returns r ON o.order_id=r.order_id
WHERE lower(r.returned)='yes' GROUP BY o.region ORDER BY returned_orders DESC
''')
display(Markdown("**LEFT JOIN - region managers and sales**")); display(left_join)
display(Markdown("**INNER JOIN - returned orders by region**")); display(inner_join)
"""
        ),
        markdown("## CTEs and window functions"),
        code(
            """
advanced = read_query('''
WITH monthly AS (
 SELECT substr(order_date,1,7) order_month, SUM(sales) total_sales
 FROM orders GROUP BY substr(order_date,1,7)
)
SELECT order_month, ROUND(total_sales,2) total_sales,
       ROUND(LAG(total_sales) OVER(ORDER BY order_month),2) previous_sales,
       ROUND(LEAD(total_sales) OVER(ORDER BY order_month),2) next_sales,
       RANK() OVER(ORDER BY total_sales DESC) sales_rank
FROM monthly ORDER BY order_month
''')
display(advanced)
"""
        ),
        code(
            """
top_sales = query_results[questions[0][0]].iloc[0]
top_profit = query_results[questions[1][0]].iloc[0]
loss = query_results[questions[-1][0]].iloc[0]
display(Markdown(f'''
## Conclusions

- **{top_sales['product_name']}** is the highest-sales product at **${top_sales['total_sales']:,.2f}**.
- **{top_profit['product_name']}** is the highest-profit product at **${top_profit['total_profit']:,.2f}**.
- The largest cumulative product loss in the loss query is **{loss['product_name']}** at **${loss['total_profit']:,.2f}**.
- The reusable `customer_value`, `monthly_performance`, and `category_performance` views support repeatable analysis.
'''))
"""
        ),
    ]
    save("task_2_sql_analysis.ipynb", cells)


def build_task3() -> None:
    cells = [
        markdown(
            """
# Task 3 - Data Visualization and Dashboarding

**Student:** Soham Gaikwad  
**Internship:** Data Analytics - ApexPlanet Software Pvt. Ltd.

## Objective

Create readable static and interactive visualizations and a filterable executive dashboard
covering KPIs, trends, categories, regions, customers/products and geographic detail.
"""
        ),
        code(
            """
from pathlib import Path
import sys
import pandas as pd
from IPython.display import display, Image, IFrame, Markdown

PROJECT_ROOT = Path.cwd().resolve().parent if Path.cwd().name == "notebooks" else Path.cwd().resolve()
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
from generate_visualizations import generate_all

df = pd.read_csv(PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv", parse_dates=["order_date","ship_date"])
artifacts = generate_all()
print(f"Generated {len(artifacts)} artifacts")
"""
        ),
        markdown("## Matplotlib, Seaborn and dashboard exports"),
        code(
            """
for path in [
    PROJECT_ROOT / "visualizations" / "task_1" / "monthly_sales_profit_trend.png",
    PROJECT_ROOT / "visualizations" / "task_1" / "correlation_heatmap.png",
    PROJECT_ROOT / "visualizations" / "task_3" / "metric_pairplot.png",
    PROJECT_ROOT / "dashboards" / "dashboard_screenshot.png",
]:
    display(Markdown(f"### {path.stem.replace('_',' ').title()}"))
    display(Image(filename=str(path), width=950))
"""
        ),
        markdown(
            """
The line charts expose seasonality and growth; the heatmap summarizes linear relationships;
the pairplot surfaces distribution and relationship structure; and the dashboard combines
four KPIs with 6 analytical views in one executive layout.
"""
        ),
        markdown("## Interactive Plotly visualization"),
        code(
            """
display(IFrame(
    src=str(PROJECT_ROOT / "visualizations" / "task_3" / "interactive_monthly_performance.html"),
    width=950, height=600
))
"""
        ),
        markdown(
            """
## Streamlit dashboard

Run from the project root:

```bash
streamlit run dashboards/dashboard_app.py
```

Filters cover date, region, segment and category. The dashboard updates total sales, total
profit, order count, customer count, monthly trend, category and regional performance, top
products, geographic ranking and sales-profit-discount relationships.

Power BI Desktop was not installed on the verified system. No fake `.pbix` file was created;
the browser-based dashboard is fully reproducible from the repository.
"""
        ),
    ]
    save("task_3_visualization.ipynb", cells)


def build_task4() -> None:
    cells = [
        markdown(
            """
# Task 4 - Advanced Analytics

**Student:** Soham Gaikwad  
**Internship:** Data Analytics - ApexPlanet Software Pvt. Ltd.

This notebook covers descriptive statistics, hypothesis tests, time-series decomposition,
moving-average forecasting, customer segmentation and a leakage-controlled baseline
profit regression.
"""
        ),
        code(
            """
from pathlib import Path
import sys, json
import pandas as pd
from IPython.display import display, Image, Markdown

PROJECT_ROOT = Path.cwd().resolve().parent if Path.cwd().name == "notebooks" else Path.cwd().resolve()
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
from analytics_pipeline import (
    descriptive_and_hypothesis_tests, run_time_series,
    run_customer_clustering, run_profit_model
)
df = pd.read_csv(PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv", parse_dates=["order_date","ship_date"])
"""
        ),
        markdown("## Part A - Descriptive statistics and confidence interval"),
        code(
            """
statistics = descriptive_and_hypothesis_tests(df)
display(pd.Series(statistics["sales"], name="sales").to_frame())
display(pd.Series(statistics["profit"], name="profit").to_frame())
"""
        ),
        markdown(
            """
## Part B - Hypothesis testing

**Welch independent t-test**

- H0: Consumer and Corporate mean order-line profit are equal.
- H1: The means differ.
- Alpha: 0.05.

**Chi-square test**

- H0: Region and category are independent.
- H1: They are associated.
- Alpha: 0.05.
"""
        ),
        code(
            """
display(pd.DataFrame(statistics["welch_t_test_consumer_vs_corporate_profit"], index=["result"]).T)
display(pd.DataFrame(statistics["chi_square_region_category"], index=["result"]).T)
"""
        ),
        markdown("## Part C - Time-series decomposition and moving-average forecast"),
        code(
            """
time_series = run_time_series(df)
display(pd.Series(time_series, name="value").to_frame())
display(Image(filename=str(PROJECT_ROOT / "visualizations" / "task_4" / "sales_seasonal_decomposition.png"), width=900))
display(Image(filename=str(PROJECT_ROOT / "visualizations" / "task_4" / "moving_average_forecast.png"), width=900))
"""
        ),
        markdown(
            """
The three-month moving average is a transparent baseline. It captures local level but not
promotions, holidays, autocorrelated errors or changing seasonality, so it is not presented
as a production forecast.
"""
        ),
        markdown("## Part D - Customer segmentation"),
        code(
            """
clustering, customer_segments = run_customer_clustering(df)
display(pd.Series({
    "selected_k": clustering["selected_k"],
    "silhouette": clustering["selected_silhouette"],
    "method": clustering["selection_method"],
}).to_frame("result"))
display(pd.DataFrame(clustering["profile"]))
display(Image(filename=str(PROJECT_ROOT / "visualizations" / "task_4" / "customer_elbow_method.png"), width=800))
display(Image(filename=str(PROJECT_ROOT / "visualizations" / "task_4" / "customer_clusters_pca.png"), width=800))
"""
        ),
        markdown(
            """
Cluster recommendations should be based on the displayed profiles: protect high-value
customers, reactivate high-recency customers, review unprofitable high-discount clusters,
and use low-order-frequency groups for nurture campaigns.
"""
        ),
        markdown("## Part E - Basic predictive model"),
        code(
            """
model = run_profit_model(df)
display(pd.Series({k:v for k,v in model.items() if k not in ["features","top_coefficients"]}).to_frame("result"))
display(pd.DataFrame(model["top_coefficients"]))
display(Image(filename=str(PROJECT_ROOT / "visualizations" / "task_4" / "profit_regression_diagnostics.png"), width=900))

metrics = {
    "statistics": statistics,
    "time_series": time_series,
    "clustering": clustering,
    "profit_model": model,
}
(PROJECT_ROOT / "outputs" / "model_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
"""
        ),
        markdown(
            """
## Model interpretation and limitations

Profit is excluded from the predictors, preventing direct target leakage. Sales, quantity,
discount, shipping days and business categories are encoded through a preprocessing pipeline.
The test-set R², MAE and RMSE above are the actual calculated scores. Linear regression is a
baseline; nonlinear pricing and cost relationships may require tree-based models and richer
cost data.
"""
        ),
    ]
    save("task_4_advanced_analytics.ipynb", cells)


def build_task5() -> None:
    cells = [
        markdown(
            """
# Task 5 - Final Report, Automation and Presentation

**Student:** Soham Gaikwad  
**Internship:** Data Analytics - ApexPlanet Software Pvt. Ltd.

## Objective

Demonstrate the complete reproducible pipeline: raw-data validation, cleaning, SQLite load,
KPI and SQL analysis, visualization generation, advanced analytics, Excel export, logging
and final executive reporting.
"""
        ),
        code(
            """
from pathlib import Path
import sys, json, subprocess
import pandas as pd
from IPython.display import display, Image, Markdown

PROJECT_ROOT = Path.cwd().resolve().parent if Path.cwd().name == "notebooks" else Path.cwd().resolve()
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
from analytics_pipeline import run_pipeline

result = run_pipeline()
display(pd.Series(result["kpis"], name="value").to_frame())
"""
        ),
        markdown("## Automated deliverables"),
        code(
            """
deliverables = [
    PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv",
    PROJECT_ROOT / "database" / "superstore.db",
    PROJECT_ROOT / "outputs" / "key_kpis.xlsx",
    PROJECT_ROOT / "outputs" / "model_metrics.json",
    PROJECT_ROOT / "outputs" / "pipeline_execution_log.txt",
    PROJECT_ROOT / "dashboards" / "executive_dashboard.html",
    PROJECT_ROOT / "dashboards" / "dashboard_screenshot.png",
    PROJECT_ROOT / "reports" / "final_executive_report.md",
    PROJECT_ROOT / "reports" / "final_executive_report.pdf",
]
display(pd.DataFrame({
    "artifact": [str(p.relative_to(PROJECT_ROOT)) for p in deliverables],
    "exists": [p.exists() for p in deliverables],
    "size_bytes": [p.stat().st_size if p.exists() else 0 for p in deliverables],
}))
"""
        ),
        markdown("## Executive dashboard and final results"),
        code(
            """
display(Image(filename=str(PROJECT_ROOT / "dashboards" / "dashboard_screenshot.png"), width=1000))
display(Markdown(f'''
- Total sales: **${result["kpis"]["total_sales"]:,.2f}**
- Total profit: **${result["kpis"]["total_profit"]:,.2f}**
- Orders: **{result["kpis"]["orders"]:,}**
- Customers: **{result["kpis"]["customers"]:,}**
- Selected customer clusters: **{result["clustering"]["selected_k"]}**
- Regression R²: **{result["model"]["r2"]:.4f}**
'''))
"""
        ),
        markdown(
            """
## Automation

The command-line workflow is:

```bash
python scripts/clean_data.py
python scripts/database_utility.py
python scripts/generate_visualizations.py
python scripts/analytics_pipeline.py
python scripts/verify_project.py
```

The GitHub Actions workflow installs dependencies, runs cleaning and analytics, executes all
notebooks in order, and fails if verification detects missing outputs or notebook errors.
"""
        ),
    ]
    save("task_5_final_pipeline.ipynb", cells)


def main() -> None:
    NOTEBOOKS.mkdir(parents=True, exist_ok=True)
    build_task1()
    build_task2()
    build_task3()
    build_task4()
    build_task5()
    print("Generated five notebooks.")


if __name__ == "__main__":
    main()
