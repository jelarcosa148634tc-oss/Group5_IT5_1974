"""ADMIN / STAFF PORTAL  -  run with:  streamlit run portal.py

One login form for both roles.  Admin and Staff accounts live in the same
database (see auth_store.py); the role decides which pages are shown.
The customer website stays in index.py.
"""

import base64
import html
import time
from pathlib import Path

import streamlit as st

from styles import load_styles
from database import initialize_db
import auth_store
import customer_auth
import database

customer_auth.ensure_tables()
customer_auth.expire_overdue()

if not hasattr(database, "_orig_get_orders"):
    database._orig_get_orders = database.get_orders

database.get_orders = lambda: customer_auth.exclude_expired(
    database._orig_get_orders()
)

from pages import (
    staff_dashboard,
    pending_orders,
    receive_laundry,
    payments,
    update_status,
    admin_dashboard,
    manage_services,
    manage_orders,
    manage_staff,
    reports
)


def find_asset(*names):
    for name in names:
        path = Path("assets") / name
        if path.exists():
            return path
    return None


logo_file = find_asset("IWISHYOUWASHHERE.png", "IWISHYOUWASHHERE.jpg")

st.set_page_config(
    page_title="I WISH YOU WASH HERE - Staff Portal",
    page_icon=str(logo_file) if logo_file else None,
    layout="wide"
)

load_styles()
initialize_db()
auth_store.ensure_tables()


def get_image_data(filename):
    path = Path("assets") / filename

    if not path.exists():
        return ""

    data = base64.b64encode(path.read_bytes()).decode()
    return f"data:image/png;base64,{data}"


def logo_data(path):
    if not path:
        return ""

    mime = "jpeg" if path.suffix.lower() in (".jpg", ".jpeg") else "png"
    data = base64.b64encode(path.read_bytes()).decode()
    return f"data:image/{mime};base64,{data}"


@st.cache_resource(show_spinner=False)
def login_background():
    """assets/admin-staff-login.jpeg as a data URL ('' if the file is missing)."""

    for name in ("admin-staff-login.jpeg", "admin-staff-login.jpg",
                 "admin-staff-login.png"):
        path = Path("assets") / name

        if path.exists():
            mime = "png" if path.suffix.lower() == ".png" else "jpeg"
            data = base64.b64encode(path.read_bytes()).decode()
            return f"data:image/{mime};base64,{data}"

    return ""


def background_css(url):
    """The design image is only the page background (no text/card in it)."""

    return f"""
<style>
html body .stApp {{
    background: #CFE9FB url("{url}") center center / cover no-repeat fixed !important;
}}
html body [data-testid="stMain"] .block-container {{ padding-top: 8vh !important; }}
html body [data-testid="stMain"] div.st-key-login_card {{
    max-width: 520px !important; margin: 0 auto !important;
    padding: 28px 40px 26px 40px !important;
    border-top: none !important;
}}
</style>
"""


if "auth" not in st.session_state:
    st.session_state["auth"] = None

if "auth_view" not in st.session_state:
    st.session_state["auth_view"] = "login"

MAX_TRIES = 5
LOCK_SECONDS = 30


def log_out():
    for key in ("auth", "staff_navigation", "admin_navigation",
                "new_code", "login_error", "register_error"):
        st.session_state.pop(key, None)

    st.session_state["auth"] = None
    st.session_state["auth_view"] = "login"


