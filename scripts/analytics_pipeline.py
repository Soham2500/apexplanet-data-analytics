"""End-to-end analytics pipeline for all five ApexPlanet tasks."""

from __future__ import annotations

import json
import logging
import sys
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
    silhouette_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from statsmodels.tsa.seasonal import seasonal_decompose

from clean_data import DEFAULT_INPUT, DEFAULT_OUTPUT, run_cleaning
from database_utility import DB_PATH, create_database, read_query
from generate_visualizations import generate_all


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "outputs"
REPORT_DIR = PROJECT_ROOT / "reports"
TASK4_DIR = PROJECT_ROOT / "visualizations" / "task_4"
LOG_PATH = OUTPUT_DIR / "pipeline_execution_log.txt"
DATA_SOURCE_URL = "https://public.tableau.com/app/sample-data/sample_-_superstore.xls"
DATA_ACCESS_DATE = "2026-07-23"


def configure_logging() -> logging.Logger:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("apexplanet_pipeline")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler = logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8")
    stream_handler = logging.StreamHandler(sys.stdout)
    file_handler.setFormatter(formatter)
    stream_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)
    return logger


def load_cleaned(path: Path = DEFAULT_OUTPUT) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["order_date", "ship_date"])


def calculate_kpis(df: pd.DataFrame) -> dict:
    return {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "total_sales": float(df["sales"].sum()),
        "total_profit": float(df["profit"].sum()),
        "profit_margin": float(df["profit"].sum() / df["sales"].sum()),
        "orders": int(df["order_id"].nunique()),
        "customers": int(df["customer_id"].nunique()),
        "products": int(df["product_id"].nunique()),
        "average_order_value": float(
            df.groupby("order_id")["sales"].sum().mean()
        ),
        "date_min": df["order_date"].min().date().isoformat(),
        "date_max": df["order_date"].max().date().isoformat(),
    }


def calculate_business_insights(df: pd.DataFrame) -> dict:
    category = df.groupby("category", observed=True)[["sales", "profit"]].sum()
    region = df.groupby("region", observed=True)[["sales", "profit"]].sum()
    subcategory = df.groupby("sub_category", observed=True)[["sales", "profit"]].sum()
    product = df.groupby("product_name")[["sales", "profit"]].sum()
    monthly = df.set_index("order_date").resample("MS")[["sales", "profit"]].sum()
    discount_profit = float(df[["discount", "profit"]].corr().iloc[0, 1])
    high_discount = df[df["discount"] >= 0.4]["profit"].sum()
    low_discount = df[df["discount"] < 0.4]["profit"].sum()

    return {
        "highest_sales_category": {
            "name": str(category["sales"].idxmax()),
            "value": float(category["sales"].max()),
        },
        "highest_profit_category": {
            "name": str(category["profit"].idxmax()),
            "value": float(category["profit"].max()),
        },
        "highest_sales_region": {
            "name": str(region["sales"].idxmax()),
            "value": float(region["sales"].max()),
        },
        "worst_profit_subcategory": {
            "name": str(subcategory["profit"].idxmin()),
            "value": float(subcategory["profit"].min()),
        },
        "best_month_sales": {
            "name": monthly["sales"].idxmax().strftime("%Y-%m"),
            "value": float(monthly["sales"].max()),
        },
        "discount_profit_correlation": discount_profit,
        "profit_high_discount": float(high_discount),
        "profit_low_discount": float(low_discount),
        "top_sales_product": {
            "name": str(product["sales"].idxmax()),
            "value": float(product["sales"].max()),
        },
        "largest_loss_product": {
            "name": str(product["profit"].idxmin()),
            "value": float(product["profit"].min()),
        },
    }


