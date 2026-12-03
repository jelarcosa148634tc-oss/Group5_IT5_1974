
import streamlit as st
from database import get_orders, get_services


def render():

    st.markdown("""
    <style>
    .stApp {
        background-color: #F8F7FC;
    }

    .main .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    section[data-testid="stSidebar"] {
        background-color: #45216B;
    }

    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: #FFFFFF !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        color: #FFFFFF !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        color: #45216B !important;
        background-color: #FFFFFF !important;
        border-radius: 12px;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p,
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) span {
        color: #45216B !important;
    }

    .dashboard-header {
        background: linear-gradient(110deg, #45216B, #8057AD);
        padding: 32px;
        border-radius: 18px;
        margin-bottom: 25px;
        box-shadow: 0 5px 15px rgba(69, 33, 107, 0.12);
    }

    .dashboard-header h1 {
        color: #FFFFFF !important;
        font-size: 30px;
        font-weight: 800;
        margin: 0;
    }

    .dashboard-header p {
        color: #FFFFFF !important;
        font-size: 15px;
        margin-top: 10px;
        margin-bottom: 0;
    }

    .section-title {
        color: #45216B !important;
        font-size: 22px;
        font-weight: 800;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    .stApp,
    .stApp p,
    .stApp label,
    .stMarkdown p {
        color: #352442;
    }

    h1, h2, h3 {
        color: #45216B !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DDF5;
        border-radius: 16px;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DDF5;
        border-radius: 14px;
        padding: 17px;
    }

    div[data-testid="stMetricLabel"] {
        color: #51445F !important;
    }

    div[data-testid="stMetricValue"] {
        color: #45216B !important;
        font-weight: 800;
    }

    div[data-testid="stProgressBar"] > div {
        background-color: #E8DDF5;
    }

    div[data-testid="stProgressBar"] > div > div {
        background-color: #8057AD;
    }

    hr {
        border-color: #E8DDF5;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="dashboard-header">
        <h1>⚙️ Admin Dashboard</h1>
        <p>Welcome to the FreshFold administration panel.
        Monitor your laundry shop operations.</p>
    </div>
    """, unsafe_allow_html=True)

    orders = get_orders()
    services = get_services()

    total_orders = len(orders)

    total_customers = len(set(
        order[1].strip().lower()
        for order in orders
    ))

    available_services = len(services)

    completed_orders = sum(
        order[10] == "Claimed"
        for order in orders
    )

    total_revenue = sum(
        (order[7] or 0)
        for order in orders
        if order[11] == "Paid"
    )

    st.markdown(
        '<div class="section-title">📊 Business Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Orders", total_orders)
    col2.metric("Total Customers", total_customers)
    col3.metric("Available Services", available_services)
    col4.metric("Completed Orders", completed_orders)

    st.metric(
        "Total Recorded Revenue",
        f"₱{total_revenue:,.2f}"
    )

    st.divider()

    st.markdown(
        '<div class="section-title">📦 Order Status Overview</div>',
        unsafe_allow_html=True
    )

    statuses = [
        "Online Order Submitted",
        "Laundry Received",
        "Processing",
        "Ready for Pickup",
        "Claimed"
    ]

    for status in statuses:

        count = sum(
            order[10] == status
            for order in orders
        )

        st.write(f"**{status}**")

        st.progress(
            count / total_orders if total_orders else 0
        )

        st.caption(f"{count} order(s)")

    st.divider()

    st.markdown(
        '<div class="section-title">📋 Recent Laundry Orders</div>',
        unsafe_allow_html=True
    )

    if not orders:
        st.info("No laundry orders have been recorded yet.")
    else:
        for order in orders[:5]:

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(
                        f"**FF-{order[0]:04d} — {order[1]}**"
                    )

                    st.caption(
                        f"{order[4]} • {order[5]:.1f} kg"
                    )

                with col2:
                    st.write(order[10])
                    st.caption(order[11])

    st.divider()

    st.markdown("""
    <div style="
        text-align:center;
        color:#62566F;
        font-size:13px;
        padding:15px;
    ">
        🧺 FreshFold Laundry Management System
        <br>
        Manage your laundry business with ease.
    </div>
    """, unsafe_allow_html=True)
