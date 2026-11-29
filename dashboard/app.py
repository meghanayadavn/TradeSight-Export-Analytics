
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="TradeSight Analytics",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "raw" / "da_b2b_orders.csv"

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    return df

df = load_data()

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.title("📊 TradeSight Export Analytics")
st.caption("B2B Order | Revenue | Buyer | Delivery Analytics")

# --------------------------------------------------
# FILTERS
# --------------------------------------------------
st.sidebar.header("Dashboard Filters")

categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(df["category"].dropna().unique()),
    default=sorted(df["category"].dropna().unique())
)

filtered_df = df[df["category"].isin(categories)].copy()

if not filtered_df.empty:
    min_date = filtered_df["order_date"].min().date()
    max_date = filtered_df["order_date"].max().date()

    date_range = st.sidebar.date_input(
        "Order Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    if isinstance(date_range, tuple) and len(date_range) == 2:
        filtered_df = filtered_df[
            filtered_df["order_date"].dt.date.between(
                date_range[0], date_range[1]
            )
        ]

# --------------------------------------------------
# KPIs
# --------------------------------------------------
total_revenue = filtered_df["total_value_inr"].sum()
total_orders = len(filtered_df)
unique_buyers = filtered_df["buyer_id"].nunique()
unique_sellers = filtered_df["seller_id"].nunique()

on_time = pd.to_numeric(
    filtered_df["on_time_delivery"], errors="coerce"
)

on_time_rate = on_time.mean() * 100 if on_time.notna().any() else 0

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
col2.metric("Total Orders", f"{total_orders:,}")
col3.metric("Unique Buyers", f"{unique_buyers:,}")
col4.metric("Unique Sellers", f"{unique_sellers:,}")
col5.metric("On-Time Delivery", f"{on_time_rate:.1f}%")

st.divider()

# --------------------------------------------------
# CHART 1 - MONTHLY REVENUE
# --------------------------------------------------
monthly = filtered_df.copy()
monthly["Month"] = monthly["order_date"].dt.to_period("M").astype(str)

monthly_revenue = (
    monthly.groupby("Month", as_index=False)["total_value_inr"].sum()
)

fig1 = px.line(
    monthly_revenue,
    x="Month",
    y="total_value_inr",
    markers=True,
    title="Monthly Revenue Trend"
)

# --------------------------------------------------
# CHART 2 - CATEGORY REVENUE
# --------------------------------------------------
category_revenue = (
    filtered_df.groupby("category", as_index=False)["total_value_inr"]
    .sum()
    .sort_values("total_value_inr", ascending=False)
)

fig2 = px.bar(
    category_revenue,
    x="category",
    y="total_value_inr",
    title="Revenue by Category"
)

# --------------------------------------------------
# CHART 3 - TOP BUYERS
# --------------------------------------------------
top_buyers = (
    filtered_df.groupby("buyer_id", as_index=False)["total_value_inr"]
    .sum()
    .nlargest(10, "total_value_inr")
)

fig3 = px.bar(
    top_buyers,
    x="buyer_id",
    y="total_value_inr",
    title="Top 10 Buyers by Revenue"
)

# --------------------------------------------------
# CHART 4 - RETURNS
# --------------------------------------------------
returns = (
    filtered_df.groupby("category", as_index=False)["return_qty"]
    .sum()
    .sort_values("return_qty", ascending=False)
)

fig4 = px.bar(
    returns,
    x="category",
    y="return_qty",
    title="Returns by Category"
)

# --------------------------------------------------
# DISPLAY CHARTS
# --------------------------------------------------
left, right = st.columns(2)

left.plotly_chart(fig1, use_container_width=True)
right.plotly_chart(fig2, use_container_width=True)

left.plotly_chart(fig3, use_container_width=True)
right.plotly_chart(fig4, use_container_width=True)

# --------------------------------------------------
# DATA TABLE
# --------------------------------------------------
st.subheader("Order Data")

st.dataframe(filtered_df, use_container_width=True)

st.caption("TradeSight | B2B Business Analytics Project")
