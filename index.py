import streamlit as st
import base64
from pathlib import Path

from styles import load_styles
from database import initialize_db

from pages import (
    customer_dashboard,
    place_order,
    my_orders,
    payments,
    staff_dashboard,
    pending_orders,
    receive_laundry,
    update_status,
    admin_dashboard,
    manage_services,
    manage_orders,
    manage_staff,
    reports
)

st.set_page_config(
    page_title="I WISH YOU WASH HERE",
    page_icon="assets/IWISHYOUWASHHERE.jpg",
    layout="wide"
)

load_styles()
initialize_db()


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

if "user_role" not in st.session_state:
    st.session_state["user_role"] = "Customer"

if "admin_navigation" not in st.session_state:
    st.session_state["admin_navigation"] = "Dashboard"


# logo_path = Path("assets") / "IWISHYOUWASHHERE.jpg"

# if logo_path.exists():
#     logo_base64 = base64.b64encode(
#         logo_path.read_bytes()
#     ).decode()

#     st.sidebar.markdown(
#         f"""
#         <div style="
#             width: 100%;
#             display: flex;
#             justify-content: center;
#             align-items: center;
#             margin: 0 auto 1px auto;
#             padding: 0;
#             transform: translateY(-70px);
#         ">
#             <img
#                 src="data:image/jpeg;base64,{logo_base64}"
#                 style="
#                     display: block;
#                     width: 210px;
#                     height: auto;
#                     object-fit: contain;
#                     margin: 0 auto;
#                     pointer-events: none;
#                     user-select: none;
#                 "
#             >
#         </div>
#         """,
#         unsafe_allow_html=True
#     )


# =====================================================
# ROLE NAVIGATION SETTINGS
# =====================================================

role = st.session_state["user_role"]

if "staff_navigation" not in st.session_state:
    st.session_state["staff_navigation"] = "Dashboard"


# =====================================================
# CUSTOMER SIDEBAR
# =====================================================

