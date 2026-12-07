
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


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="I WISH YOU WASH HERE",
    page_icon="assets/IWISHYOUWASHHERE.jpg",
    layout="wide"
)


# ==========================================
# 2. INITIALIZE SYSTEM
# ==========================================

load_styles()
initialize_db()


# ==========================================
# 3. CUSTOMER SIDEBAR NAVIGATION
# ==========================================

st.sidebar.image(
    "assets/IWISHYOUWASHHERE.jpg",
    width=180
)

st.sidebar.divider()

navigation = [
    "Dashboard",
    "Place an Order",
    "My Orders",
    "Services"
]

page = st.sidebar.radio(
    "Navigation",
    navigation
)

st.sidebar.divider()

st.sidebar.caption(
    "I WISH YOU WASH HERE | Laundry Management System"
)


# ==========================================
# 4. CUSTOMER PAGE ROUTING
# ==========================================

if page == "Dashboard":
    customer_dashboard.render()

elif page == "Place an Order":
    place_order.render()

elif page == "My Orders":
    my_orders.render()

elif page == "Services":
    services_page.render()
