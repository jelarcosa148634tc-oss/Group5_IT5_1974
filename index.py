
import streamlit as st
import base64
from pathlib import Path

from styles import load_styles
from database import initialize_db

from pages import (
    customer_dashboard,
    place_order,
    my_orders
)


# PAGE CONFIGURATION
st.set_page_config(
    page_title="I WISH YOU WASH HERE",
    page_icon="assets/IWISHYOUWASHHERE.jpg",
    layout="wide"
)

load_styles()
initialize_db()


# IMAGE LOADER
def get_image_data(filename):
    image_path = Path("assets") / filename

    if not image_path.exists():
        return ""

    image_data = base64.b64encode(
        image_path.read_bytes()
    ).decode()

    return f"data:image/png;base64,{image_data}"


# NAVIGATION CALLBACK
def navigate_to(page):
    st.session_state["customer_navigation"] = page


# DEFAULT PAGE
if "customer_navigation" not in st.session_state:
    st.session_state["customer_navigation"] = "Dashboard"


# SIDEBAR LOGO
st.sidebar.image(
    "assets/IWISHYOUWASHHERE.jpg",
    width=180
)


# NAVIGATION ITEMS
navigation_items = [
    ("Dashboard", "home.png"),
    ("New Laundry", "blue_add.png"),
    ("Active Orders", "green_clean_clothes.png"),
    ("Payment", "orange_hand.png"),
    ("Today's Order", "red_clipboard.png")
]


# NAVIGATION CSS
css = """
<style>

/* REMOVE SIDEBAR DIVIDERS */
[data-testid="stSidebar"] hr {
    display: none !important;
}

/* REMOVE NAVIGATION LABEL */
[data-testid="stSidebar"] .stRadio > label {
    display: none !important;
}

/* REMOVE EXTRA BUTTON SPACING */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.35rem;
}

"""

for index, (label, filename) in enumerate(navigation_items):

    image_data = get_image_data(filename)

    active = (
        st.session_state["customer_navigation"] == label
    )

    background = "#BFEAF5" if active else "transparent"
    text_color = "#10132F" if active else "#FFFFFF"

    icon_left = "14px" if index == 0 else "38px"
    text_left = "48px" if index == 0 else "72px"

    css += f"""
    /* NAVIGATION CONTAINER */
    .st-key-sidebar_nav_{index} {{
        width: 100%;
    }}

    /* NAVIGATION BUTTON */
    .st-key-sidebar_nav_{index} button {{
        position: relative !important;
        width: 100% !important;
        min-height: 42px !important;
        background: {background} !important;
        border: none !important;
        border-radius: 9px !important;
        padding: 5px 10px !important;
        box-shadow: none !important;
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        transition: background-color 0.2s ease;
    }}

    /* TEXT ALIGNMENT */
    .st-key-sidebar_nav_{index} button > div {{
        width: 100% !important;
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        padding-left: {text_left} !important;
        text-align: left !important;
    }}

    .st-key-sidebar_nav_{index} button p {{
        color: {text_color} !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        text-align: left !important;
        margin: 0 !important;
    }}

    /* HOVER EFFECT */
    .st-key-sidebar_nav_{index} button:hover {{
        background: #20294F !important;
    }}

    .st-key-sidebar_nav_{index} button:hover p {{
        color: #FFFFFF !important;
    }}

    /* ACTIVE ITEM HOVER */
    .st-key-sidebar_nav_{index} button:active {{
        background: #BFEAF5 !important;
    }}
    """

    # NAVIGATION LOGO
    if image_data:
        css += f"""
        .st-key-sidebar_nav_{index} button::before {{
            content: "";
            position: absolute;
            left: {icon_left};
            top: 50%;
            transform: translateY(-50%);
            width: 27px;
            height: 27px;
            background-image: url("{image_data}");
            background-size: contain;
            background-repeat: no-repeat;
            background-position: center;
        }}
        """


css += """
</style>
"""

st.sidebar.markdown(
    css,
    unsafe_allow_html=True
)


# DASHBOARD PARENT NAVIGATION
st.sidebar.button(
    "Dashboard",
    key="sidebar_nav_0",
    use_container_width=True,
    on_click=navigate_to,
    args=("Dashboard",)
)


# INDENTED SUBNAVIGATION
for index, (label, filename) in enumerate(
    navigation_items[1:],
    start=1
):

    st.sidebar.button(
        label,
        key=f"sidebar_nav_{index}",
        use_container_width=True,
        on_click=navigate_to,
        args=(label,)
    )


# CURRENT PAGE
page = st.session_state["customer_navigation"]


# PAGE ROUTING
if page == "Dashboard":

    customer_dashboard.render()

elif page == "New Laundry":

    place_order.render()

elif page in [
    "Active Orders",
    "Payment",
    "Today's Order"
]:

    my_orders.render()
