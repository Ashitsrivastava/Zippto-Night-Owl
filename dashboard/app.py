
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------- CONFIG ----------------

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "zippto.db"

st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide"
)

# ---------------- STYLE ----------------

st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }
    div[data-testid="stMetric"] {
        background: #191f2b;
        border: 1px solid #30394b;
        padding: 16px;
        border-radius: 12px;
    }
    h1, h2, h3 {
        color: #f2f5fa;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

@st.cache_data
def load_data():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    with sqlite3.connect(DB_PATH) as conn:
        orders = pd.read_sql_query("SELECT * FROM orders", conn)
        assignment = pd.read_sql_query(
            "SELECT * FROM experiment_assignment", conn
        )

    orders["order_date_ist"] = pd.to_datetime(
        orders["order_date_ist"]
    )

    return orders, assignment


try:
    orders, assignment = load_data()
except Exception as e:
    st.error(f"Unable to load data: {e}")
    st.stop()


# ---------------- SIDEBAR ----------------

st.sidebar.title("🌙 Zippto Analytics")
st.sidebar.caption("Night Owl Business Intelligence")

cities = ["All Cities"] + sorted(orders["city"].dropna().unique().tolist())

selected_city = st.sidebar.selectbox(
    "Select City",
    cities
)

period = st.sidebar.selectbox(
    "Select Period",
    ["All", "Day", "Night"]
)

filtered = orders.copy()

if selected_city != "All Cities":
    filtered = filtered[filtered["city"] == selected_city]

if period == "Night":
    filtered = filtered[filtered["order_hour_ist"].between(0, 3)]
elif period == "Day":
    filtered = filtered[~filtered["order_hour_ist"].between(0, 3)]


# ---------------- HEADER ----------------

st.title("🌙 Zippto Night Owl")
st.markdown(
    "### Quick Commerce | Business Performance Dashboard"
)

st.caption(
    "Analysis period: August – November 2026 | Timezone: IST"
)

st.divider()


# ---------------- KPI METRICS ----------------

total_orders = len(filtered)

delivered = filtered[
    filtered["status"] == "DELIVERED"
]

refunded = filtered[
    filtered["status"] == "REFUNDED"
]

cancelled = filtered[
    filtered["status"] == "CANCELLED"
]

delivery_rate = (
    len(delivered) / total_orders * 100
    if total_orders else 0
)

avg_order_value = (
    delivered["gmv"].mean()
    if len(delivered) else 0
)

total_gmv = delivered["gmv"].sum()

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Orders", f"{total_orders:,}")
c2.metric("Delivered", f"{len(delivered):,}")
c3.metric("Delivery Rate", f"{delivery_rate:.2f}%")
c4.metric("Average Order Value", f"₹{avg_order_value:,.2f}")
c5.metric("Delivered GMV", f"₹{total_gmv/10000000:.2f} Cr")

st.divider()


# ---------------- CITY PERFORMANCE ----------------

st.subheader("📍 City Performance")

city_data = (
    filtered.groupby("city")
    .agg(
        total_orders=("order_id", "count"),
        delivered_orders=(
            "status",
            lambda x: (x == "DELIVERED").sum()
        ),
        delivered_gmv=(
            "gmv",
            lambda x: x[filtered.loc[x.index, "status"] == "DELIVERED"].sum()
        )
    )
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:
    fig_city = px.bar(
        city_data,
        x="city",
        y="total_orders",
        color="city",
        title="Orders by City",
        template="plotly_dark"
    )
    st.plotly_chart(fig_city, use_container_width=True)

with col2:
    fig_gmv = px.bar(
        city_data,
        x="city",
        y="delivered_gmv",
        color="city",
        title="Delivered GMV by City",
        template="plotly_dark"
    )
    st.plotly_chart(fig_gmv, use_container_width=True)

st.dataframe(city_data, use_container_width=True)


# ---------------- HOURLY TRENDS ----------------

st.divider()
st.subheader("⏰ Hourly Order Trends")

hourly = (
    filtered.groupby("order_hour_ist")
    .size()
    .reset_index(name="orders")
    .sort_values("order_hour_ist")
)

fig_hour = px.line(
    hourly,
    x="order_hour_ist",
    y="orders",
    markers=True,
    title="Orders by Hour (IST)",
    template="plotly_dark"
)

fig_hour.update_xaxes(dtick=1)
st.plotly_chart(fig_hour, use_container_width=True)


# ---------------- DELIVERY PERFORMANCE ----------------

st.divider()
st.subheader("🚚 Delivery Performance Analysis")

delivery_data = delivered.dropna(
    subset=["delivered_minutes", "promised_minutes"]
).copy()

delivery_data["delay_minutes"] = (
    delivery_data["delivered_minutes"]
    - delivery_data["promised_minutes"]
).clip(lower=0)

delivery_data["delivery_status"] = delivery_data[
    "delay_minutes"
].apply(
    lambda x: "On Time" if x == 0 else "Late"
)

on_time = (
    delivery_data["delivery_status"] == "On Time"
).sum()

late = (
    delivery_data["delivery_status"] == "Late"
).sum()

valid_orders = len(delivery_data)

on_time_pct = (
    on_time / valid_orders * 100
    if valid_orders else 0
)

avg_delivery = (
    delivery_data["delivered_minutes"].mean()
    if valid_orders else 0
)

avg_delay = (
    delivery_data.loc[
        delivery_data["delay_minutes"] > 0,
        "delay_minutes"
    ].mean()
)

avg_delay = 0 if pd.isna(avg_delay) else avg_delay

d1, d2, d3, d4 = st.columns(4)

d1.metric("On-Time Delivery", f"{on_time_pct:.2f}%")
d2.metric("Late Deliveries", f"{late:,}")
d3.metric("Avg Delivery Time", f"{avg_delivery:.2f} min")
d4.metric("Avg Delay (Late Orders)", f"{avg_delay:.2f} min")

delivery_chart = pd.DataFrame({
    "Delivery Status": ["On Time", "Late"],
    "Orders": [on_time, late]
})

fig_delivery = px.pie(
    delivery_chart,
    names="Delivery Status",
    values="Orders",
    hole=0.5,
    title="On-Time vs Late Deliveries",
    template="plotly_dark"
)

st.plotly_chart(fig_delivery, width="stretch")

# ---------------- ORDER STATUS ----------------

st.subheader("📦 Order Status Distribution")

status_data = (
    filtered["status"]
    .value_counts()
    .reset_index()
)

status_data.columns = ["status", "orders"]

fig_status = px.pie(
    status_data,
    names="status",
    values="orders",
    hole=0.5,
    template="plotly_dark"
)

st.plotly_chart(fig_status, use_container_width=True)


# ---------------- NIGHT VS DAY ----------------

st.divider()
st.subheader("🌙 Night vs Day Performance")

comparison = orders.copy()

if selected_city != "All Cities":
    comparison = comparison[
        comparison["city"] == selected_city
    ]

comparison["period"] = comparison[
    "order_hour_ist"
].apply(
    lambda h: "Night" if 0 <= h <= 3 else "Day"
)

comparison = comparison[
    comparison["status"] == "DELIVERED"
]

period_data = (
    comparison.groupby("period")
    .agg(
        delivered_orders=("order_id", "count"),
        avg_gmv=("gmv", "mean"),
        avg_delivery_time=("delivered_minutes", "mean"),
        on_time_orders=(
            "delivered_minutes",
            lambda x: (
                x <= comparison.loc[x.index, "promised_minutes"]
            ).sum()
        )
    )
    .reset_index()
)

period_data["on_time_pct"] = (
    period_data["on_time_orders"]
    / period_data["delivered_orders"] * 100
)

st.dataframe(
    period_data.round(2),
    use_container_width=True
)

fig_period = px.bar(
    period_data,
    x="period",
    y="avg_gmv",
    color="period",
    title="Average Order Value: Night vs Day",
    template="plotly_dark"
)

st.plotly_chart(fig_period, use_container_width=True)


# ---------------- A/B TEST ----------------

st.divider()
# ---------------- A/B TEST ----------------

st.divider()
st.subheader("🧪 Free Delivery Experiment")
st.caption("Overall experiment results — independent of dashboard filters.")

experiment = orders.copy()

experiment = experiment[
    (experiment["status"] == "DELIVERED")
    & (experiment["order_hour_ist"].between(0, 3))
]

experiment["created_at_utc"] = pd.to_datetime(
    experiment["created_at_utc"], utc=True
)

assignment["assigned_at"] = pd.to_datetime(
    assignment["assigned_at"], utc=True
)

experiment = experiment.merge(
    assignment[["customer_id", "experiment_group", "assigned_at"]],
    on="customer_id",
    how="inner"
)

experiment = experiment[
    experiment["created_at_utc"] >= experiment["assigned_at"]
]

night_counts = (
    experiment.groupby(["customer_id", "experiment_group"])
    .size()
    .reset_index(name="night_orders")
)

users = assignment[["customer_id", "experiment_group"]].copy()

users = users.merge(
    night_counts,
    on=["customer_id", "experiment_group"],
    how="left"
)

users["night_orders"] = users["night_orders"].fillna(0)

ab_summary = (
    users.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "count"),
        total_night_orders=("night_orders", "sum"),
        avg_night_orders=("night_orders", "mean")
    )
    .reset_index()
)

