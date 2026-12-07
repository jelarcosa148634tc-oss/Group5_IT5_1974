
import streamlit as st

from styles import load_styles
from database import initialize_db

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
    page_title="Admin | I WISH YOU WASH HERE",
    page_icon="assets/IWISHYOUWASHHERE.jpg",
    layout="wide"
)


# ==========================================
# 2. INITIALIZE SYSTEM
# ==========================================

load_styles()
initialize_db()


# ==========================================
# 3. ADMIN SIDEBAR NAVIGATION
# ==========================================

st.sidebar.image(
    "assets/IWISHYOUWASHHERE.jpg",
    width=180
)

st.sidebar.divider()

navigation = [
    "Dashboard",
    "Manage Services",
    "Manage Orders",
    "Reports"
]

page = st.sidebar.radio(
    "Navigation",
    navigation
)

st.sidebar.divider()

st.sidebar.caption(
    "I WISH YOU WASH HERE | Admin Panel"
)


# ==========================================
# 4. ADMIN PAGE ROUTING
# ==========================================

if page == "Dashboard":
    admin_dashboard.render()

elif page == "Manage Services":
    manage_services.render()

elif page == "Manage Orders":
    manage_orders.render()

elif page == "Reports":
    reports.render()
