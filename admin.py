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

st.set_page_config(
    page_title="Admin | I WISH YOU WASH HERE",
    page_icon="assets/IWISHYOUWASHHERE.jpg",
    layout="wide"
)

load_styles()
initialize_db()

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

if page == "Dashboard":
    admin_dashboard.render()

elif page == "Manage Services":
    manage_services.render()

elif page == "Manage Orders":
    manage_orders.render()

elif page == "Reports":
    reports.render()