if role == "Customer":

    logo_path = Path("assets") / "IWISHYOUWASHHERE.jpg"

    if logo_path.exists():

        logo_base64 = base64.b64encode(
            logo_path.read_bytes()
        ).decode()

        st.sidebar.markdown(
            f"""
            <div style="
                width: 100%;
                display: flex;
                justify-content: center;
                align-items: center;
                margin: 0 auto 1px auto;
                padding: 0;
                transform: translateY(-70px);
            ">
                <img
                    src="data:image/jpeg;base64,{logo_base64}"
                    style="
                        display: block;
                        width: 210px;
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
        .st-key-sidebar_nav_{index} {{
            width: 100%;
        }}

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
        }}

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

    css += "</style>"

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


# =====================================================
# STAFF SIDEBAR
# =====================================================

elif role == "Staff":

    st.sidebar.markdown(
        """
        <style>

        [data-testid="stSidebar"] {
            background-color: #176B4A !important;
        }

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: white;
        }

        [data-testid="stSidebar"] .stSelectbox label {
            color: white !important;
        }

        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            gap: 0.35rem;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

    staff_logo = Path("assets") / "IWISHYOUWASHHERE_STAFF.png"

    if staff_logo.exists():

        logo_base64 = base64.b64encode(
            staff_logo.read_bytes()
        ).decode()

        st.sidebar.markdown(
            f"""
            <div style="
                width: 100%;
                display: flex;
                justify-content: center;
                align-items: center;
                margin: 0 auto 1px auto;
                padding: 0;
                transform: translateY(-70px);
            ">
                <img
                    src="data:image/png;base64,{logo_base64}"
                    style="
                        display: block;
                        width: 210px;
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

    staff_navigation_items = [
        ("Dashboard", "dashboard.png"),
        ("Pending Orders", "file.png"),
        ("Receive Laundry", "package.png"),
        ("Payments", "wallet.png"),
        ("Update Order Status", "sync.png")
    ]

    staff_css = "<style>"

    for index, (label, filename) in enumerate(staff_navigation_items):

        image_data = get_image_data(filename)

        active = (
            st.session_state["staff_navigation"] == label
        )

        background = "#D4E9D9" if active else "transparent"
        text_color = "#176B4A" if active else "#FFFFFF"

        staff_css += f"""
        .st-key-staff_nav_{index} button {{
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
        }}

        .st-key-staff_nav_{index} button > div {{
            width: 100% !important;
            display: flex !important;
            justify-content: flex-start !important;
            align-items: center !important;
            padding-left: 48px !important;
            text-align: left !important;
        }}

        .st-key-staff_nav_{index} button p {{
            color: {text_color} !important;
            font-size: 15px !important;
            font-weight: 600 !important;
            margin: 0 !important;
        }}

        .st-key-staff_nav_{index} button:hover {{
            background: #245F46 !important;
        }}

        .st-key-staff_nav_{index} button:hover p {{
            color: #FFFFFF !important;
        }}
        """

        if image_data:
            staff_css += f"""
            .st-key-staff_nav_{index} button::before {{
                content: "";
                position: absolute;
                left: 14px;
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

    staff_css += "</style>"

    st.sidebar.markdown(
        staff_css,
        unsafe_allow_html=True
    )

    for index, (label, filename) in enumerate(staff_navigation_items):

        if st.sidebar.button(
            label,
            key=f"staff_nav_{index}",
            use_container_width=True
        ):
            st.session_state["staff_navigation"] = label
            st.rerun()

# =====================================================
# ADMIN SIDEBAR
# =====================================================

elif role == "Admin":

    st.sidebar.markdown(
        """
        <style>
        [data-testid="stSidebar"] {
            background-color: #173F73 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    admin_logo = Path("assets") / "IWISHYOUWASHHERE_ADMIN.png"

    if admin_logo.exists():

        logo_base64 = base64.b64encode(
            admin_logo.read_bytes()
        ).decode()

        st.sidebar.markdown(
            f"""
            <div style="
                width: 100%;
                display: flex;
                justify-content: center;
                align-items: center;
                margin: 0 auto 1px auto;
                padding: 0;
                transform: translateY(-70px);
            ">
                <img
                    src="data:image/png;base64,{logo_base64}"
                    style="
                        display: block;
                        width: 210px;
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

    admin_navigation_items = [
        ("Dashboard", "dashboard.png"),
        ("Manage Services", "setting.png"),
        ("Manage Orders", "wirte.png"),
        ("Manage Staff", "user.png"),
        ("Reports", "growth-graph.png")
    ]

    admin_css = """
    <style>

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0.35rem;
    }

    """

    for index, (label, filename) in enumerate(admin_navigation_items):

        image_data = get_image_data(filename)

        active = (
            st.session_state["admin_navigation"] == label
        )

        background = "#D8E6F7" if active else "transparent"
        text_color = "#173F73" if active else "#FFFFFF"

        admin_css += f"""
        .st-key-admin_nav_{index} {{
            width: 100%;
        }}

        .st-key-admin_nav_{index} button {{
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
        }}

        .st-key-admin_nav_{index} button > div {{
            width: 100% !important;
            display: flex !important;
            justify-content: flex-start !important;
            align-items: center !important;
            padding-left: 48px !important;
            text-align: left !important;
        }}

        .st-key-admin_nav_{index} button p {{
            color: {text_color} !important;
            font-size: 15px !important;
            font-weight: 600 !important;
            text-align: left !important;
            margin: 0 !important;
        }}

        .st-key-admin_nav_{index} button:hover {{
            background: #245A91 !important;
        }}

        .st-key-admin_nav_{index} button:hover p {{
            color: #FFFFFF !important;
        }}
        """

        if image_data:
            admin_css += f"""
            .st-key-admin_nav_{index} button::before {{
                content: "";
                position: absolute;
                left: 14px;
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

    admin_css += "</style>"

    st.sidebar.markdown(admin_css, unsafe_allow_html=True)

    for index, (label, filename) in enumerate(admin_navigation_items):

        if st.sidebar.button(
            label,
            key=f"admin_nav_{index}",
            use_container_width=True
        ):
            st.session_state["admin_navigation"] = label
            st.rerun()

# =====================================================
# SWITCH ROLE DROPDOWN
# =====================================================

st.sidebar.markdown("---")

st.sidebar.markdown("**Switch Role**")

selected_role = st.sidebar.selectbox(
    "Select Role",
    ["Customer", "Staff", "Admin"],
    index=["Customer", "Staff", "Admin"].index(
        st.session_state["user_role"]
    ),
    key="role_selector"
)

if selected_role != st.session_state["user_role"]:

    st.session_state["user_role"] = selected_role

    st.rerun()


# =====================================================
# MAIN PAGE CONTENT
# =====================================================

if role == "Customer":

    page = st.session_state["customer_navigation"]

    if page == "Dashboard":
        customer_dashboard.render()

    elif page == "New Laundry":
        place_order.render()

    elif page == "Active Orders":
        my_orders.render(page)

    elif page == "Payment":
        my_orders.render(page)
        
    elif page == "Today's Order":
        my_orders.render(page)


elif role == "Staff":

    page = st.session_state["staff_navigation"]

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


elif role == "Admin":

    page = st.session_state["admin_navigation"]

    if page == "Dashboard":
        admin_dashboard.render()

    elif page == "Manage Services":
        manage_services.render()

    elif page == "Manage Orders":
        manage_orders.render()

    elif page == "Manage Staff":
        manage_staff.render()

    elif page == "Reports":
        reports.render()