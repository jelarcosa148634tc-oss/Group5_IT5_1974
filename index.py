import streamlit as st

from styles import load_styles
from database import initialize_db

# Customer pages
from pages import (
    customer_dashboard,
    place_order,
    my_orders,
    services as services_page
)

# Staff pages
from pages import (
    staff_dashboard,
    pending_orders,
    receive_laundry,
    payments,
    update_status
)

# Admin pages
from pages import (
    admin_dashboard,
    manage_services,
    manage_orders,
    reports
)


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="FreshFold | Laundry Management",
    page_icon="🧺",
    layout="wide"
)


# ==========================================
# 2. INITIALIZE SYSTEM
# ==========================================

load_styles()
initialize_db()


# ==========================================
# 3. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.markdown("# 🧺 FreshFold")
st.sidebar.caption("LAUNDRY MANAGEMENT SYSTEM")
st.sidebar.divider()

role = st.sidebar.selectbox(
    "Select User Role",
    ["Customer", "Staff", "Admin"]
)


navigation = {
    "Customer": [
        "Dashboard",
        "Place an Order",
        "My Orders",
        "Services"
    ],

    "Staff": [
        "Dashboard",
        "Pending Orders",
        "Receive Laundry",
        "Payments",
        "Update Order Status"
    ],

    "Admin": [
        "Dashboard",
        "Manage Services",
        "Manage Orders",
        "Reports"
    ]
}


page = st.sidebar.radio(
    "Navigation",
    navigation[role]
)

st.sidebar.divider()

st.sidebar.caption(
    "FreshFold Laundry Management System"
)


# ==========================================
# 4. PAGE ROUTING
# ==========================================

# CUSTOMER PAGES

if role == "Customer":

    if page == "Dashboard":
        customer_dashboard.render()

    elif page == "Place an Order":
        place_order.render()

    elif page == "My Orders":
        my_orders.render()

    elif page == "Services":
        services_page.render()


# STAFF PAGES

elif role == "Staff":

    if page == "Dashboard":
        staff_dashboard.render()

    elif page == "Pending Orders":
        pending_orders.render()

    elif page == "Receive Laundry":
        receive_laundry.render()

    elif page == "Payments":
        payments.render()

    elif page == "Update Order Status":
        update_status.render()


# ADMIN PAGES

elif role == "Admin":

    if page == "Dashboard":
        admin_dashboard.render()

    elif page == "Manage Services":
        manage_services.render()

    elif page == "Manage Orders":
        manage_orders.render()

    elif page == "Reports":
        reports.render()
