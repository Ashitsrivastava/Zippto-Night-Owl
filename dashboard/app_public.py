
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# 2. PREMIUM DARK THEME
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --background: #080d18;
    --surface: #101a2b;
    --surface2: #142238;
    --border: #263a55;
    --cyan: #22d3ee;
    --green: #34d399;
    --purple: #a78bfa;
    --text: #f1f5f9;
    --muted: #94a3b8;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 5% 0%, rgba(8,145,178,.12), transparent 35%),
        radial-gradient(ellipse at 95% 5%, rgba(124,58,237,.09), transparent 30%),
        var(--background);
    color: var(--text);
}

.block-container {
    max-width: 1500px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}

#MainMenu, footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

h1, h2, h3 {
    color: #f8fafc !important;
    font-weight: 750 !important;
    letter-spacing: -.6px;
}

p, label {
    color: #cbd5e1;
}

/* HERO */

.hero-box {
    background: linear-gradient(115deg, #11243b, #111c31 60%, #10303a);
    border: 1px solid #29445e;
    border-radius: 20px;
    padding: 27px 30px;
    margin-bottom: 20px;
    box-shadow: 0 12px 35px rgba(0,0,0,.22);
}

.hero-tag {
    color: #22d3ee;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2.5px;
    text-transform: uppercase;
}

.hero-description {
    color: #aebfd2;
    font-size: 13px;
    line-height: 1.8;
}

/* FILTERS */

.filter-panel {
    background: #0e1929;
    border: 1px solid #263a55;
    border-radius: 15px;
    padding: 15px;
    margin-bottom: 12px;
}

div[data-testid="stSelectbox"] label {
    color: #a9bbcf !important;
    font-size: 12px !important;
    font-weight: 650 !important;
}

div[data-baseweb="select"] > div {
    background: #111e32 !important;
    border: 1px solid #2a405e !important;
    border-radius: 9px !important;
}

div[data-baseweb="select"] span {
    color: #f1f5f9 !important;
}

/* KPI CARDS */

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #14243b, #0e192b);
    border: 1px solid #263a55;
    border-radius: 15px;
    padding: 17px 15px !important;
    min-height: 112px;
    box-shadow: 0 7px 20px rgba(0,0,0,.16);
}

[data-testid="stMetricLabel"] {
    color: #a8b9ce !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #22d3ee !important;
    font-size: clamp(17px, 1.7vw, 25px) !important;
    font-weight: 800 !important;
}

[data-testid="stMetricDelta"] {
    font-size: 11px !important;
}

/* SECTION LABELS */

.section-tag {
    color: #22d3ee;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 5px;
}

/* CHARTS */

[data-testid="stPlotlyChart"] {
    background: #0e1828;
    border: 1px solid #223650;
    border-radius: 15px;
    padding: 7px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #263a55;
    border-radius: 12px;
    overflow: hidden;
}

/* BUTTONS */

.stDownloadButton > button,
.stButton > button {
    background: linear-gradient(100deg, #087f9a, #0e7490);
    color: white !important;
    border: 1px solid #22d3ee;
    border-radius: 9px;
    font-weight: 700;
    padding: 9px 16px;
}

.stDownloadButton > button:hover,
.stButton > button:hover {
    background: #155e75;
    border-color: #67e8f9;
}

/* ALERTS AND DIVIDERS */

[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border-color: #24354d !important;
    margin-top: 22px;
    margin-bottom: 22px;
}

/* FOOTER */

.footer-text {
    color: #71839c;
    text-align: center;
    font-size: 11px;
    padding: 18px 0;
    border-top: 1px solid #22334b;
    margin-top: 25px;
}

@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. CHART THEME
# =========================================================

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = [
    "#22d3ee",
    "#34d399",
    "#a78bfa",
    "#fbbf24",
    "#fb7185"
]
px.defaults.width = None


def style_chart(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter",
            color="#cbd5e1",
            size=11
        ),
        title=dict(
            font=dict(
                size=16,
                color="#f1f5f9"
            )
        ),
        margin=dict(l=15, r=15, t=55, b=15),
        legend_title_text="",
        hoverlabel=dict(
            bgcolor="#142238",
            font_color="#ffffff"
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor="#263a55"
    )

    fig.update_yaxes(
        gridcolor="rgba(148,163,184,.12)",
        zeroline=False
    )

    return fig


def section_heading(number, title, description):
    st.markdown(
        f'<div class="section-tag">SECTION {number}</div>',
        unsafe_allow_html=True
    )
    st.subheader(title)
    st.caption(description)


# =========================================================
# 4. DATABASE CONNECTION
# =========================================================

DB_PATH = Path(__file__).resolve().parent / "public_data.db"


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
            "SELECT * FROM orders_agg",
            conn
        )

        ab = pd.read_sql_query(
            "SELECT * FROM ab_summary",
            conn
        )

    return orders, ab


try:
    orders, ab = load_data()

except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.stop()


# =========================================================
# 5. TOP HEADER
# =========================================================