LOGIN_CSS = """
<style>
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"],
[data-testid="stHeader"],
[data-testid="stToolbar"] { display: none !important; }

html body .stApp {
    background:
        radial-gradient(620px 420px at 6% 8%, rgba(255,255,255,.95), transparent 65%),
        radial-gradient(760px 520px at 0% 108%, rgba(11,16,51,.55), transparent 62%),
        radial-gradient(720px 520px at 104% 100%, rgba(30,111,184,.55), transparent 62%),
        radial-gradient(560px 380px at 100% 0%, rgba(255,255,255,.85), transparent 65%),
        linear-gradient(135deg, #EAF6FF 0%, #CFE9FB 48%, #A9D6F5 100%) !important;
}
html body [data-testid="stAppViewContainer"],
html body [data-testid="stMain"],
html body [data-testid="stMainBlockContainer"] {
    background: transparent !important;
}
[data-testid="stMain"] .block-container {
    max-width: 1400px !important;
    padding-top: 5vh !important;
}

.lg-hero { padding: 15vh 0 0 4vw; }
.lg-hero-1 {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 76px; font-weight: 900; line-height: 1.05; color: #0B1033;
}
.lg-hero-2 {
    font-family: Georgia, "Times New Roman", serif; font-style: italic;
    font-size: 76px; font-weight: 900; line-height: 1.1; color: #1E6FB8;
}
.lg-hero-bar {
    width: 150px; height: 7px; border-radius: 7px; margin: 18px 0 20px 0;
    background: linear-gradient(90deg, #0B1033, #1E6FB8, #5BA8F2);
}
.lg-hero-3 {
    color: #0B1033; font-size: 20px; font-weight: 800;
    letter-spacing: .14em; text-transform: uppercase;
}
.lg-hero-4 { color: #1B3A6B; font-size: 19px; font-weight: 600; margin-top: 6px; }

html body [data-testid="stMain"] div.st-key-login_card {
    background: linear-gradient(170deg, #FFFFFF 0%, #F1F7FE 100%) !important;
    border: 1px solid rgba(255,255,255,.9) !important;
    border-top: 10px solid #0B1033 !important;
    border-radius: 32px !important;
    padding: 30px 44px 30px 44px !important;
    box-shadow: 0 30px 70px rgba(11,16,51,.30) !important;
}
.lg-logo { text-align: center; }
.lg-logo img {
    width: 128px; height: 128px; object-fit: contain; border-radius: 26px;
    background: #0A0F2E; display: inline-block;
    box-shadow: 0 12px 28px rgba(11,16,51,.35);
}
.lg-title {
    text-align: center; color: #0B1033; font-size: 28px;
    font-weight: 900; margin-top: 14px;
}
.lg-sub {
    text-align: center; color: #1B3A6B; font-size: 17px;
    font-weight: 600; margin: 2px 0 14px 0;
}
.lg-error {
    background: #FDE8E7; border: 1px solid #F4B4AF; color: #7A1A12;
    border-radius: 14px; padding: 11px 14px; font-size: 15px;
    font-weight: 700; margin: 4px 0 10px 0;
}
.lg-ok {
    background: #DCFCE7; border: 1px solid #86EFAC; color: #14532D;
    border-radius: 14px; padding: 11px 14px; font-size: 15px;
    font-weight: 700; margin: 4px 0 10px 0;
}

html body [data-testid="stMain"] div.st-key-login_card label p {
    color: #0B1033 !important; font-size: 15px !important;
    font-weight: 800 !important;
}
html body [data-testid="stMain"] div.st-key-login_card [data-testid="stTextInputRootElement"],
html body [data-testid="stMain"] div.st-key-login_card div[data-baseweb="input"],
html body [data-testid="stMain"] div.st-key-login_card div[data-baseweb="base-input"] {
    background: #FFFFFF !important; border-radius: 999px !important;
    border: 1.5px solid #A9C6E8 !important; box-shadow: none !important;
}
html body [data-testid="stMain"] div.st-key-login_card [data-testid="stTextInputRootElement"]:focus-within {
    border-color: #1E6FB8 !important;
    box-shadow: 0 0 0 3px rgba(30,111,184,.25) !important;
}
html body [data-testid="stMain"] div.st-key-login_card [data-testid="stTextInputRootElement"] > div,
html body [data-testid="stMain"] div.st-key-login_card div[data-baseweb="input"] > div,
html body [data-testid="stMain"] div.st-key-login_card div[data-baseweb="base-input"] {
    background: transparent !important; border: none !important;
}
html body [data-testid="stMain"] div.st-key-login_card input {
    background: transparent !important; color: #0B1033 !important;
    font-size: 17px !important; font-weight: 600 !important;
    padding: 14px 22px !important; height: 54px !important;
}
html body [data-testid="stMain"] div.st-key-login_card [data-testid="stFormSubmitButton"] button {
    height: 58px !important; border-radius: 999px !important; border: none !important;
    background: linear-gradient(135deg, #0B1033 0%, #1B3A7A 100%) !important;
    box-shadow: 0 12px 26px rgba(11,16,51,.40) !important;
    transition: transform .15s ease, box-shadow .15s ease, background .15s ease !important;
}
html body [data-testid="stMain"] div.st-key-login_card [data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important; font-size: 19px !important; font-weight: 800 !important;
}
html body [data-testid="stMain"] div.st-key-login_card [data-testid="stFormSubmitButton"] button:hover {
    background: linear-gradient(135deg, #1B3A7A 0%, #1E6FB8 100%) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 16px 32px rgba(30,111,184,.50) !important;
}
html body [data-testid="stMain"] div.st-key-login_card form {
    border: none !important; padding: 0 !important; background: transparent !important;
}

html body [data-testid="stMain"] div[class*="st-key-lg_link"] button {
    background: transparent !important; border: none !important;
    box-shadow: none !important; min-height: 40px !important;
}
html body [data-testid="stMain"] div[class*="st-key-lg_link"] button p {
    color: #1E6FB8 !important; font-size: 18px !important;
    font-weight: 800 !important;
}
html body [data-testid="stMain"] div[class*="st-key-lg_link"] button:hover p {
    color: #0B1033 !important; text-decoration: underline !important;
}
</style>
"""


