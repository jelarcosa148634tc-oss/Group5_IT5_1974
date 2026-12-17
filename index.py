import streamlit as st
import base64
from pathlib import Path

from styles import load_styles
from services_guard import initialize_db
import customer_auth
import customer_ui

from pages import (
    customer_dashboard,
    place_order,
    my_orders,
)


def find_logo():
    """The logo is IWISHYOUWASHHERE.png (falls back to the old .jpg)."""
    for name in ("IWISHYOUWASHHERE.png", "IWISHYOUWASHHERE.jpg"):
        path = Path("assets") / name

        if path.exists():
            return path

    return None


logo_file = find_logo()

st.set_page_config(
    page_title="I WISH YOU WASH HERE",
    page_icon=str(logo_file) if logo_file else None,
    layout="wide"
)

load_styles()
initialize_db()

customer_auth.ensure_tables()
customer_auth.expire_overdue()     # 7:00 PM requests are closed
customer_auth.restore_session()    # stay logged in after a browser refresh


def get_image_data(filename):
    image_path = Path("assets") / filename

    if not image_path.exists():
        return ""

    image_data = base64.b64encode(
        image_path.read_bytes()
    ).decode()

    return f"data:image/png;base64,{image_data}"


def navigate_to(page):
    st.session_state["customer_navigation"] = page

    for key in list(st.session_state.keys()):

        if key.startswith("edit_order_"):
            st.session_state[key] = False

        elif key.startswith("confirm_cancel_"):
            st.session_state[key] = False


if "customer_navigation" not in st.session_state:
    st.session_state["customer_navigation"] = "Dashboard"

if logo_file:

    mime = "jpeg" if logo_file.suffix.lower() in (".jpg", ".jpeg") else "png"

    logo_base64 = base64.b64encode(
        logo_file.read_bytes()
    ).decode()

    st.sidebar.markdown(
        f"""
        <div style="
            width: 100%;
            display: flex;
            justify-content: center;
            align-items: center;
            margin: 0 auto -62px auto;
            padding: 0;
            transform: translateY(-70px);
        ">
            <img
                src="data:image/{mime};base64,{logo_base64}"
                style="
                    display: block;
                    width: 190px;
                    height: auto;
                    object-fit: contain;
                    margin: 0 auto;
                    pointer-events: none;
                    user-select: none;
                "
            >
        </div>
        """,
        unsafe_allow_html=True
    )

navigation_items = [
    ("Dashboard", "home.png"),
    ("New Laundry", "blue_add.png"),
    ("Active Orders", "green_clean_clothes.png"),
    ("Payment", "orange_hand.png"),
    ("Today's Order", "red_clipboard.png")
]

css = """
<style>

[data-testid="stSidebar"] hr {
    display: none !important;
}

[data-testid="stSidebar"] .stRadio > label {
    display: none !important;
}

[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.35rem;
}

[data-testid="stSidebar"],
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"] {
    overflow-x: clip !important;
}

[data-testid="stSidebar"] button,
[data-testid="stSidebar"] button > div {
    box-sizing: border-box !important;
    max-width: 100% !important;
}

[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"],
[data-testid="collapsedControl"] {
    display: none !important;
}

"""

for index, (label, filename) in enumerate(navigation_items):

    image_data = get_image_data(filename)

    active = (
        st.session_state["customer_navigation"] == label
    )

    background = "#BFEAF5" if active else "transparent"
    text_color = "#10132F" if active else "#FFFFFF"

    css += f"""
    .st-key-sidebar_nav_{index} {{
        width: 100%;
    }}

    .st-key-sidebar_nav_{index} button {{
        position: relative !important;
        width: 100% !important;
        min-height: 50px !important;
        background: {background} !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 6px 12px !important;
        box-shadow: none !important;
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
    }}

    .st-key-sidebar_nav_{index} button > div {{
        width: 100% !important;
        display: flex !important;
        justify-content: flex-start !important;
        align-items: center !important;
        padding-left: 58px !important;
        text-align: left !important;
    }}

    .st-key-sidebar_nav_{index} button p {{
        color: {text_color} !important;
        font-size: 16.5px !important;
        font-weight: 700 !important;
        text-align: left !important;
        margin: 0 !important;
    }}

    .st-key-sidebar_nav_{index} button:hover {{
        background: #20294F !important;
    }}

    .st-key-sidebar_nav_{index} button:hover p {{
        color: #FFFFFF !important;
    }}
    """

    if image_data:
        css += f"""
        .st-key-sidebar_nav_{index} button::before {{
            content: "";
            position: absolute;
            left: 12px;
            top: 50%;
            transform: translateY(-50%);
            width: 36px;
            height: 36px;
            box-sizing: border-box;
            padding: 6px;
            border-radius: 11px;
            background-color: #FFFFFF;
            background-image: url("{image_data}");
            background-origin: content-box;
            background-size: contain;
            background-repeat: no-repeat;
            background-position: center;
            box-shadow: 0 3px 9px rgba(0,0,0,.28);
        }}
        """

css += """
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.45rem; }
.st-key-sidebar_nav_0 { margin-top: 4px; }
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    position: relative !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding-bottom: 90px !important;
}
.st-key-customer_logout {
    position: absolute !important; left: 14px; right: 14px; bottom: 16px;
    width: auto !important; z-index: 50;
}
.st-key-customer_logout button {
    background: rgba(255,255,255,.14) !important;
    border: 1px solid rgba(255,255,255,.45) !important;
    border-radius: 9px !important;
    min-height: 42px !important;
}
.st-key-customer_logout button p {
    color: #FFFFFF !important; font-size: 15px !important;
    font-weight: 700 !important;
}
.st-key-customer_logout button:hover { background: #B42318 !important; }
</style>"""


st.sidebar.markdown(css, unsafe_allow_html=True)

st.sidebar.button(
    "Dashboard",
    key="sidebar_nav_0",
    use_container_width=True,
    on_click=navigate_to,
    args=("Dashboard",)
)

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


def log_out_customer():
    customer_auth.logout()
    st.session_state["customer_navigation"] = "Dashboard"


if customer_auth.current_user():
    st.sidebar.button(
        "Log out",
        key="customer_logout",
        use_container_width=True,
        on_click=log_out_customer
    )

customer_ui.render_topbar()

page = st.session_state["customer_navigation"]

if page == "Dashboard":
    customer_dashboard.render()

elif page == "New Laundry":
    customer_ui.render_new_laundry(place_order)

elif page == "Today's Order":
    my_orders.render(page)

elif not customer_auth.current_user():
    customer_ui.guest_prompt(page)

else:
    my_orders.render(page)