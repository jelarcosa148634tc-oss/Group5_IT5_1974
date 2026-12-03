
import html
import streamlit as st

from database import (
    get_orders,
    update_order_status,
    receive_laundry,
    record_payment
)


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

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        color: #45216B !important;
        background-color: #FFFFFF !important;
        border-radius: 12px;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p,
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) span {
        color: #45216B !important;
    }

    .page-header {
        background: linear-gradient(110deg, #45216B, #8057AD);
        padding: 32px;
        border-radius: 18px;
        margin-bottom: 25px;
        box-shadow: 0 5px 15px rgba(69, 33, 107, 0.12);
    }

    .page-header h1 {
        color: #FFFFFF !important;
        font-size: 30px;
        font-weight: 800;
        margin: 0;
    }

    .page-header p {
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

    .order-name {
        color: #45216B !important;
        font-size: 21px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .order-detail {
        color: #51445F !important;
        font-size: 14px;
        line-height: 1.8;
    }

    .order-amount {
        color: #6D28A8 !important;
        font-size: 22px;
        font-weight: 800;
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

    div[data-testid="stForm"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DDF5;
        border-radius: 15px;
        padding: 20px;
    }

    .stTextInput label,
    .stTextArea label,
    .stNumberInput label,
    .stSelectbox label {
        color: #45216B !important;
        font-weight: 700 !important;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input {
        color: #352442 !important;
        background-color: #FFFFFF !important;
        border: 1px solid #DCC9F0;
        border-radius: 9px;
    }

    div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        border-radius: 9px;
    }

    div[data-baseweb="select"] * {
        color: #352442 !important;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        background-color: #6D28A8;
        color: #FFFFFF !important;
        border: 1px solid #6D28A8;
        border-radius: 10px;
        font-weight: 700;
    }

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background-color: #45216B;
        color: #FFFFFF !important;
        border-color: #45216B;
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

    div[data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DDF5;
        border-radius: 12px;
    }

    div[data-testid="stExpander"] summary {
        color: #45216B !important;
        font-weight: 700;
    }

    hr {
        border-color: #E8DDF5;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-header">
        <h1>📦 Manage Laundry Orders</h1>
        <p>Monitor customer orders, update laundry status, and manage payments.</p>
    </div>
    """, unsafe_allow_html=True)

    orders = get_orders() or []

    statuses = [
        "Online Order Submitted",
        "Laundry Received",
        "Washing",
        "Drying",
        "Ready for Pickup",
        "Completed",
        "Cancelled"
    ]

    total_orders = len(orders)
    completed_orders = sum(1 for order in orders if order[10] == "Completed")
    pending_orders = sum(
        1 for order in orders
        if order[10] not in ["Completed", "Cancelled"]
    )
    paid_orders = sum(1 for order in orders if order[11] == "Paid")

    st.markdown(
        '<div class="section-title">📊 Orders Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Orders", total_orders)

    with col2:
        st.metric("Pending Orders", pending_orders)

    with col3:
        st.metric("Completed Orders", completed_orders)

    with col4:
        st.metric("Paid Orders", paid_orders)

    st.divider()

    st.markdown(
        '<div class="section-title">📋 Customer Orders</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([2, 1])

    with col1:
        search = st.text_input(
            "🔍 Search Orders",
            placeholder="Search customer name or order ID..."
        )

    with col2:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All Orders"] + statuses
        )

    filtered_orders = []

    for order in orders:
        order_id = order[0]
        customer_name = str(order[1] or "")
        status = str(order[10] or "")

        matches_search = (
            search.lower() in customer_name.lower()
            or search.lower() in str(order_id).lower()
        )

        matches_status = (
            status_filter == "All Orders"
            or status == status_filter
        )

        if matches_search and matches_status:
            filtered_orders.append(order)

    if not filtered_orders:
        st.info("No matching laundry orders found.")

    for order in filtered_orders:

        order_id = order[0]
        customer_name = order[1]
        contact = order[2]
        service_name = order[4]
        estimated_kg = order[5]
        actual_kg = order[6]
        total_amount = order[7]
        notes = order[8]
        created_at = order[9]
        current_status = order[10]
        payment_status = order[11]

        safe_name = html.escape(str(customer_name or "Unknown Customer"))
        safe_service = html.escape(str(service_name or "Unknown Service"))
        safe_notes = html.escape(str(notes or "No additional notes."))

        with st.container(border=True):

            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(
                    f"""
                    <div class="order-name">🧺 {safe_name}</div>
                    <div class="order-detail">
                        <b>Order ID:</b> #{order_id}<br>
                        <b>Contact:</b> {html.escape(str(contact or "Not provided"))}<br>
                        <b>Service:</b> {safe_service}<br>
                        <b>Estimated Weight:</b> {float(estimated_kg):.2f} kg<br>
                        <b>Date Submitted:</b> {html.escape(str(created_at or ""))}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with col2:
                st.markdown("**Order Status**")
                st.write(current_status)
                st.markdown("**Payment**")
                st.write(payment_status)

            st.divider()

            detail_col1, detail_col2 = st.columns(2)

            with detail_col1:
                st.markdown("**Laundry Details**")
                st.write(f"Actual Weight: {actual_kg if actual_kg is not None else 'Not recorded'} kg")
                st.write(f"Notes: {safe_notes}", unsafe_allow_html=True)

            with detail_col2:
                st.markdown("**Total Amount**")
                if total_amount is not None:
                    st.markdown(
                        f'<div class="order-amount">₱{float(total_amount):,.2f}</div>',
                        unsafe_allow_html=True
                    )
                else:
                    st.write("Not yet calculated")

            with st.expander(f"⚙️ Manage Order #{order_id}"):

                st.markdown("**Update Order Status**")

                selected_status = st.selectbox(
                    "Choose Status",
                    statuses,
                    index=statuses.index(current_status)
                    if current_status in statuses else 0,
                    key=f"status_{order_id}"
                )

                if st.button(
                    "Save Order Status",
                    key=f"save_status_{order_id}",
                    use_container_width=True
                ):
                    try:
                        update_order_status(order_id, selected_status)
                        st.success("Order status updated successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Unable to update status: {e}")

                st.divider()

                st.markdown("**Confirm Received Laundry**")

                with st.form(f"receive_form_{order_id}"):

                    actual_weight = st.number_input(
                        "Actual Laundry Weight (kg)",
                        min_value=0.1,
                        value=float(actual_kg) if actual_kg else float(estimated_kg),
                        step=0.1,
                        key=f"weight_{order_id}"
                    )

                    amount = st.number_input(
                        "Total Amount (₱)",
                        min_value=0.0,
                        value=float(total_amount) if total_amount is not None else 0.0,
                        step=5.0,
                        key=f"amount_{order_id}"
                    )

                    receive_button = st.form_submit_button(
                        "Confirm Laundry Received",
                        use_container_width=True
                    )

                if receive_button:
                    try:
                        receive_laundry(order_id, actual_weight, amount)
                        st.success("Laundry details saved successfully!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Unable to save laundry details: {e}")

                st.divider()

                st.markdown("**Payment Management**")

                if payment_status == "Paid":
                    st.success("Payment has already been recorded.")
                else:
                    if st.button(
                        "💳 Mark as Paid",
                        key=f"paid_{order_id}",
                        use_container_width=True
                    ):
                        try:
                            record_payment(order_id)
                            st.success("Payment recorded successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Unable to record payment: {e}")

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
        Manage your customer orders with ease.
    </div>
    """, unsafe_allow_html=True)