def show_login_page():

    st.markdown(LOGIN_CSS, unsafe_allow_html=True)

    bg_url = login_background()

    if bg_url:
        st.markdown(background_css(bg_url), unsafe_allow_html=True)

    view = st.session_state["auth_view"]

    hero, card_col = st.columns([1.15, 1], gap="large")

    with hero:
        st.markdown(
            '<div class="lg-hero">'
            '<div class="lg-hero-1">Fresh Laundry,</div>'
            '<div class="lg-hero-2">Done Right.</div>'
            '<div class="lg-hero-bar"></div>'
            '<div class="lg-hero-3">I Wish You Wash Here</div>'
            '<div class="lg-hero-4">Admin &amp; Staff Portal</div></div>',
            unsafe_allow_html=True
        )

    with card_col:

        with st.container(key="login_card"):

            logo_html = (
                f'<div class="lg-logo"><img src="{logo_data(logo_file)}" '
                f'alt=""></div>' if logo_file else ""
            )

            subtitle = (
                "Sign in to continue" if view == "login"
                else "Create your staff account"
            )

            st.markdown(
                f'{logo_html}<div class="lg-title">I WISH YOU WASH HERE</div>'
                f'<div class="lg-sub">{subtitle}</div>',
                unsafe_allow_html=True
            )

            notice = st.session_state.pop("login_notice", None)

            if notice:
                st.markdown(f'<div class="lg-ok">{html.escape(notice)}</div>',
                            unsafe_allow_html=True)

            if view == "login":
                login_form()
            else:
                register_form()


def login_form():

    locked_for = max(
        0, int(st.session_state.get("lock_until", 0) - time.time())
    )

    error = st.session_state.pop("login_error", None)

    if locked_for:
        error = (f"Too many failed attempts. Try again in "
                 f"{locked_for} second(s).")

    if error:
        st.markdown(f'<div class="lg-error">{html.escape(error)}</div>',
                    unsafe_allow_html=True)

    with st.form("login_form", border=False):

        email = st.text_input("Email Address", key="login_email")
        password = st.text_input("Password", type="password",
                                 key="login_password")

        submitted = st.form_submit_button("Sign In",
                                          use_container_width=True)

    if submitted:

        if locked_for:
            st.rerun()

        if not email.strip() or not password:
            st.session_state["login_error"] = (
                "Please enter your email and password."
            )
            st.rerun()

        user = auth_store.authenticate(email, password)

        if user:
            st.session_state["login_fails"] = 0
            st.session_state["auth"] = user
            st.rerun()

        fails = st.session_state.get("login_fails", 0) + 1
        st.session_state["login_fails"] = fails

        if fails >= MAX_TRIES:
            st.session_state["lock_until"] = time.time() + LOCK_SECONDS
            st.session_state["login_fails"] = 0

        st.session_state["login_error"] = "Incorrect email or password."
        st.rerun()

    with st.container(key="lg_link_register"):
        if st.button("Register as Staff", use_container_width=True):
            st.session_state["auth_view"] = "register"
            st.rerun()


