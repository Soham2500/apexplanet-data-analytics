"""Interactive Streamlit executive dashboard for Sample Superstore."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv"

st.set_page_config(
    page_title="Superstore Executive Dashboard",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH, parse_dates=["order_date", "ship_date"])


df = load_data()
st.title("Sample Superstore Executive Dashboard")
st.caption("ApexPlanet Data Analytics Internship | Soham Gaikwad")

with st.sidebar:
    st.header("Filters")
    date_range = st.date_input(
        "Order date",
        value=(df["order_date"].min().date(), df["order_date"].max().date()),
        min_value=df["order_date"].min().date(),
        max_value=df["order_date"].max().date(),
    )
    region = st.multiselect("Region", sorted(df["region"].dropna().unique()))
    segment = st.multiselect("Segment", sorted(df["segment"].dropna().unique()))
    category = st.multiselect("Category", sorted(df["category"].dropna().unique()))

filtered = df.copy()
if len(date_range) == 2:
    filtered = filtered[
        filtered["order_date"].dt.date.between(date_range[0], date_range[1])
    ]
if region:
    filtered = filtered[filtered["region"].isin(region)]
if segment:
    filtered = filtered[filtered["segment"].isin(segment)]
if category:
    filtered = filtered[filtered["category"].isin(category)]

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

kpi_columns = st.columns(4)
kpi_columns[0].metric("Total Sales", f"${filtered['sales'].sum():,.0f}")
kpi_columns[1].metric("Total Profit", f"${filtered['profit'].sum():,.0f}")
kpi_columns[2].metric("Orders", f"{filtered['order_id'].nunique():,}")
kpi_columns[3].metric("Customers", f"{filtered['customer_id'].nunique():,}")

monthly = (
    filtered.set_index("order_date").resample("MS")[["sales", "profit"]].sum().reset_index()
)
left, right = st.columns(2)
with left:
    st.plotly_chart(
        px.line(
            monthly,
            x="order_date",
            y="sales",
            markers=True,
            title="Monthly Sales Trend",
            labels={"order_date": "Month", "sales": "Sales (USD)"},
        ),
        use_container_width=True,
    )
with right:
    category_summary = (
        filtered.groupby("category", as_index=False)[["sales", "profit"]].sum()
    )
    st.plotly_chart(
        px.bar(
            category_summary,
            x="category",
            y="sales",
            color="profit",
            title="Category Sales and Profit",
            labels={"category": "Category", "sales": "Sales (USD)"},
            color_continuous_scale="RdYlGn",
        ),
        use_container_width=True,
    )

left, right = st.columns(2)
with left:
    region_summary = filtered.groupby("region", as_index=False)[["sales", "profit"]].sum()
    st.plotly_chart(
        px.bar(
            region_summary,
            x="region",
            y="sales",
            color="profit",
            title="Regional Performance",
            labels={"region": "Region", "sales": "Sales (USD)"},
            color_continuous_scale="RdYlGn",
        ),
        use_container_width=True,
    )
with right:
    top_products = (
        filtered.groupby("product_name", as_index=False)["sales"]
        .sum()
        .nlargest(10, "sales")
        .sort_values("sales")
    )
    st.plotly_chart(
        px.bar(
            top_products,
            x="sales",
            y="product_name",
            orientation="h",
            title="Top 10 Products by Sales",
            labels={"sales": "Sales (USD)", "product_name": "Product"},
        ),
        use_container_width=True,
    )

left, right = st.columns(2)
with left:
    st.plotly_chart(
        px.scatter(
            filtered,
            x="sales",
            y="profit",
            color="discount",
            hover_data=["product_name", "category", "region"],
            title="Sales versus Profit",
            labels={"sales": "Sales (USD)", "profit": "Profit (USD)"},
            opacity=0.5,
        ),
        use_container_width=True,
    )
with right:
    state_summary = (
        filtered.groupby("state_province", as_index=False)[["sales", "profit"]]
        .sum()
        .nlargest(15, "sales")
        .sort_values("sales")
    )
    st.plotly_chart(
        px.bar(
            state_summary,
            x="sales",
            y="state_province",
            color="profit",
            orientation="h",
            title="Top States/Provinces",
            labels={"sales": "Sales (USD)", "state_province": "State/Province"},
            color_continuous_scale="RdYlGn",
        ),
        use_container_width=True,
    )

st.subheader("Filtered order-line data")
st.dataframe(
    filtered[
        [
            "order_date",
            "order_id",
            "customer_name",
            "category",
            "sub_category",
            "product_name",
            "region",
            "sales",
            "profit",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)
