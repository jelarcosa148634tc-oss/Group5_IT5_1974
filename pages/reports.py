from datetime import date, timedelta

import pandas as pd
import streamlit as st

from database import get_orders


def render():
    st.markdown("""
    <style>
    .stApp {
        background-color: #F8F7FC;
        color: #2D1548 !important;
    }

    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div,
    [data-testid="stSidebarContent"] {
        background-color: #45216B !important;
    }

    [data-testid="stSidebar"] *:not([data-baseweb="select"]):not([data-baseweb="select"] *) {
        color: #FFFFFF !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] small,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #E8DDF5 !important;
    }

    [data-testid="stSidebar"] div[data-baseweb="select"],
    [data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #000000 !important;
    }

    /* Admin dropdown text - BLACK */
    [data-testid="stSidebar"] div[data-baseweb="select"] *,
    [data-testid="stSidebar"] div[data-baseweb="select"] input,
    [data-testid="stSidebar"] div[data-baseweb="select"] span,
    [data-testid="stSidebar"] div[data-baseweb="select"] div {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        opacity: 1 !important;
    }

    [data-testid="stSidebar"] div[data-baseweb="select"] svg,
    [data-testid="stSidebar"] div[data-baseweb="select"] svg * {
        fill: #000000 !important;
        color: #000000 !important;
    }

    /* Dropdown options */
    [data-testid="stSidebar"] [role="listbox"],
    [data-testid="stSidebar"] [role="option"],
    div[data-baseweb="popover"] [role="listbox"],
    div[data-baseweb="popover"] [role="option"],
    div[data-baseweb="popover"] [role="option"] * {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        background-color: #FFFFFF !important;
    }

    .main .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .report-header {
        background: linear-gradient(135deg, #45216B, #8057AD);
        padding: 30px;
        border-radius: 15px;
        margin-bottom: 25px;
    }

    .report-header h1 {
        color: #FFFFFF !important;
        font-size: 32px !important;
        font-weight: 800 !important;
        margin-bottom: 8px !important;
    }

    .report-header p {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 16px !important;
        font-weight: 500 !important;
        margin-bottom: 0 !important;
    }

    .section-title {
        color: #45216B !important;
        font-size: 23px !important;
        font-weight: 800 !important;
        margin-top: 18px;
        margin-bottom: 15px;
    }

    .stMarkdown p,
    .stMarkdown li,
    [data-testid="stText"],
    [data-testid="stCaptionContainer"] p {
        color: #2D1548 !important;
        font-size: 15px !important;
    }

    label,
    .stSelectbox label,
    .stDateInput label {
        color: #2D1548 !important;
        font-size: 15px !important;
        font-weight: 700 !important;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E8DDF5 !important;
        border-radius: 12px;
        padding: 18px;
    }

    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] *,
    div[data-testid="stMetric"] label {
        color: #51445E !important;
        font-size: 14px !important;
        font-weight: 700 !important;
    }

    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] * {
        color: #45216B !important;
        font-size: 27px !important;
        font-weight: 800 !important;
    }

    .main div[data-baseweb="select"] > div,
    .stDateInput input {
        background-color: #FFFFFF !important;
        color: #2D1548 !important;
        border: 1px solid #DCC9F0 !important;
        border-radius: 8px !important;
        font-size: 15px !important;
    }

    .main div[data-baseweb="select"] span,
    .main div[data-baseweb="select"] div {
        color: #2D1548 !important;
    }

    div.stDownloadButton > button {
        background-color: #6D28A8 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-size: 15px !important;
        font-weight: 700 !important;
    }

    div.stDownloadButton > button:hover {
        background-color: #45216B !important;
        color: #FFFFFF !important;
    }

    div[data-testid="stProgressBar"] > div {
        background-color: #E8DDF5 !important;
    }

    div[data-testid="stProgressBar"] > div > div {
        background-color: #6D28A8 !important;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #E8DDF5 !important;
        border-radius: 10px !important;
    }

    [data-testid="stAlert"] p {
        color: #2D1548 !important;
        font-size: 15px !important;
    }

    hr {
        border-color: #E8DDF5 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="report-header">
        <h1>📊 Business Reports</h1>
        <p>
            Monitor FreshFold's business performance,
            laundry orders, payments, and revenue.
        </p>
    </div>
    """, unsafe_allow_html=True)

    try:
        orders = get_orders() or []
    except Exception as error:
        st.error(f"Unable to load orders: {error}")
        return

    if not orders:
        st.info("No order records available yet.")
        return

    st.markdown(
        '<div class="section-title">📅 Report Period</div>',
        unsafe_allow_html=True
    )

    period = st.selectbox(
        "Select Date Range",
        [
            "All Time",
            "Daily",
            "Weekly",
            "Monthly",
            "Custom Date"
        ]
    )

    today = date.today()
    start_date = None
    end_date = today

    if period == "Daily":
        start_date = today

    elif period == "Weekly":
        start_date = today - timedelta(days=6)

    elif period == "Monthly":
        start_date = today.replace(day=1)

    elif period == "Custom Date":
        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=today.replace(day=1)
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=today
            )

        if start_date > end_date:
            st.error("Start date cannot be later than end date.")
            return

    filtered_orders = []

    for order in orders:
        try:
            order_date = date.fromisoformat(str(order[9])[:10])

            if period == "All Time":
                filtered_orders.append(order)

            elif start_date <= order_date <= end_date:
                filtered_orders.append(order)

        except (ValueError, TypeError, IndexError):
            continue

    if not filtered_orders:
        st.warning("No orders found for this date range.")
        return

    def get_amount(order):
        try:
            return float(order[7] or 0)
        except (ValueError, TypeError):
            return 0.0

    paid_orders = [
        order for order in filtered_orders
        if str(order[11]).strip().lower() == "paid"
    ]

    unpaid_orders = [
        order for order in filtered_orders
        if str(order[11]).strip().lower() == "unpaid"
    ]

    total_orders = len(filtered_orders)

    total_revenue = sum(
        get_amount(order) for order in paid_orders
    )

    claimed_orders = sum(
        str(order[10]).strip().lower() == "claimed"
        for order in filtered_orders
    )

    pending_orders = sum(
        str(order[10]).strip().lower() == "pending"
        for order in filtered_orders
    )

    st.markdown(
        '<div class="section-title">📈 Business Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Orders", total_orders)
    col2.metric("Paid Orders", len(paid_orders))
    col3.metric("Unpaid Orders", len(unpaid_orders))
    col4.metric("Claimed Orders", claimed_orders)

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Revenue",
        f"₱{total_revenue:,.2f}"
    )

    col2.metric(
        "Pending Orders",
        pending_orders
    )

    st.divider()

    st.markdown(
        '<div class="section-title">📦 Orders by Status</div>',
        unsafe_allow_html=True
    )

    status_counts = {}

    for order in filtered_orders:
        status = str(order[10])
        status_counts[status] = (
            status_counts.get(status, 0) + 1
        )

    for status, count in status_counts.items():
        st.write(f"**{status}**")
        st.progress(count / total_orders)
        st.caption(f"{count} order(s)")

    st.divider()

    st.markdown(
        '<div class="section-title">💰 Revenue by Laundry Service</div>',
        unsafe_allow_html=True
    )

    service_revenue = {}

    for order in paid_orders:
        service = str(order[4])
        amount = get_amount(order)

        service_revenue[service] = (
            service_revenue.get(service, 0) + amount
        )

    if service_revenue:
        revenue_df = pd.DataFrame(
            list(service_revenue.items()),
            columns=["Laundry Service", "Revenue"]
        )

        st.bar_chart(
            revenue_df.set_index("Laundry Service")
        )

        for service, revenue in service_revenue.items():
            st.metric(
                service,
                f"₱{revenue:,.2f}"
            )

    else:
        st.info("No paid service revenue recorded yet.")

    st.divider()

    st.markdown(
        '<div class="section-title">💳 Payment Summary</div>',
        unsafe_allow_html=True
    )

    paid_percentage = (
        len(paid_orders) / total_orders
    ) * 100

    st.write("**Payment Completion Rate**")
    st.progress(paid_percentage / 100)

    st.caption(
        f"{paid_percentage:.1f}% of orders have been paid."
    )

    col1, col2 = st.columns(2)

    col1.metric("Paid Payments", len(paid_orders))
    col2.metric("Unpaid Payments", len(unpaid_orders))

    st.divider()

    st.markdown(
        '<div class="section-title">📋 Order Records</div>',
        unsafe_allow_html=True
    )

    report_data = []

    for order in filtered_orders:
        report_data.append({
            "Order ID": f"FF-{order[0]:04d}",
            "Customer": order[1],
            "Service": order[4],
            "Estimated KG": order[5],
            "Actual KG": order[6],
            "Total Amount": get_amount(order),
            "Order Status": order[10],
            "Payment Status": order[11],
            "Date": order[9]
        })

    df = pd.DataFrame(report_data)

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.markdown(
        '<div class="section-title">📥 Export Reports</div>',
        unsafe_allow_html=True
    )

    csv_data = df.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Download CSV Report",
        data=csv_data,
        file_name=f"FreshFold_Report_{today}.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.divider()

    st.caption("© FreshFold Laundry Management System")