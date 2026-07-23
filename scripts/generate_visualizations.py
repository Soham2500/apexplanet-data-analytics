"""Generate reusable Task 1, Task 3 and dashboard visualizations."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
from plotly.subplots import make_subplots


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv"
TASK1_DIR = PROJECT_ROOT / "visualizations" / "task_1"
TASK3_DIR = PROJECT_ROOT / "visualizations" / "task_3"
DASHBOARD_DIR = PROJECT_ROOT / "dashboards"


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["order_date", "ship_date"])


def save_figure(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_task1_charts(df: pd.DataFrame) -> list[Path]:
    sns.set_theme(style="whitegrid", palette="deep")
    TASK1_DIR.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    sns.histplot(df["sales"], bins=50, ax=axes[0], color="#2563eb")
    axes[0].set(title="Distribution of Order-Line Sales", xlabel="Sales (USD)")
    sns.histplot(df["profit"], bins=50, ax=axes[1], color="#0f766e")
    axes[1].set(title="Distribution of Order-Line Profit", xlabel="Profit (USD)")
    path = TASK1_DIR / "numerical_distributions.png"
    save_figure(fig, path)
    outputs.append(path)

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    sns.boxplot(x=df["sales"], ax=axes[0], color="#93c5fd")
    axes[0].set(title="Sales Boxplot with Genuine High-Value Orders", xlabel="Sales (USD)")
    sns.boxplot(x=df["profit"], ax=axes[1], color="#99f6e4")
    axes[1].set(title="Profit Boxplot with Gains and Losses", xlabel="Profit (USD)")
    path = TASK1_DIR / "sales_profit_boxplots.png"
    save_figure(fig, path)
    outputs.append(path)

    category = df.groupby("category", observed=True)[["sales", "profit"]].sum()
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    category["sales"].sort_values().plot.barh(ax=axes[0], color="#2563eb")
    axes[0].set(title="Sales by Category", xlabel="Sales (USD)", ylabel="Category")
    category["profit"].sort_values().plot.barh(ax=axes[1], color="#0f766e")
    axes[1].set(title="Profit by Category", xlabel="Profit (USD)", ylabel="Category")
    path = TASK1_DIR / "category_performance.png"
    save_figure(fig, path)
    outputs.append(path)

    sub = df.groupby("sub_category", observed=True)[["sales", "profit"]].sum()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    sub["sales"].sort_values().plot.barh(ax=axes[0], color="#3b82f6")
    axes[0].set(title="Sales by Sub-Category", xlabel="Sales (USD)")
    colors = ["#dc2626" if value < 0 else "#059669" for value in sub["profit"].sort_values()]
    sub["profit"].sort_values().plot.barh(ax=axes[1], color=colors)
    axes[1].set(title="Profit by Sub-Category", xlabel="Profit (USD)")
    path = TASK1_DIR / "sub_category_performance.png"
    save_figure(fig, path)
    outputs.append(path)

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    df.groupby("region")["sales"].sum().sort_values().plot.barh(ax=axes[0], color="#7c3aed")
    axes[0].set(title="Sales by Region", xlabel="Sales (USD)")
    df.groupby("segment")["sales"].sum().sort_values().plot.barh(ax=axes[1], color="#ea580c")
    axes[1].set(title="Sales by Customer Segment", xlabel="Sales (USD)")
    path = TASK1_DIR / "region_segment_sales.png"
    save_figure(fig, path)
    outputs.append(path)

    numeric = df[["sales", "quantity", "discount", "profit", "shipping_days"]].corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(numeric, annot=True, cmap="RdBu_r", center=0, fmt=".2f", ax=ax)
    ax.set_title("Correlation Heatmap")
    path = TASK1_DIR / "correlation_heatmap.png"
    save_figure(fig, path)
    outputs.append(path)

    monthly = df.set_index("order_date").resample("MS")[["sales", "profit"]].sum()
    fig, axes = plt.subplots(2, 1, figsize=(13, 8), sharex=True)
    monthly["sales"].plot(ax=axes[0], color="#2563eb", marker="o", ms=3)
    axes[0].set(title="Monthly Sales Trend", ylabel="Sales (USD)", xlabel="")
    monthly["profit"].plot(ax=axes[1], color="#0f766e", marker="o", ms=3)
    axes[1].axhline(0, color="#475569", lw=0.8)
    axes[1].set(title="Monthly Profit Trend", ylabel="Profit (USD)", xlabel="Month")
    path = TASK1_DIR / "monthly_sales_profit_trend.png"
    save_figure(fig, path)
    outputs.append(path)

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.scatterplot(data=df, x="sales", y="profit", hue="category", alpha=0.45, ax=axes[0])
    axes[0].set(title="Sales versus Profit", xlabel="Sales (USD)", ylabel="Profit (USD)")
    sns.boxplot(data=df, x="discount", y="profit_capped", ax=axes[1], color="#fbbf24")
    axes[1].set(
        title="Discount versus IQR-Capped Profit",
        xlabel="Discount Rate",
        ylabel="Capped Profit (USD)",
    )
    path = TASK1_DIR / "sales_discount_profit.png"
    save_figure(fig, path)
    outputs.append(path)

    product = df.groupby("product_name")[["sales", "profit"]].sum()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    product.nlargest(10, "sales")["sales"].sort_values().plot.barh(
        ax=axes[0], color="#2563eb"
    )
    axes[0].set(title="Top 10 Products by Sales", xlabel="Sales (USD)")
    product.nsmallest(10, "profit")["profit"].sort_values().plot.barh(
        ax=axes[1], color="#dc2626"
    )
    axes[1].set(title="Top 10 Loss-Making Products", xlabel="Profit (USD)")
    path = TASK1_DIR / "top_and_loss_making_products.png"
    save_figure(fig, path)
    outputs.append(path)
    return outputs


def generate_task3_charts(df: pd.DataFrame) -> list[Path]:
    TASK3_DIR.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    monthly = df.set_index("order_date").resample("MS")[["sales", "profit"]].sum().reset_index()

    fig = px.line(
        monthly,
        x="order_date",
        y=["sales", "profit"],
        title="Interactive Monthly Sales and Profit",
        labels={"order_date": "Month", "value": "USD", "variable": "Metric"},
        markers=True,
    )
    path = TASK3_DIR / "interactive_monthly_performance.html"
    fig.write_html(path, include_plotlyjs="cdn")
    outputs.append(path)

    by_state = (
        df.groupby("state_province", as_index=False)[["sales", "profit"]]
        .sum()
        .sort_values("sales", ascending=False)
    )
    fig = px.bar(
        by_state.head(20),
        x="sales",
        y="state_province",
        color="profit",
        orientation="h",
        title="Top 20 States/Provinces by Sales",
        labels={"sales": "Sales (USD)", "state_province": "State/Province"},
        color_continuous_scale="RdYlGn",
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    path = TASK3_DIR / "interactive_state_analysis.html"
    fig.write_html(path, include_plotlyjs="cdn")
    outputs.append(path)

    sample = df[["sales", "profit", "quantity", "discount"]].sample(
        min(1500, len(df)), random_state=42
    )
    pair = sns.pairplot(sample, corner=True, plot_kws={"alpha": 0.25, "s": 12})
    pair.fig.suptitle("Pairwise Relationships among Core Metrics", y=1.02)
    path = TASK3_DIR / "metric_pairplot.png"
    pair.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(pair.fig)
    outputs.append(path)
    return outputs


def generate_dashboard(df: pd.DataFrame) -> list[Path]:
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    monthly = df.set_index("order_date").resample("MS")[["sales", "profit"]].sum()
    category = df.groupby("category")[["sales", "profit"]].sum().sort_values("sales")
    region = df.groupby("region")[["sales", "profit"]].sum().sort_values("sales")
    products = df.groupby("product_name")["sales"].sum().nlargest(10).sort_values()

    fig = plt.figure(figsize=(16, 9), facecolor="#f8fafc")
    grid = fig.add_gridspec(3, 4, height_ratios=[0.7, 2, 2], hspace=0.6, wspace=0.45)
    kpis = [
        ("TOTAL SALES", f"${df['sales'].sum():,.0f}"),
        ("TOTAL PROFIT", f"${df['profit'].sum():,.0f}"),
        ("ORDERS", f"{df['order_id'].nunique():,}"),
        ("CUSTOMERS", f"{df['customer_id'].nunique():,}"),
    ]
    for index, (label, value) in enumerate(kpis):
        ax = fig.add_subplot(grid[0, index])
        ax.set_facecolor("#0f2742")
        ax.text(0.5, 0.65, value, ha="center", va="center", color="white", fontsize=19, weight="bold")
        ax.text(0.5, 0.25, label, ha="center", va="center", color="#bfdbfe", fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    ax = fig.add_subplot(grid[1, :2])
    monthly["sales"].plot(ax=ax, color="#2563eb", lw=2)
    ax.set(title="Monthly Sales Trend", xlabel="", ylabel="Sales (USD)")
    ax = fig.add_subplot(grid[1, 2])
    category["sales"].plot.barh(ax=ax, color="#3b82f6")
    ax.set(title="Category Sales", xlabel="Sales (USD)", ylabel="")
    ax = fig.add_subplot(grid[1, 3])
    region["sales"].plot.barh(ax=ax, color="#7c3aed")
    ax.set(title="Regional Sales", xlabel="Sales (USD)", ylabel="")
    ax = fig.add_subplot(grid[2, :2])
    products.plot.barh(ax=ax, color="#0f766e")
    ax.set(title="Top 10 Products by Sales", xlabel="Sales (USD)", ylabel="")
    ax = fig.add_subplot(grid[2, 2:])
    scatter = ax.scatter(
        df["sales"],
        df["profit"],
        c=df["discount"],
        cmap="viridis",
        alpha=0.35,
        s=12,
    )
    ax.set(title="Sales, Profit and Discount", xlabel="Sales (USD)", ylabel="Profit (USD)")
    fig.colorbar(scatter, ax=ax, label="Discount")
    fig.suptitle("Sample Superstore Executive Dashboard", fontsize=22, weight="bold", color="#0f2742")
    path = DASHBOARD_DIR / "dashboard_screenshot.png"
    save_figure(fig, path)

    dashboard = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "Monthly Sales",
            "Category Sales",
            "Region Profit",
            "Top Products",
        ),
        specs=[[{"type": "scatter"}, {"type": "bar"}], [{"type": "bar"}, {"type": "bar"}]],
    )
    dashboard.add_trace(
        go.Scatter(x=monthly.index, y=monthly["sales"], mode="lines+markers", name="Sales"),
        row=1,
        col=1,
    )
    dashboard.add_trace(
        go.Bar(x=category.index, y=category["sales"], name="Category sales"),
        row=1,
        col=2,
    )
    dashboard.add_trace(
        go.Bar(x=region.index, y=region["profit"], name="Region profit"),
        row=2,
        col=1,
    )
    dashboard.add_trace(
        go.Bar(x=products.values, y=products.index, orientation="h", name="Product sales"),
        row=2,
        col=2,
    )
    dashboard.update_layout(
        title=(
            f"Executive Dashboard | Sales ${df['sales'].sum():,.0f} | "
            f"Profit ${df['profit'].sum():,.0f} | "
            f"{df['order_id'].nunique():,} orders"
        ),
        template="plotly_white",
        height=850,
        showlegend=False,
    )
    html_path = DASHBOARD_DIR / "executive_dashboard.html"
    dashboard.write_html(html_path, include_plotlyjs="cdn")
    return [path, html_path]


def generate_all(data_path: Path = DATA_PATH) -> list[Path]:
    df = load_data(data_path)
    outputs = generate_task1_charts(df)
    outputs.extend(generate_task3_charts(df))
    outputs.extend(generate_dashboard(df))
    print(f"Generated {len(outputs)} visualization artifacts.")
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA_PATH)
    args = parser.parse_args()
    try:
        generate_all(args.data)
        return 0
    except Exception as exc:
        print(f"Visualization generation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
