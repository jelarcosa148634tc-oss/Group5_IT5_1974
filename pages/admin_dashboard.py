
import streamlit as st
from database import get_orders, get_services


def safe_text(value):
    return str(value if value is not None else "").strip()


def safe_number(value):
    try:
        return float(value or 0)
    except (ValueError, TypeError):
        return 0.0


def render():
    st.markdown("""
    <style>
    .stApp {
        background-color: #F8F7FC;
        color: #30283A;
    }

    [data-testid="stSidebar"] {
        background-color: #43216E !important;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        color: #FFFFFF !important;
        background-color: transparent !important;
        border-radius: 10px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label p,
    [data-testid="stSidebar"] [role="radiogroup"] label span {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background-color: #E9DDF7 !important;
        border-radius: 10px !important;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p,
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) span,
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) div {
        color: #43216E !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] {
        background-color: #FFFFFF !important;
        border-radius: 8px !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #43216E !important;
    }

    [data-baseweb="popover"] [role="option"] {
        color: #43216E !important;
        background-color: #FFFFFF !important;
    }

    .main-title {
        color: #43216E !important;
        font-size: 32px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .main-subtitle {
        color: #625B6D !important;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .welcome-card {
        background: linear-gradient(120deg, #43216E, #8965B5);
        padding: 30px;
        border-radius: 18px;
        margin-bottom: 25px;
    }

    .welcome-card h2 {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 25px;
        font-weight: 800 !important;
        margin-bottom: 8px;
        opacity: 1 !important;
    }

    .welcome-card p {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 15px;
        margin-bottom: 0;
        opacity: 1 !important;
    }

    .section-title {
        color: #43216E !important;
        font-size: 21px;
        font-weight: 700;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #E9E1F2;
        box-shadow: 0 3px 10px rgba(65, 36, 100, 0.06);
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] * {
        color: #625B6D !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        color: #43216E !important;
        font-weight: 800 !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF !important;
        border-color: #E9E1F2 !important;
        border-radius: 12px;
    }

    .stProgress > div > div > div > div {
        background-color: #7952A6 !important;
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        color: #625B6D !important;
    }

    hr {
        border-color: #E9E1F2 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="welcome-card">
        <h2>Welcome to FreshFold Admin! 💜</h2>
        <p>
            Manage your laundry business, monitor orders,
            and track your daily operations.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="main-title">Admin Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subtitle">Business overview and performance monitoring</div>',
        unsafe_allow_html=True
    )

    try:
        orders = get_orders() or []
        services = get_services() or []
    except Exception as e:
        st.error(f"Unable to load dashboard data: {e}")
        return

    total_orders = len(orders)

    total_customers = len({
        safe_text(order[1]).lower()
        for order in orders
        if len(order) > 1 and safe_text(order[1])
    })

    available_services = len(services)

    completed_orders = sum(
        safe_text(order[10]) == "Claimed"
        for order in orders
        if len(order) > 10
    )

    total_revenue = sum(
        safe_number(order[7])
        for order in orders
        if len(order) > 11
        and safe_text(order[11]).lower() == "paid"
    )

    st.markdown(
        '<div class="section-title">📊 Business Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("📦 Total Orders", total_orders)
    col2.metric("👥 Total Customers", total_customers)
    col3.metric("🧺 Available Services", available_services)
    col4.metric("✅ Completed Orders", completed_orders)

    st.metric("💰 Total Recorded Revenue", f"₱{total_revenue:,.2f}")

    st.divider()

    st.markdown(
        '<div class="section-title">📋 Order Status Overview</div>',
        unsafe_allow_html=True
    )

    statuses = [
        "Online Order Submitted",
        "Laundry Received",
        "Processing",
        "Ready for Pickup",
        "Claimed"
    ]

    if not orders:
        st.info("No laundry orders available yet.")
    else:
        for status in statuses:
            count = sum(
                safe_text(order[10]) == status
                for order in orders
                if len(order) > 10
            )

            percentage = count / total_orders if total_orders else 0

            st.write(f"**{status}**")
            st.progress(percentage)
            st.caption(f"{count} order(s) • {percentage:.0%}")

    st.divider()

    st.markdown(
        '<div class="section-title">🧺 Recent Laundry Orders</div>',
        unsafe_allow_html=True
    )

    if not orders:
        st.info("No laundry orders have been recorded yet.")
    else:
        for order in orders[:5]:
            if len(order) < 12:
                continue

            with st.container(border=True):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(
                        f"**FF-{safe_text(order[0]).zfill(4)} — "
                        f"{safe_text(order[1])}**"
                    )

                    st.caption(
                        f"{safe_text(order[4])} • "
                        f"{safe_number(order[5]):.1f} kg"
                    )

                    st.caption(
                        f"Amount: ₱{safe_number(order[7]):,.2f}"
                    )

                with col2:
                    st.write(f"**{safe_text(order[10])}**")
                    st.caption(safe_text(order[11]))

    st.divider()

    st.markdown("""
    <p style="text-align:center; color:#625B6D !important; font-size:13px;">
        © 2026 FreshFold Laundry Management System
    </p>
    """, unsafe_allow_html=True)