def register_form():

    error = st.session_state.pop("register_error", None)

    if error:
        st.markdown(f'<div class="lg-error">{html.escape(error)}</div>',
                    unsafe_allow_html=True)

    with st.form("register_form", border=False):

        first_col, last_col = st.columns(2)

        with first_col:
            first = st.text_input("First Name", key="reg_first")

        with last_col:
            last = st.text_input("Last Name", key="reg_last")

        email = st.text_input("Email Address", key="reg_email")
        password = st.text_input("Password", type="password", key="reg_pass",
                                 help="At least 6 characters.")
        code = st.text_input("Staff Access Code", key="reg_code",
                             placeholder="STAFF-XXXX-XXXX")

        submitted = st.form_submit_button("Create Staff Account",
                                          use_container_width=True)

    if submitted:

        ok, message = auth_store.register_staff(
            first, last, email, password, code
        )

        if ok:
            st.session_state["auth_view"] = "login"
            st.session_state["login_notice"] = (
                "Account created! You can now sign in."
            )

        else:
            st.session_state["register_error"] = message

        st.rerun()

    with st.container(key="lg_link_back"):
        if st.button("Back to Sign In", use_container_width=True):
            st.session_state["auth_view"] = "login"
            st.rerun()

THEMES = {
    "Staff": {
        "prefix": "staff_nav", "state": "staff_navigation",
        "logo": "IWISHYOUWASHHERE_STAFF.png",
        "bg": "#176B4A", "active_bg": "#D4E9D9", "active_text": "#0F4D35",
        "hover": "#1F8259", "chip": "#EAF7F0",
        "items": [
            ("Dashboard", "dashboard.png"),
            ("Pending Orders", "file.png"),
            ("Receive Laundry", "package.png"),
            ("Payments", "wallet.png"),
            ("Update Order Status", "sync.png"),
        ],
    },
    "Admin": {
        "prefix": "admin_nav", "state": "admin_navigation",
        "logo": "IWISHYOUWASHHERE_ADMIN.png",
        "bg": "#173F73", "active_bg": "#D8E6F7", "active_text": "#0F2F5C",
        "hover": "#245A91", "chip": "#EAF2FC",
        "items": [
            ("Dashboard", "dashboard.png"),
            ("Manage Services", "setting.png"),
            ("Manage Orders", "wirte.png"),
            ("Manage Staff", "user.png"),
            ("Reports", "growth-graph.png"),
        ],
    },
}


def build_sidebar(role, user):

    cfg = THEMES[role]
    prefix = cfg["prefix"]
    state = cfg["state"]

    if state not in st.session_state:
        st.session_state[state] = "Dashboard"

    css = f"""
    <style>
    [data-testid="stSidebar"] {{
        background-color: {cfg["bg"]} !important;
    }}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
        color: white;
    }}
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
        gap: 0.45rem;
    }}
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="stExpandSidebarButton"] {{ display: none !important; }}
    .st-key-{prefix}_0 {{ margin-top: 4px; }}
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
        padding-bottom: 110px !important;
    }}
    """

    for index, (label, filename) in enumerate(cfg["items"]):

        image_data = get_image_data(filename)
        active = st.session_state[state] == label

        background = cfg["active_bg"] if active else "transparent"
        text_color = cfg["active_text"] if active else "#FFFFFF"

        css += f"""
        .st-key-{prefix}_{index} button {{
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
        .st-key-{prefix}_{index} button > div {{
            width: 100% !important;
            display: flex !important;
            justify-content: flex-start !important;
            align-items: center !important;
            padding-left: 58px !important;
            text-align: left !important;
        }}
        .st-key-{prefix}_{index} button p {{
            color: {text_color} !important;
            font-size: 16.5px !important;
            font-weight: 700 !important;
            margin: 0 !important;
        }}
        .st-key-{prefix}_{index} button:hover {{
            background: {cfg["hover"]} !important;
        }}
        .st-key-{prefix}_{index} button:hover p {{
            color: #FFFFFF !important;
        }}
        """

        if image_data:
            css += f"""
            .st-key-{prefix}_{index} button::before {{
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
                background-color: {cfg["chip"]};
                background-image: url("{image_data}");
                background-origin: content-box;
                background-size: contain;
                background-repeat: no-repeat;
                background-position: center;
                box-shadow: 0 3px 9px rgba(0,0,0,.28);
            }}
            """

    css += f"""
    .st-key-logout_btn button {{
        background: rgba(255,255,255,.14) !important;
        border: 1px solid rgba(255,255,255,.45) !important;
        border-radius: 9px !important;
        min-height: 42px !important;
    }}
    .st-key-logout_btn button p {{
        color: #FFFFFF !important; font-size: 15px !important;
        font-weight: 700 !important;
    }}
    .st-key-logout_btn button:hover {{ background: #B42318 !important; }}
    </style>
    """

    st.sidebar.markdown(css, unsafe_allow_html=True)

    logo = Path("assets") / cfg["logo"]

    if logo.exists():
        data = base64.b64encode(logo.read_bytes()).decode()

        st.sidebar.markdown(
            f"""
            <div style="
                width: 100%; display: flex; justify-content: center;
                align-items: center; margin: 0 auto -62px auto; padding: 0;
                transform: translateY(-70px);
            ">
                <img src="data:image/png;base64,{data}" style="
                    display: block; width: 190px; height: auto;
                    object-fit: contain; margin: 0 auto;
                    pointer-events: none; user-select: none;">
            </div>
            """,
            unsafe_allow_html=True
        )

    for index, (label, filename) in enumerate(cfg["items"]):

        if st.sidebar.button(
            label, key=f"{prefix}_{index}", use_container_width=True
        ):
            st.session_state[state] = label
            st.rerun()

    profile_card(role, user)