st.dataframe(ab_summary.round(4), use_container_width=True)

fig_ab = px.bar(
    ab_summary,
    x="experiment_group",
    y="avg_night_orders",
    color="experiment_group",
    text_auto=".4f",
    title="Average Night Orders per Assigned User",
    template="plotly_dark",
    labels={
        "experiment_group": "Experiment Group",
        "avg_night_orders": "Night Orders per User"
    }
)

st.plotly_chart(fig_ab, width="stretch")


control = ab_summary.loc[
    ab_summary["experiment_group"] == "control",
    "avg_night_orders"
]

treatment = ab_summary.loc[
    ab_summary["experiment_group"] == "free_delivery",
    "avg_night_orders"
]

if not control.empty and not treatment.empty and control.iloc[0] != 0:
    lift = (
        treatment.iloc[0] - control.iloc[0]
    ) / control.iloc[0] * 100

    st.metric(
        "Night Order Lift",
        f"{lift:.2f}%",
        help="Free delivery vs control, per assigned user"
    )




# ---------------- PROFITABILITY ANALYSIS ----------------

st.divider()
st.subheader("💰 Day vs Night Profitability")

# Official contribution analysis results
profitability = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Delivered Orders": [144383, 29343],
    "Net Revenue": [20067264.76, 3336581.57],
    "Rider Cost": [5026270.00, 1701894.00],
    "Packaging Cost": [1010681.00, 205401.00],
    "Store Cost": [0.00, 2097600.00],
    "Total Contribution": [14030313.76, -668313.43],
    "Contribution per Order": [97.17, -22.78]
})

p1, p2 = st.columns(2)

with p1:
    st.metric(
        "Day Contribution / Order",
        "₹97.17"
    )

with p2:
    st.metric(
        "Night Contribution / Order",
        "-₹22.78",
        delta="-₹119.95 vs Day",
        delta_color="inverse"
    )

fig_profit = px.bar(
    profitability,
    x="Period",
    y="Total Contribution",
    color="Period",
    title="Total Contribution: Day vs Night",
    template="plotly_dark"
)

st.plotly_chart(fig_profit, width="stretch")

st.dataframe(
    profitability,
    width="stretch",
    hide_index=True
)

st.caption(
    "Zippto Night Owl | Data Analytics Portfolio Project | "
    "Built with Python, SQLite, Pandas, Streamlit and Plotly"
)
