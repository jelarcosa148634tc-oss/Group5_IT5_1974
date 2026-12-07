
import streamlit as st

from styles import load_styles
from database import initialize_db

# Staff pages
from pages import (
    staff_dashboard,
    pending_orders,
    receive_laundry,
    payments,
    update_status
)


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Staff | I WISH YOU WASH HERE",
    page_icon="assets/IWISHYOUWASHHERE.jpg",
    layout="wide"
)


# ==========================================
# 2. INITIALIZE SYSTEM
# ==========================================

load_styles()
initialize_db()


# ==========================================
# 3. STAFF SIDEBAR NAVIGATION
# ==========================================

st.sidebar.image(
    "assets/IWISHYOUWASHHERE.jpg",
    width=180
)

st.sidebar.divider()

navigation = [
    "Dashboard",
    "Pending Orders",
    "Receive Laundry",
    "Payments",
    "Update Order Status"
]

page = st.sidebar.radio(
    "Navigation",
    navigation
)

st.sidebar.divider()

st.sidebar.caption(
    "I WISH YOU WASH HERE | Staff Panel"
)


# ==========================================
# 4. STAFF PAGE ROUTING
# ==========================================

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