st.markdown(
    '<div class="hero-box">'
    '<div class="hero-tag">BUSINESS INTELLIGENCE · ANALYTICS PORTFOLIO</div>'
    '</div>',
    unsafe_allow_html=True
)

st.title("🌙 Zippto Night Owl")

st.markdown(
    '<div class="hero-description">'
    'Night vs Day Business Performance Analytics<br>'
    'Explore operational performance, delivery efficiency, '
    'customer behaviour, experimentation and profitability.'
    '</div>',
    unsafe_allow_html=True
)


# =========================================================
# 6. DASHBOARD FILTERS
# =========================================================

st.divider()

st.markdown(
    '<div class="section-tag">CONTROL CENTER · DATA FILTERS</div>',
    unsafe_allow_html=True
)

cities = ["All"] + sorted(
    orders["city"].dropna().unique().tolist()
)

def week_sort_key(value):
    if value == "Pre-launch":
        return (0, 0)

    try:
        return (1, int(str(value).split()[-1]))
    except (ValueError, IndexError):
        return (2, str(value))


weeks = ["All"] + sorted(
    orders["week_number"].dropna().unique().tolist(),
    key=week_sort_key
)

experiment_groups = ["All"] + sorted(
    orders["experiment_group"].dropna().unique().tolist()
)

f1, f2, f3, f4, f5 = st.columns(5)

with f1:
    selected_city = st.selectbox("📍 City", cities)

with f2:
    selected_period = st.selectbox(
        "🌗 Period",
        ["All", "Day", "Night"]
    )

with f3:
    selected_hour = st.selectbox(
        "🕒 Hour (IST)",
        ["All"] + list(range(24))
    )

with f4:
    selected_week = st.selectbox("📅 Week", weeks)

with f5:
    selected_experiment_group = st.selectbox(
        "🧪 Experiment Group",
        experiment_groups
    )


# =========================================================
# 7. APPLY FILTERS
# =========================================================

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
        pd.to_numeric(
            filtered["order_hour_ist"],
            errors="coerce"
        ) == selected_hour
    ]

if selected_week != "All":
    filtered = filtered[
        filtered["week_number"] == selected_week
    ]

if selected_experiment_group != "All":
    filtered = filtered[
        filtered["experiment_group"] == selected_experiment_group
    ]

st.caption(
    f"Showing {len(filtered):,} aggregated records based on selected filters."
)


# =========================================================
# 8. EXECUTIVE OVERVIEW
# =========================================================

st.divider()

section_heading(
    "01",
    "Executive Overview",
    "A snapshot of the most important business performance indicators."
)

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

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("📦 Total Orders", f"{total_orders:,}")
k2.metric("✅ Delivered Orders", f"{delivered:,}")
k3.metric("⚡ Delivery Rate", f"{delivery_rate:.2f}%")
k4.metric("💰 Delivered AOV", f"₹{avg_order_value:,.2f}")
k5.metric("📈 Delivered GMV", f"₹{delivered_gmv:,.0f}")


# =========================================================
# 9. CITY INTELLIGENCE
# =========================================================

st.divider()

section_heading(
    "02",
    "City Intelligence",
    "Compare order volume, delivered GMV and delivery performance across cities."
)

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
    st.markdown("**📍 Orders by City**")

    fig = px.bar(
        city_data,
        x="city",
        y="total_orders",
        color="city",
        title="Total Orders by City",
        labels={
            "city": "City",
            "total_orders": "Total Orders"
        }
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

with right:
    st.markdown("**💰 Delivered GMV by City**")

    fig = px.bar(
        city_data,
        x="city",
        y="delivered_gmv",
        color="city",
        title="Delivered GMV by City",
        labels={
            "city": "City",
            "delivered_gmv": "Delivered GMV (₹)"
        }
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

st.markdown("**City Performance Details**")

st.dataframe(
    city_data.round(2),
    use_container_width=True,
    hide_index=True
)


# =========================================================
# 10. DATA EXPLORER
# =========================================================

st.divider()

section_heading(
    "03",
    "Data Explorer",
    "Explore detailed aggregated records and download filtered data."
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
    label="⬇ Download Filtered Details CSV",
    data=drilldown.to_csv(index=False).encode("utf-8"),
    file_name="zippto_filtered_details.csv",
    mime="text/csv"
)


# =========================================================
# 11. HOURLY ORDER TRENDS
# =========================================================

st.divider()

section_heading(
    "04",
    "Hourly Order Trends",
    "Understand how order activity changes throughout the day (IST)."
)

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
    title="Order Volume by Hour",
    labels={
        "order_hour_ist": "Hour of Day (IST)",
        "total_orders": "Total Orders"
    }
)

fig.update_traces(
    line=dict(width=3, color="#22d3ee"),
    marker=dict(size=8, color="#34d399")
)

st.plotly_chart(
    style_chart(fig),
    use_container_width=True
)


# =========================================================
# 12. DELIVERY INTELLIGENCE
# =========================================================

st.divider()

section_heading(
    "05",
    "Delivery Intelligence",
    "Measure delivery speed, on-time performance and city-level efficiency."
)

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
    title="City-wise On-Time Delivery Rate",
    labels={
        "city": "City",
        "on_time_rate": "On-Time Rate (%)"
    }
)