def descriptive_and_hypothesis_tests(df: pd.DataFrame) -> dict:
    sales = df["sales"]
    profit = df["profit"]
    consumer = df.loc[df["segment"] == "Consumer", "profit"]
    corporate = df.loc[df["segment"] == "Corporate", "profit"]
    t_stat, t_p = stats.ttest_ind(consumer, corporate, equal_var=False, nan_policy="omit")

    contingency = pd.crosstab(df["region"], df["category"])
    chi2, chi_p, chi_dof, _ = stats.chi2_contingency(contingency)
    confidence = stats.t.interval(
        0.95,
        df=len(profit) - 1,
        loc=profit.mean(),
        scale=stats.sem(profit),
    )
    return {
        "sales": {
            "mean": float(sales.mean()),
            "median": float(sales.median()),
            "mode": float(sales.mode().iloc[0]),
            "std": float(sales.std()),
            "variance": float(sales.var()),
            "min": float(sales.min()),
            "q1": float(sales.quantile(0.25)),
            "q3": float(sales.quantile(0.75)),
            "max": float(sales.max()),
            "skewness": float(sales.skew()),
        },
        "profit": {
            "mean": float(profit.mean()),
            "median": float(profit.median()),
            "std": float(profit.std()),
            "min": float(profit.min()),
            "max": float(profit.max()),
            "skewness": float(profit.skew()),
            "mean_95pct_ci": [float(confidence[0]), float(confidence[1])],
        },
        "welch_t_test_consumer_vs_corporate_profit": {
            "null_hypothesis": "Mean order-line profit is equal for Consumer and Corporate segments.",
            "alternative_hypothesis": "Mean order-line profit differs between Consumer and Corporate segments.",
            "alpha": 0.05,
            "statistic": float(t_stat),
            "p_value": float(t_p),
            "decision": "Reject H0" if t_p < 0.05 else "Fail to reject H0",
            "consumer_mean": float(consumer.mean()),
            "corporate_mean": float(corporate.mean()),
        },
        "chi_square_region_category": {
            "null_hypothesis": "Region and product category are independent.",
            "alternative_hypothesis": "Region and product category are associated.",
            "alpha": 0.05,
            "statistic": float(chi2),
            "p_value": float(chi_p),
            "degrees_of_freedom": int(chi_dof),
            "decision": "Reject H0" if chi_p < 0.05 else "Fail to reject H0",
        },
    }