PERSON_ICON = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
    "stroke='white' stroke-width='2' stroke-linecap='round' "
    "stroke-linejoin='round'><circle cx='12' cy='8' r='4'/>"
    "<path d='M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7'/></svg>"
)


def initials_of(user):
    first = (user.get("first") or user.get("name", "?")).strip()[:1]
    last = (user.get("last") or "").strip()[:1]
    return (first + last).upper() or "?"


def profile_card(role, user):
    """Profile at the bottom of the sidebar. Click it to see the account
    info and the Log out button."""

    is_admin = role == "Admin"

    if is_admin:
        card, card_hover, avatar, pop = "#12437E", "#1A5499", "#4DA3F0", "#0E3366"
    else:
        card, card_hover, avatar, pop = "#12724F", "#188A60", "#3DDC8E", "#0F5A3E"
    name = "Administrator" if is_admin else user["name"]

    if is_admin:
        avatar_css = (
            f'content: ""; background-image: url("{PERSON_ICON}");'
            'background-size: 30px; background-repeat: no-repeat;'
            'background-position: center;'
        )
    else:
        avatar_css = (
            f'content: "{html.escape(initials_of(user))}"; color: #FFFFFF;'
            'font-size: 22px; font-weight: 800; letter-spacing: .02em;'
            'display: flex; align-items: center; justify-content: center;'
        )

    pal = (
        {"card": "#0F3B66", "card_hover": "#154A80", "avatar": "#2F80D0",
         "pop": "#0C2A4D", "line": "rgba(160,200,245,.35)"}
        if is_admin else
        {"card": "#0F5A3C", "card_hover": "#146E49", "avatar": "#2FBF7A",
         "pop": "#0C3F2B", "line": "rgba(170,235,200,.35)"}
    )

    box = 'section[data-testid="stSidebar"] div.st-key-profile_box'
    trig = box + ' [data-testid="stPopover"] button'

    st.markdown(f"""
    <style>
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
        position: relative !important;
    }}
    {box} {{
        position: absolute !important; left: 14px; right: 14px; bottom: 12px;
        z-index: 50; width: auto !important;
    }}
    {box} [data-testid="stPopover"] {{ width: 100% !important; }}
    {trig} {{
        position: relative !important; width: 100% !important;
        min-height: 72px !important; border-radius: 16px !important;
        background: {pal["card"]} !important;
        border: 1px solid {pal["line"]} !important;
        box-shadow: 0 8px 20px rgba(0,0,0,.30) !important;
        padding: 10px 14px 10px 76px !important;
        justify-content: center !important; text-align: center !important;
        transition: background .15s ease, transform .15s ease !important;
    }}
    {trig}:hover {{
        background: {pal["card_hover"]} !important;
        transform: translateY(-2px) !important;
    }}
    {trig}::before {{
        {avatar_css}
        position: absolute; left: 14px; top: 50%; transform: translateY(-50%);
        width: 48px; height: 48px; border-radius: 50%;
        background-color: {pal["avatar"]}; box-sizing: border-box;
        box-shadow: 0 0 0 3px rgba(255,255,255,.28);
    }}
    {trig} {{
        display: flex !important; align-items: center !important;
        justify-content: center !important;
    }}
    {trig} > div {{
        display: flex !important; align-items: center !important;
        justify-content: center !important; width: 100% !important;
        min-width: 0 !important; height: 100% !important; margin: 0 !important;
        padding: 0 !important;
    }}
    {trig} [data-testid="stMarkdownContainer"] {{
        width: 100% !important; min-width: 0 !important;
        margin: 0 !important; padding: 0 !important;
        display: flex !important; align-items: center !important;
        justify-content: center !important;
    }}
    {trig} p {{
        color: #FFFFFF !important; font-size: 21px !important; letter-spacing: .10em !important;
        font-weight: 800 !important; margin: 0 !important; padding: 0 !important;
        width: auto !important; max-width: 100% !important;
        text-align: center !important; line-height: 1.25 !important;
        white-space: nowrap !important; overflow: hidden !important;
        text-overflow: ellipsis !important; width: 100% !important;
    }}
    {trig} svg,
    {trig} [data-testid="stIconMaterial"],
    {trig} [data-testid="stPopoverButtonIcon"] {{ display: none !important; }}

    [data-testid="stPopoverBody"] {{
        background: {pal["pop"]} !important; border: 1px solid {pal["line"]} !important;
        border-radius: 20px !important; min-width: 320px !important;
        box-shadow: 0 16px 40px rgba(0,0,0,.45) !important;
    }}
    .pf-card {{ display: flex; align-items: center; gap: 16px; padding: 6px 2px 12px 2px; }}
    .pf-avatar {{
        width: 62px; height: 62px; border-radius: 50%; background-color: {pal["avatar"]};
        color: #FFFFFF; font-size: 22px; font-weight: 800; flex: none;
        box-shadow: 0 0 0 3px rgba(255,255,255,.28);
        display: flex; align-items: center; justify-content: center;
        background-repeat: no-repeat; background-position: center; background-size: 30px;
    }}
    .pf-avatar.admin {{ background-image: url("{PERSON_ICON}"); }}
    .pf-name {{ color: #FFFFFF; font-size: 20px; font-weight: 800; }}
    .pf-role {{ color: #D7E3F2; font-size: 14px; font-weight: 700; letter-spacing: .08em; }}
    .pf-row {{ color: #EEF3FA; font-size: 15px; padding: 10px 2px; border-top: 1px solid {pal["line"]}; }}
    .pf-row b {{ color: #FFFFFF; }}
    .st-key-logout_btn button {{ min-height: 46px !important; }}
    </style>
    """, unsafe_allow_html=True)

    avatar_class = "pf-avatar admin" if is_admin else "pf-avatar"
    avatar_text = "" if is_admin else html.escape(initials_of(user))

    with st.sidebar:
        with st.container(key="profile_box"):
            with st.popover(role.upper(), use_container_width=True):

                st.markdown(
                    '<div class="pf-card">'
                    f'<div class="{avatar_class}">'
                    f'{avatar_text}</div><div>'
                    f'<div class="pf-name">{html.escape(name)}</div>'
                    f'<div class="pf-role">{role.upper()}</div></div></div>'
                    f'<div class="pf-row"><b>Email:</b> '
                    f'{html.escape(user["email"])}</div>'
                    f'<div class="pf-row"><b>Role:</b> {role}</div>',
                    unsafe_allow_html=True
                )

                if st.button("Log out", key="logout_btn",
                             use_container_width=True):
                    log_out()
                    st.rerun()

user = st.session_state["auth"]

if not user:

    show_login_page()
    st.stop()

role = "Admin" if user["role"] == "admin" else "Staff"

build_sidebar(role, user)

if role == "Staff":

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

else:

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