fig.update_layout(showlegend=False)

st.plotly_chart(
    style_chart(fig),
    use_container_width=True
)


# =========================================================
# 13. ORDER STATUS DISTRIBUTION
# =========================================================

st.divider()

section_heading(
    "06",
    "Order Status Distribution",
    "Understand the distribution of orders across fulfilment statuses."
)

status_data = (
    filtered.groupby("status", as_index=False)
    ["total_orders"].sum()
)

fig = px.pie(
    status_data,
    names="status",
    values="total_orders",
    hole=0.58,
    title="Order Status Breakdown"
)

fig.update_traces(
    textposition="inside",
    textinfo="percent+label",
    marker=dict(
        line=dict(
            color="#080d18",
            width=3
        )
    )
)

st.plotly_chart(
    style_chart(fig),
    use_container_width=True
)


# =========================================================
# 14. NIGHT VS DAY COMPARISON
# =========================================================

st.divider()

section_heading(
    "07",
    "Night vs Day Comparison",
    "Compare delivered order volume, average order value and delivery efficiency."
)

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

left, right = st.columns([1, 1.2])

with left:
    st.dataframe(
        period_data.round(2),
        use_container_width=True,
        hide_index=True
    )

with right:
    fig = px.bar(
        period_data,
        x="period",
        y="delivered_orders",
        color="period",
        title="Delivered Orders: Day vs Night",
        labels={
            "period": "Period",
            "delivered_orders": "Delivered Orders"
        }
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

st.caption(
    "Comparison uses the full selected-city data and respects only "
    "the City filter. Other dashboard filters are not applied."
)


# =========================================================
# 15. A/B EXPERIMENT LAB
# =========================================================

st.divider()

section_heading(
    "08",
    "A/B Experiment Lab",
    "Evaluate the impact of free delivery on Night orders per assigned customer."
)

st.markdown("**Experiment Group Summary**")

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

st.markdown("**Statistical Significance Analysis**")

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

        se = np.sqrt(
            var1 / n1 + var2 / n2
        )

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
                abs(t_stat),
                df
            )

            critical = stats.t.ppf(
                0.975,
                df
            )

            ci_low = difference - critical * se
            ci_high = difference + critical * se

            lift = (
                difference / mean1 * 100
                if mean1 else 0
            )

            a, b, d, e = st.columns(4)

            a.metric(
                "Control Avg Orders",
                f"{mean1:.4f}"
            )

            b.metric(
                "Free Delivery Avg Orders",
                f"{mean2:.4f}"
            )

            d.metric(
                "Treatment Lift",
                f"{lift:+.2f}%"
            )

            e.metric(
                "P-value",
                f"{p_value:.3e}"
            )

            st.markdown("**Confidence Interval**")

            st.write(
                f"Difference: {difference:.4f} orders per assigned user"
            )

            st.write(
                f"95% Confidence Interval: [{ci_low:.4f}, {ci_high:.4f}]"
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
            st.warning(
                "Unable to calculate the test: standard error is zero."
            )

    else:
        st.warning(
            "Both experiment groups must have more than one assigned user."
        )

else:
    st.warning(
        "Both control and free_delivery groups are required."
    )


# =========================================================
# 16. PROFITABILITY INTELLIGENCE
# =========================================================

st.divider()

section_heading(
    "09",
    "Profitability Intelligence",
    "Understand the contribution economics of Day and Night operations."
)

profitability = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Delivered Orders": [144383, 29343],
    "Total Contribution (₹)": [13699481.55, -751693.05],
    "Contribution per Order (₹)": [94.88, -25.62]
})

left, right = st.columns([1, 1.2])

with left:
    st.dataframe(
        profitability,
        use_container_width=True,
        hide_index=True
    )

with right:
    fig = px.bar(
        profitability,
        x="Period",
        y="Contribution per Order (₹)",
        color="Period",
        title="Contribution per Delivered Order",
        labels={
            "Period": "Period",
            "Contribution per Order (₹)": "Contribution per Order (₹)"
        },
        color_discrete_map={
            "Day": "#34d399",
            "Night": "#fb7185"
        }
    )

    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="#94a3b8"
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

st.warning(
    "Night contribution is negative after allocated night store costs. "
    "Free delivery's impact on order frequency should not be treated "
    "as proof of improved profitability."
)

st.caption(
    "Profitability figures represent the full analysis period and "
    "are independent of dashboard filters."
)


# =========================================================
# 17. FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div class="footer-text">
        <strong style="color:#22d3ee;">🌙 ZIPPTO NIGHT OWL</strong>
        <br>
        Data Analytics Portfolio Project
        <br>
        Built with Python · SQLite · Pandas · Streamlit · Plotly · SciPy
        <br>
        Dashboard uses aggregated public-safe data.
    </div>
    """,
    unsafe_allow_html=True
)