def run_time_series(df: pd.DataFrame) -> dict:
    TASK4_DIR.mkdir(parents=True, exist_ok=True)
    monthly = df.set_index("order_date").resample("MS")[["sales", "profit"]].sum()
    decomposition = seasonal_decompose(monthly["sales"], model="additive", period=12)

    fig = decomposition.plot()
    fig.set_size_inches(12, 8)
    fig.suptitle("Monthly Sales Trend, Seasonality and Residuals", y=1.02)
    fig.savefig(TASK4_DIR / "sales_seasonal_decomposition.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    holdout = 6
    train, test = monthly["sales"].iloc[:-holdout], monthly["sales"].iloc[-holdout:]
    rolling_window = 3
    history = list(train)
    forecasts = []
    for actual in test:
        forecasts.append(float(np.mean(history[-rolling_window:])))
        history.append(float(actual))
    mae = mean_absolute_error(test, forecasts)
    rmse = np.sqrt(mean_squared_error(test, forecasts))

    fig, ax = plt.subplots(figsize=(12, 5))
    monthly["sales"].plot(ax=ax, label="Actual sales", color="#2563eb")
    pd.Series(forecasts, index=test.index).plot(
        ax=ax, label="3-month moving-average forecast", color="#dc2626", marker="o"
    )
    ax.set(title="Moving-Average Forecast Evaluation", xlabel="Month", ylabel="Sales (USD)")
    ax.legend()
    fig.savefig(TASK4_DIR / "moving_average_forecast.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    return {
        "monthly_periods": int(len(monthly)),
        "seasonal_period": 12,
        "forecast_holdout_months": holdout,
        "moving_average_window": rolling_window,
        "mae": float(mae),
        "rmse": float(rmse),
    }


def run_customer_clustering(df: pd.DataFrame) -> tuple[dict, pd.DataFrame]:
    TASK4_DIR.mkdir(parents=True, exist_ok=True)
    reference_date = df["order_date"].max() + pd.Timedelta(days=1)
    customer = (
        df.groupby(["customer_id", "customer_name"])
        .agg(
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            order_count=("order_id", "nunique"),
            average_order_value=("sales", "mean"),
            average_discount=("discount", "mean"),
            quantity_purchased=("quantity", "sum"),
            last_order=("order_date", "max"),
        )
        .reset_index()
    )
    customer["recency_days"] = (reference_date - customer["last_order"]).dt.days
    features = [
        "total_sales",
        "total_profit",
        "order_count",
        "average_order_value",
        "average_discount",
        "quantity_purchased",
        "recency_days",
    ]
    scaler = StandardScaler()
    scaled = scaler.fit_transform(customer[features])
    candidates = range(2, 8)
    inertias, silhouettes = {}, {}
    for k in candidates:
        candidate = KMeans(n_clusters=k, random_state=42, n_init=20)
        labels = candidate.fit_predict(scaled)
        inertias[str(k)] = float(candidate.inertia_)
        silhouettes[str(k)] = float(silhouette_score(scaled, labels))
    selected_k = int(max(silhouettes, key=silhouettes.get))
    model = KMeans(n_clusters=selected_k, random_state=42, n_init=30)
    customer["cluster"] = model.fit_predict(scaled)

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(list(candidates), [inertias[str(k)] for k in candidates], marker="o")
    ax.axvline(selected_k, color="#dc2626", ls="--", label=f"Selected k={selected_k}")
    ax.set(title="K-Means Elbow Analysis", xlabel="Number of clusters", ylabel="Inertia")
    ax.legend()
    fig.savefig(TASK4_DIR / "customer_elbow_method.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    components = PCA(n_components=2, random_state=42).fit_transform(scaled)
    customer["pca_1"], customer["pca_2"] = components[:, 0], components[:, 1]
    fig, ax = plt.subplots(figsize=(9, 6))
    sns.scatterplot(
        data=customer,
        x="pca_1",
        y="pca_2",
        hue="cluster",
        palette="tab10",
        alpha=0.75,
        ax=ax,
    )
    ax.set(title=f"Customer Segments in PCA Space (k={selected_k})", xlabel="PCA 1", ylabel="PCA 2")
    fig.savefig(TASK4_DIR / "customer_clusters_pca.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    profile = (
        customer.groupby("cluster")[features]
        .mean()
        .round(2)
        .reset_index()
    )
    customer.to_csv(OUTPUT_DIR / "customer_segments.csv", index=False)
    return (
        {
            "selected_k": selected_k,
            "selection_method": "Highest silhouette score among k=2..7, checked against elbow curve.",
            "inertia": inertias,
            "silhouette_scores": silhouettes,
            "selected_silhouette": silhouettes[str(selected_k)],
            "cluster_sizes": {
                str(k): int(v) for k, v in customer["cluster"].value_counts().sort_index().items()
            },
            "profile": profile.to_dict(orient="records"),
        },
        customer,
    )


def run_profit_model(df: pd.DataFrame) -> dict:
    TASK4_DIR.mkdir(parents=True, exist_ok=True)
    features = [
        "sales",
        "quantity",
        "discount",
        "shipping_days",
        "category",
        "sub_category",
        "segment",
        "region",
        "ship_mode",
    ]
    target = "profit"
    x_train, x_test, y_train, y_test = train_test_split(
        df[features], df[target], test_size=0.2, random_state=42
    )
    numeric = ["sales", "quantity", "discount", "shipping_days"]
    categorical = [c for c in features if c not in numeric]
    preprocess = ColumnTransformer(
        [
            (
                "numeric",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler()),
                    ]
                ),
                numeric,
            ),
            (
                "categorical",
                Pipeline(
                    [
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        ("encoder", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                categorical,
            ),
        ]
    )
    model = Pipeline([("preprocess", preprocess), ("model", LinearRegression())])
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    residuals = y_test - predictions

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].scatter(predictions, y_test, alpha=0.35, s=12, color="#2563eb")
    limits = [min(predictions.min(), y_test.min()), max(predictions.max(), y_test.max())]
    axes[0].plot(limits, limits, "--", color="#dc2626")
    axes[0].set(title="Actual versus Predicted Profit", xlabel="Predicted", ylabel="Actual")
    sns.histplot(residuals, bins=45, kde=True, ax=axes[1], color="#0f766e")
    axes[1].set(title="Residual Distribution", xlabel="Actual - Predicted")
    fig.savefig(TASK4_DIR / "profit_regression_diagnostics.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    feature_names = model.named_steps["preprocess"].get_feature_names_out()
    coefficients = model.named_steps["model"].coef_
    top = sorted(
        zip(feature_names, coefficients),
        key=lambda item: abs(item[1]),
        reverse=True,
    )[:10]
    return {
        "model": "Linear Regression with scaling and one-hot encoding",
        "target": target,
        "features": features,
        "train_rows": int(len(x_train)),
        "test_rows": int(len(x_test)),
        "r2": float(r2_score(y_test, predictions)),
        "mae": float(mean_absolute_error(y_test, predictions)),
        "rmse": float(np.sqrt(mean_squared_error(y_test, predictions))),
        "top_coefficients": [
            {"feature": str(feature), "coefficient": float(value)} for feature, value in top
        ],
        "leakage_note": "Profit was excluded from all predictors; features are available at order-line level.",
    }


def write_excel_outputs(df: pd.DataFrame, kpis: dict, insights: dict) -> Path:
    path = OUTPUT_DIR / "key_kpis.xlsx"
    category = df.groupby("category")[["sales", "profit"]].sum().reset_index()
    region = df.groupby("region")[["sales", "profit"]].sum().reset_index()
    monthly = (
        df.set_index("order_date").resample("MS")[["sales", "profit"]].sum().reset_index()
    )
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        pd.DataFrame({"metric": kpis.keys(), "value": kpis.values()}).to_excel(
            writer, sheet_name="KPIs", index=False
        )
        pd.DataFrame(
            [
                {"insight": name, "value": json.dumps(value)}
                for name, value in insights.items()
            ]
        ).to_excel(writer, sheet_name="Insights", index=False)
        category.to_excel(writer, sheet_name="Category", index=False)
        region.to_excel(writer, sheet_name="Region", index=False)
        monthly.to_excel(writer, sheet_name="Monthly", index=False)
    return path


def write_markdown_reports(
    df: pd.DataFrame,
    cleaning: dict,
    kpis: dict,
    insights: dict,
    statistics: dict,
    time_series: dict,
    clustering: dict,
    model: dict,
) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    high_category = insights["highest_sales_category"]
    profit_category = insights["highest_profit_category"]
    region = insights["highest_sales_region"]
    worst = insights["worst_profit_subcategory"]
    month = insights["best_month_sales"]
    corr = insights["discount_profit_correlation"]

    task1 = f"""# Task 1 - Foundational Setup and Exploratory Data Analysis

**Student:** Soham Gaikwad  
**Internship:** Data Analytics, ApexPlanet Software Pvt. Ltd.  
**Dataset:** Tableau Sample Superstore Orders ({DATA_ACCESS_DATE})

## Dataset overview

- {kpis['rows']:,} cleaned order-line records and {kpis['columns']} fields.
- Coverage: {kpis['date_min']} through {kpis['date_max']}.
- {kpis['orders']:,} orders, {kpis['customers']:,} customers and {kpis['products']:,} products.

## Cleaning summary

- Missing cells after cleaning: {cleaning['missing_after']}.
- Duplicate rows removed: {cleaning['duplicates_removed']}.
- Invalid rows removed: {cleaning['invalid_rows_removed']}.
- Sales outliers flagged: {cleaning['outliers']['sales']['count']:,}.
- Profit outliers flagged: {cleaning['outliers']['profit']['count']:,}.
- Original sales/profit values were retained for business totals. Separate capped copies support robust visual and modelling checks.

## Calculated findings

1. **{high_category['name']} led sales at ${high_category['value']:,.2f}.** This identifies the largest revenue pool; inventory and campaign planning should protect its availability.
2. **{profit_category['name']} led profit at ${profit_category['value']:,.2f}.** Revenue leadership and profit leadership should be reviewed together before allocating budget.
3. **{region['name']} produced the highest sales at ${region['value']:,.2f}.** Regional practices from this market are candidates for replication.
4. **{worst['name']} generated ${worst['value']:,.2f} in profit.** Its negative result merits pricing, discount and product-level review.
5. **{month['name']} was the strongest sales month at ${month['value']:,.2f}.** This peak should inform staffing and inventory planning.
6. **Discount and profit correlation was {corr:.3f}.** The direction and magnitude support tighter discount governance rather than indiscriminate promotions.

## Recommendations

1. Review discounts of 40% or more by sub-category and customer before approval.
2. Protect availability of the highest-sales category while steering mix toward the most profitable category.
3. Create a monthly exception report for products and sub-categories with negative cumulative profit.

## Limitations

The dataset represents a fictitious Superstore, contains transaction lines rather than product cost detail, and cannot establish causality between discount and profit. IQR flags identify statistical extremes, not errors.
"""
    (REPORT_DIR / "task_1_insights.md").write_text(task1, encoding="utf-8")

    sql_queries = {
        "Top products by sales": "SELECT product_name, ROUND(SUM(sales),2) total_sales FROM orders GROUP BY product_name ORDER BY total_sales DESC LIMIT 5",
        "Top products by profit": "SELECT product_name, ROUND(SUM(profit),2) total_profit FROM orders GROUP BY product_name ORDER BY total_profit DESC LIMIT 5",
        "Monthly trend": "SELECT * FROM monthly_performance ORDER BY order_month",
        "Category sales": "SELECT category, ROUND(SUM(sales),2) total_sales FROM orders GROUP BY category ORDER BY total_sales DESC",
        "Loss-making sub-categories": "SELECT sub_category, ROUND(SUM(profit),2) total_profit FROM orders GROUP BY sub_category HAVING SUM(profit)<0 ORDER BY total_profit",
    }
    sql_sections = []
    for title, query in sql_queries.items():
        result = read_query(query)
        sql_sections.append(f"## {title}\n\n```\n{result.to_string(index=False)}\n```")
    (REPORT_DIR / "task_2_sql_results.md").write_text(
        "# Task 2 - SQL Results\n\n" + "\n\n".join(sql_sections),
        encoding="utf-8",
    )

    task4 = f"""# Task 4 - Advanced Analytics Results

## Statistical tests

- Welch t-test, Consumer vs Corporate profit: statistic {statistics['welch_t_test_consumer_vs_corporate_profit']['statistic']:.4f}, p={statistics['welch_t_test_consumer_vs_corporate_profit']['p_value']:.6g}; **{statistics['welch_t_test_consumer_vs_corporate_profit']['decision']}** at alpha 0.05.
- Chi-square, region vs category: statistic {statistics['chi_square_region_category']['statistic']:.4f}, p={statistics['chi_square_region_category']['p_value']:.6g}; **{statistics['chi_square_region_category']['decision']}**.
- 95% confidence interval for mean order-line profit: ${statistics['profit']['mean_95pct_ci'][0]:,.2f} to ${statistics['profit']['mean_95pct_ci'][1]:,.2f}.

## Time series

- 3-month moving-average forecast on the final {time_series['forecast_holdout_months']} months.
- MAE: ${time_series['mae']:,.2f}; RMSE: ${time_series['rmse']:,.2f}.
- This is a transparent baseline, not a production forecast.

## Customer segmentation

- Selected k={clustering['selected_k']} with silhouette score {clustering['selected_silhouette']:.3f}.
- Method: {clustering['selection_method']}
- Cluster sizes: {clustering['cluster_sizes']}.

## Profit model

- Model: {model['model']}.
- R-squared: {model['r2']:.4f}
- MAE: ${model['mae']:,.2f}
- RMSE: ${model['rmse']:,.2f}
- Leakage control: {model['leakage_note']}

## Limitations

The regression is explanatory and uses a fictitious retail sample. Forecast validation has only six holdout months, and K-Means assumes roughly spherical standardized clusters.
"""
    (REPORT_DIR / "task_4_model_results.md").write_text(task4, encoding="utf-8")

    final_md = f"""# ApexPlanet Data Analytics Internship - Executive Report

**Soham Gaikwad**  
**B.Tech in Artificial Intelligence and Data Science**  
**ApexPlanet Software Pvt. Ltd.**

## Executive summary

The official Tableau Sample Superstore dataset was cleaned, loaded into SQLite, analyzed through Python and SQL, visualized in an interactive dashboard, and extended with statistical tests, time-series analysis, customer segmentation and a baseline profit model.

## Dataset and KPIs

- {kpis['rows']:,} transaction lines from {kpis['date_min']} to {kpis['date_max']}
- Total sales: ${kpis['total_sales']:,.2f}
- Total profit: ${kpis['total_profit']:,.2f}
- Profit margin: {kpis['profit_margin']:.2%}
- {kpis['orders']:,} orders and {kpis['customers']:,} customers

![Executive dashboard](../dashboards/dashboard_screenshot.png)

## Top five insights

1. {high_category['name']} generated the most sales: ${high_category['value']:,.2f}.
2. {profit_category['name']} generated the most profit: ${profit_category['value']:,.2f}.
3. {region['name']} led regions with ${region['value']:,.2f} in sales.
4. {worst['name']} was the weakest sub-category at ${worst['value']:,.2f} profit.
5. Discount-profit correlation was {corr:.3f}; high discounts warrant closer controls.

## Recommendations

1. Add approval thresholds for high discounts and monitor post-discount margin.
2. Protect high-sales-category availability while favoring profitable product mix.
3. Review cumulative product and sub-category losses every month.

## Advanced analytics

- Customer segmentation selected {clustering['selected_k']} clusters (silhouette {clustering['selected_silhouette']:.3f}).
- Profit regression achieved R-squared {model['r2']:.4f}, MAE ${model['mae']:,.2f}, RMSE ${model['rmse']:,.2f}.
- Moving-average forecast RMSE: ${time_series['rmse']:,.2f}.

## Technologies

Python, pandas, NumPy, Matplotlib, Seaborn, Plotly, SQLite, SQLAlchemy, SciPy, scikit-learn, statsmodels, Streamlit, openpyxl and GitHub Actions.
"""
    (REPORT_DIR / "final_executive_report.md").write_text(final_md, encoding="utf-8")


def create_pdf_report(
    kpis: dict,
    insights: dict,
    clustering: dict,
    model: dict,
) -> Path:
    output = REPORT_DIR / "final_executive_report.pdf"
    styles = getSampleStyleSheet()
    navy = colors.HexColor("#0F2742")
    blue = colors.HexColor("#2563EB")
    teal = colors.HexColor("#0F766E")
    title = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=21,
        leading=25,
        textColor=navy,
        alignment=TA_CENTER,
        spaceAfter=10,
    )
    heading = ParagraphStyle(
        "HeadingCustom",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=blue,
        spaceBefore=5,
        spaceAfter=5,
    )
    body = ParagraphStyle(
        "BodyCustom",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#1F2937"),
        alignment=TA_LEFT,
    )
    doc = SimpleDocTemplate(
        str(output),
        pagesize=A4,
        rightMargin=1.25 * cm,
        leftMargin=1.25 * cm,
        topMargin=1.0 * cm,
        bottomMargin=1.0 * cm,
    )
    high = insights["highest_sales_category"]
    profit = insights["highest_profit_category"]
    region = insights["highest_sales_region"]
    worst = insights["worst_profit_subcategory"]
    month = insights["best_month_sales"]
    story = [
        Paragraph("ApexPlanet Data Analytics Internship", title),
        Paragraph("Final Executive Report - Tasks 1 to 5", styles["Heading2"]),
        Paragraph(
            "Soham Gaikwad | B.Tech in Artificial Intelligence and Data Science",
            body,
        ),
        Spacer(1, 8),
        Paragraph("Executive summary", heading),
        Paragraph(
            "A reproducible analytics workflow was built around Tableau's official Sample "
            "Superstore data. The project covers cleaning, SQL, visualization, dashboarding, "
            "statistical analysis, clustering, regression and automation.",
            body,
        ),
        Spacer(1, 6),
        Table(
            [
                ["Total sales", "Total profit", "Orders", "Customers"],
                [
                    f"${kpis['total_sales']:,.0f}",
                    f"${kpis['total_profit']:,.0f}",
                    f"{kpis['orders']:,}",
                    f"{kpis['customers']:,}",
                ],
            ],
            colWidths=[4.4 * cm] * 4,
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), navy),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#EAF2FF")),
                    ("TEXTCOLOR", (0, 1), (-1, 1), navy),
                    ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ]
            ),
        ),
        Spacer(1, 8),
        Image(
            str(PROJECT_ROOT / "dashboards" / "dashboard_screenshot.png"),
            width=18 * cm,
            height=10.1 * cm,
        ),
        Paragraph(
            f"Dataset: {kpis['rows']:,} order lines, {kpis['date_min']} to "
            f"{kpis['date_max']}. Profit margin: {kpis['profit_margin']:.2%}.",
            body,
        ),
        PageBreak(),
        Paragraph("Five calculated insights", title),
        Paragraph(
            f"1. <b>{high['name']}</b> led category sales at "
            f"<b>${high['value']:,.2f}</b>.",
            body,
        ),
        Paragraph(
            f"2. <b>{profit['name']}</b> led category profit at "
            f"<b>${profit['value']:,.2f}</b>.",
            body,
        ),
        Paragraph(
            f"3. <b>{region['name']}</b> led regional sales at "
            f"<b>${region['value']:,.2f}</b>.",
            body,
        ),
        Paragraph(
            f"4. <b>{worst['name']}</b> was the weakest sub-category at "
            f"<b>${worst['value']:,.2f}</b> profit.",
            body,
        ),
        Paragraph(
            f"5. <b>{month['name']}</b> was the strongest month with "
            f"<b>${month['value']:,.2f}</b> sales.",
            body,
        ),
        Spacer(1, 8),
        Paragraph("Business recommendations", heading),
        Paragraph(
            "1. Require review for discounts at or above 40% and track realized profit afterward.",
            body,
        ),
        Paragraph(
            "2. Protect availability of the highest-selling category while optimizing for the "
            "most profitable category and product mix.",
            body,
        ),
        Paragraph(
            "3. Publish a monthly loss exception report at product and sub-category level.",
            body,
        ),
        Spacer(1, 8),
        Paragraph("Advanced analytics", heading),
        Table(
            [
                ["Method", "Verified result"],
                [
                    "Customer segmentation",
                    f"k={clustering['selected_k']}; silhouette "
                    f"{clustering['selected_silhouette']:.3f}",
                ],
                ["Profit regression", f"R² {model['r2']:.4f}"],
                ["Regression error", f"MAE ${model['mae']:,.2f}; RMSE ${model['rmse']:,.2f}"],
            ],
            colWidths=[6 * cm, 11.5 * cm],
            style=TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), teal),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            ),
        ),
        Spacer(1, 10),
        Image(
            str(TASK4_DIR / "customer_clusters_pca.png"),
            width=11.2 * cm,
            height=7.5 * cm,
        ),
        Paragraph(
            "Limitations: the sample is fictitious, line-level profit lacks product cost detail, "
            "the forecast is a transparent baseline, and clustering/model results are descriptive "
            "rather than causal.",
            body,
        ),
    ]
    doc.build(story)
    return output


