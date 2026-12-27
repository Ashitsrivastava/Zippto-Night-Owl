
import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats
import numpy as np

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)


# ---------------- CUSTOM PREMIUM THEME ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
/* PREMIUM SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #080f20, #111b35) !important;
    border-right: 1px solid #293b64;
}

[data-testid="stSidebar"] h2 {
    color: #c4b5fd !important;
    font-size: 1.35rem !important;
    font-weight: 800 !important;
}

[data-testid="stSidebar"] label {
    color: #dbeafe !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #172746 !important;
    border: 1px solid #354b75 !important;
    border-radius: 9px !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] span {
    color: #f1f5f9 !important;
}

[data-testid="stSidebar"] [data-baseweb="select"]:hover > div {
    border-color: #8b5cf6 !important;
}
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: linear-gradient(135deg, #0b1020 0%, #111827 55%, #101426 100%);
        color: #f8fafc;
    }

    [data-testid="stSidebar"] {
        background: #111827;
        border-right: 1px solid #293449;
    }

    [data-testid="stSidebar"] h2 {
        color: #a78bfa;
        font-weight: 700;
    }

    h1 {
        color: #f8fafc !important;
        font-weight: 800 !important;
        letter-spacing: -1.5px;
    }

    h2, h3 {
        color: #e2e8f0 !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetricValue"] {
    color: #67e8f9 !important;
    font-weight: 800 !important;
    font-size: 1.15rem !important;
    white-space: nowrap !important;
}

[data-testid="stMetric"] {
    min-width: 0;
    padding: 16px 12px !important;
    border-radius: 16px;
    background: linear-gradient(145deg, #111f3a, #172746);
    border: 1px solid #293f68;
    box-shadow: 0 5px 20px rgba(0,0,0,0.2);
}

[data-testid="stMetricLabel"] {
    font-size: 0.85rem !important;
    color: #a5b4cc !important;
}

    div[data-testid="stSelectbox"] > label {
        color: #cbd5e1;
        font-weight: 600;
    }

    .stButton > button, .stDownloadButton > button {
        background: linear-gradient(90deg, #7c3aed, #0891b2);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 9px 18px;
    }

    .stButton > button:hover, .stDownloadButton > button:hover {
        border: 1px solid #67e8f9;
        color: white;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #334155;
        border-radius: 12px;
        overflow: hidden;
    }

    hr {
        border-color: #334155;
    }

    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    #MainMenu, footer {
        visibility: hidden;
    }

    .hero {
        background: linear-gradient(120deg, #1e1b4b, #172554 55%, #164e63);
        border: 1px solid #334b75;
        border-radius: 22px;
        padding: 35px 38px;
        margin: 10px 0 30px 0;
        box-shadow: 0 12px 35px rgba(0,0,0,0.25);
    }

    .hero-tag {
        color: #67e8f9;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
    }

    .hero h1 {
        font-size: 38px !important;
        margin: 12px 0 8px 0;
    }

    .hero p {
        color: #cbd5e1;
        font-size: 16px;
        margin-bottom: 0;
    }

    .section-label {
        color: #a78bfa;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
</style>
""", unsafe_allow_html=True)
# Premium dark chart theme
px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = [
    "#8B5CF6",
    "#06B6D4",
    "#22C55E",
    "#F59E0B",
    "#F43F5E"
]

px.defaults.width = None


DB_PATH = Path(__file__).resolve().parent / "public_data.db"


# ---------------- DATA LOADING ----------------

@st.cache_data
def load_data():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Public database not found: {DB_PATH}"
        )

    with sqlite3.connect(
        f"file:{DB_PATH.as_posix()}?mode=ro",
        uri=True
    ) as conn:
        orders = pd.read_sql_query(
            "SELECT * FROM orders_agg", conn
        )
        ab = pd.read_sql_query(
            "SELECT * FROM ab_summary", conn
        )

    return orders, ab


try:
    orders, ab = load_data()
except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.stop()


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">Business Intelligence • Analytics Portfolio</div>
    <h1>🌙 Zippto Night Owl</h1>
    <p>
        Night vs Day Business Performance Analytics<br>
        Explore delivery performance, customer behaviour,
        A/B testing and night-time profitability.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- FILTERS ----------------

st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(orders["city"].dropna().unique().tolist())

selected_city = st.sidebar.selectbox(
    "Select City",
    cities
)

selected_period = st.sidebar.selectbox(
    "Select Period",
    ["All", "Day", "Night"]
)

selected_hour = st.sidebar.selectbox(
    "Select Hour (IST)",
    ["All"] + list(range(24))
)

weeks = ["All"] + sorted(
    orders["week_number"].dropna().unique().tolist(),
    key=lambda x: (
        0 if x == "Pre-launch" else int(x.split()[1])
    )
)

selected_week = st.sidebar.selectbox(
    "Select Week",
    weeks
)

experiment_groups = ["All"] + sorted(
    orders["experiment_group"].dropna().unique().tolist()
)

selected_experiment_group = st.sidebar.selectbox(
    "Select Experiment Group",
    experiment_groups
)

filtered = orders.copy()

if selected_city != "All":
    filtered = filtered[
        filtered["city"] == selected_city
    ]

if selected_period != "All":
    filtered = filtered[
        filtered["period"] == selected_period
    ]

if selected_hour != "All":
    filtered = filtered[
        filtered["order_hour_ist"] == selected_hour
    ]

if selected_week != "All":
    filtered = filtered[
        filtered["week_number"] == selected_week
    ]

if selected_experiment_group != "All":
    filtered = filtered[
        filtered["experiment_group"] == selected_experiment_group
    ]


# ---------------- KPI METRICS ----------------

st.header("1. Business Overview")

total_orders = int(filtered["total_orders"].sum())
delivered = int(filtered["delivered_orders"].sum())
delivered_gmv = float(filtered["delivered_gmv"].sum())

delivery_rate = (
    delivered / total_orders * 100
    if total_orders else 0
)

avg_order_value = (
    delivered_gmv / delivered
    if delivered else 0
)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Orders", f"{total_orders:,}")
c2.metric("Delivered Orders", f"{delivered:,}")
c3.metric("Delivery Rate", f"{delivery_rate:.2f}%")
c4.metric("Delivered AOV", f"₹{avg_order_value:,.2f}")
c5.metric("Delivered GMV", f"₹{delivered_gmv:,.0f}")
st.divider()


# ---------------- CITY PERFORMANCE ----------------

st.header("2. City Performance")

city_data = (
    filtered.groupby("city", as_index=False)
    .agg(
        total_orders=("total_orders", "sum"),
        delivered_orders=("delivered_orders", "sum"),
        delivered_gmv=("delivered_gmv", "sum")
    )
)

city_data["delivery_rate"] = (
    city_data["delivered_orders"]
    / city_data["total_orders"].replace(0, np.nan)
    * 100
)

left, right = st.columns(2)

with left:
    st.subheader("Orders by City")
    fig = px.bar(
        city_data,
        x="city",
        y="total_orders",
        color="city",
        title="Total Orders by City"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Delivered GMV by City")
    fig = px.bar(
        city_data,
        x="city",
        y="delivered_gmv",
        color="city",
        title="Delivered GMV by City"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    city_data.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()
# ---------------- FILTERED DATA DRILL-DOWN ----------------

st.header("3. Filtered Data Drill-Down")

st.caption(
    "Aggregated breakdown of orders based on the selected dashboard filters."
)

drilldown = (
    filtered.groupby(
        [
            "city",
            "order_date_ist",
            "order_hour_ist",
            "status",
            "experiment_group"
        ],
        dropna=False,
        as_index=False
    )
    .agg(
        total_orders=("total_orders", "sum"),
        delivered_orders=("delivered_orders", "sum"),
        delivered_gmv=("delivered_gmv", "sum"),
        on_time_orders=("on_time_orders", "sum"),
        late_orders=("late_orders", "sum")
    )
    .sort_values(
        ["order_date_ist", "city", "order_hour_ist"]
    )
)

st.dataframe(
    drilldown,
    use_container_width=True,
    hide_index=True
)

st.download_button(
    label="Download Filtered Details CSV",
    data=drilldown.to_csv(index=False).encode("utf-8"),
    file_name="zippto_filtered_details.csv",
    mime="text/csv"
)

st.divider()

# ---------------- HOURLY TRENDS ----------------

st.header("4. Hourly Order Trends")

hourly = (
    filtered.groupby("order_hour_ist", as_index=False)
    .agg(
        total_orders=("total_orders", "sum"),
        delivered_orders=("delivered_orders", "sum")
    )
    .sort_values("order_hour_ist")
)

fig = px.line(
    hourly,
    x="order_hour_ist",
    y="total_orders",
    markers=True,
    title="Orders by Hour (IST)",
    labels={
        "order_hour_ist": "Hour of Day",
        "total_orders": "Total Orders"
    }
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- DELIVERY PERFORMANCE ----------------

st.header("5. Delivery Performance")

delivery_data = filtered[
    filtered["status"] == "DELIVERED"
]

valid_count = int(
    delivery_data["valid_delivery_count"].sum()
)

on_time = int(
    delivery_data["on_time_orders"].sum()
)

late = int(
    delivery_data["late_orders"].sum()
)

avg_delivery = (
    delivery_data["delivery_minutes_sum"].sum()
    / valid_count
    if valid_count else 0
)

on_time_rate = (
    on_time / valid_count * 100
    if valid_count else 0
)

d1, d2, d3, d4 = st.columns(4)

d1.metric("Valid Deliveries", f"{valid_count:,}")
d2.metric("On-Time Deliveries", f"{on_time:,}")
d3.metric("On-Time Rate", f"{on_time_rate:.2f}%")
d4.metric("Avg Delivery Time", f"{avg_delivery:.2f} min")

delivery_city = (
    delivery_data.groupby("city", as_index=False)
    .agg(
        valid_deliveries=("valid_delivery_count", "sum"),
        on_time_orders=("on_time_orders", "sum"),
        late_orders=("late_orders", "sum")
    )
)

delivery_city["on_time_rate"] = (
    delivery_city["on_time_orders"]
    / delivery_city["valid_deliveries"].replace(0, np.nan)
    * 100
)

fig = px.bar(
    delivery_city,
    x="city",
    y="on_time_rate",
    color="city",
    title="City-wise On-Time Delivery Rate (%)"
)

st.plotly_chart(fig, use_container_width=True)


# ---------------- ORDER STATUS ----------------

st.header("6. Order Status Distribution")

status_data = (
    filtered.groupby("status", as_index=False)
    ["total_orders"].sum()
)

fig = px.pie(
    status_data,
    names="status",
    values="total_orders",
    hole=0.45,
    title="Order Status Breakdown"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()


# ---------------- NIGHT VS DAY ----------------

st.header("7. Night vs Day Comparison")

comparison = orders.copy()

if selected_city != "All":
    comparison = comparison[
        comparison["city"] == selected_city
    ]

comparison = comparison[
    comparison["status"] == "DELIVERED"
]

period_data = (
    comparison.groupby("period", as_index=False)
    .agg(
        delivered_orders=("delivered_orders", "sum"),
        delivered_gmv=("delivered_gmv", "sum"),
        valid_deliveries=("valid_delivery_count", "sum"),
        on_time_orders=("on_time_orders", "sum")
    )
)

period_data["aov"] = (
    period_data["delivered_gmv"]
    / period_data["delivered_orders"].replace(0, np.nan)
)

period_data["on_time_rate"] = (
    period_data["on_time_orders"]
    / period_data["valid_deliveries"].replace(0, np.nan)
    * 100
)

st.dataframe(
    period_data.round(2),
    use_container_width=True,
    hide_index=True
)

fig = px.bar(
    period_data,
    x="period",
    y="delivered_orders",
    color="period",
    title="Delivered Orders: Day vs Night"
)

st.plotly_chart(fig, use_container_width=True)

st.caption(
    st.caption(
    "Comparison uses the full selected-city data and respects only "
    "the City filter. Other dashboard filters are not applied."
)
)

st.divider()


# ---------------- A/B EXPERIMENT ----------------

st.header("9. Night vs Day Profitability")

st.write(
    "Measures delivered Night orders per assigned customer. "
    "Includes customers with zero qualifying Night orders."
)

st.dataframe(
    ab[
        [
            "experiment_group",
            "assigned_users",
            "total_night_orders",
            "avg_night_orders"
        ]
    ].round(4),
    use_container_width=True,
    hide_index=True
)

control = ab[
    ab["experiment_group"] == "control"
]

treatment = ab[
    ab["experiment_group"] == "free_delivery"
]

if len(control) == 1 and len(treatment) == 1:
    c = control.iloc[0]
    t = treatment.iloc[0]

    n1 = int(c["assigned_users"])
    n2 = int(t["assigned_users"])

    mean1 = float(c["avg_night_orders"])
    mean2 = float(t["avg_night_orders"])

    ss1 = float(c["sum_squared_night_orders"])
    ss2 = float(t["sum_squared_night_orders"])

    if n1 > 1 and n2 > 1:
        var1 = max(
            0,
            (ss1 - n1 * mean1 ** 2) / (n1 - 1)
        )

        var2 = max(
            0,
            (ss2 - n2 * mean2 ** 2) / (n2 - 1)
        )

        se = np.sqrt(var1 / n1 + var2 / n2)

        if se > 0:
            difference = mean2 - mean1

            df = (
                (var1 / n1 + var2 / n2) ** 2
                / (
                    (var1 / n1) ** 2 / (n1 - 1)
                    + (var2 / n2) ** 2 / (n2 - 1)
                )
            )

            t_stat = difference / se
            p_value = 2 * stats.t.sf(
                abs(t_stat), df
            )

            critical = stats.t.ppf(
                0.975, df
            )

            ci_low = difference - critical * se
            ci_high = difference + critical * se

            lift = (
                difference / mean1 * 100
                if mean1 else 0
            )

            a, b, d, e = st.columns(4)

            a.metric("Control Avg Orders", f"{mean1:.4f}")
            b.metric("Free Delivery Avg Orders", f"{mean2:.4f}")
            d.metric("Lift", f"{lift:+.2f}%")
            e.metric("P-value", f"{p_value:.3e}")

            st.write(
                f"**Difference:** {difference:.4f} orders per assigned user"
            )

            st.write(
                f"**95% Confidence Interval:** "
                f"[{ci_low:.4f}, {ci_high:.4f}]"
            )

            if p_value < 0.05:
                st.success(
                    "The observed difference is statistically significant "
                    "at the 5% level."
                )
            else:
                st.info(
                    "The observed difference is not statistically "
                    "significant at the 5% level."
                )

            st.caption(
                "Welch's two-sample t-test reconstructed from aggregate "
                "counts, sums and squared sums. Statistical significance "
                "does not establish profitability or causality beyond "
                "the experiment design."
            )

        else:
            st.warning("Unable to calculate the test: standard error is zero.")

else:
    st.warning("Both control and free_delivery groups are required.")


st.divider()


# ---------------- PROFITABILITY ----------------

st.header("8. Night vs Day Profitability")

profitability = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Delivered Orders": [144383, 29343],
    "Total Contribution (₹)": [13699481.55, -751693.05],
    "Contribution per Order (₹)": [94.88, -25.62]
})

st.dataframe(
    profitability,
    use_container_width=True,
    hide_index=True
)

fig = px.bar(
    profitability,
    x="Period",
    y="Contribution per Order (₹)",
    color="Period",
    title="Contribution per Delivered Order"
)

st.plotly_chart(fig, use_container_width=True)

st.warning(
    "Night contribution is negative after allocated night store costs. "
    "Free delivery's impact on order frequency should not be treated "
    "as proof of improved profitability."
)

st.caption(
    "Profitability figures represent the full analysis period and "
    "are independent of dashboard filters."
)


# ---------------- FOOTER ----------------

st.divider()

st.markdown(
    "**Zippto Night Owl** | Data Analytics Portfolio Project"
)

st.caption(
    "Built with Python, SQLite, Pandas, Streamlit, Plotly and SciPy. "
    "Dashboard uses aggregated public-safe data."
)
