# ApexPlanet Data Analytics Internship - Executive Report

**Soham Gaikwad**  
**B.Tech in Artificial Intelligence and Data Science**  
**ApexPlanet Software Pvt. Ltd.**

## Executive summary

The official Tableau Sample Superstore dataset was cleaned, loaded into SQLite, analyzed through Python and SQL, visualized in an interactive dashboard, and extended with statistical tests, time-series analysis, customer segmentation and a baseline profit model.

## Dataset and KPIs

- 10,194 transaction lines from 2023-01-03 to 2026-12-30
- Total sales: $2,326,534.35
- Total profit: $292,296.81
- Profit margin: 12.56%
- 5,111 orders and 804 customers

![Executive dashboard](../dashboards/dashboard_screenshot.png)

## Top five insights

1. Technology generated the most sales: $839,893.28.
2. Technology generated the most profit: $146,543.38.
3. West led regions with $739,813.61 in sales.
4. Tables was the weakest sub-category at $-17,753.21 profit.
5. Discount-profit correlation was -0.219; high discounts warrant closer controls.

## Recommendations

1. Add approval thresholds for high discounts and monitor post-discount margin.
2. Protect high-sales-category availability while favoring profitable product mix.
3. Review cumulative product and sub-category losses every month.

## Advanced analytics

- Customer segmentation selected 2 clusters (silhouette 0.255).
- Profit regression achieved R-squared 0.4893, MAE $61.68, RMSE $214.07.
- Moving-average forecast RMSE: $23,874.51.

## Technologies

Python, pandas, NumPy, Matplotlib, Seaborn, Plotly, SQLite, SQLAlchemy, SciPy, scikit-learn, statsmodels, Streamlit, openpyxl and GitHub Actions.