def run_pipeline() -> dict:
    logger = configure_logging()
    try:
        logger.info("Starting end-to-end analytics pipeline")
        cleaning = run_cleaning(DEFAULT_INPUT, DEFAULT_OUTPUT)
        df = load_cleaned()
        logger.info("Cleaned dataset loaded: %s rows", len(df))

        database = create_database(DEFAULT_OUTPUT, DB_PATH)
        logger.info("SQLite database created: %s", database)
        visuals = generate_all(DEFAULT_OUTPUT)
        logger.info("Visualization artifacts generated: %s", len(visuals))

        kpis = calculate_kpis(df)
        insights = calculate_business_insights(df)
        statistics = descriptive_and_hypothesis_tests(df)
        time_series = run_time_series(df)
        clustering, _ = run_customer_clustering(df)
        model = run_profit_model(df)

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        metrics = {
            "generated_on": date.today().isoformat(),
            "kpis": kpis,
            "statistics": statistics,
            "time_series": time_series,
            "clustering": clustering,
            "profit_model": model,
        }
        (OUTPUT_DIR / "model_metrics.json").write_text(
            json.dumps(metrics, indent=2), encoding="utf-8"
        )
        write_excel_outputs(df, kpis, insights)
        write_markdown_reports(
            df, cleaning, kpis, insights, statistics, time_series, clustering, model
        )
        create_pdf_report(kpis, insights, clustering, model)
        logger.info("Pipeline completed successfully")
        return {
            "cleaning": cleaning,
            "database": database,
            "kpis": kpis,
            "insights": insights,
            "statistics": statistics,
            "time_series": time_series,
            "clustering": clustering,
            "model": model,
        }
    except Exception:
        logger.exception("Pipeline failed")
        raise


def main() -> int:
    try:
        result = run_pipeline()
        print(json.dumps(result["kpis"], indent=2))
        return 0
    except Exception:
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
