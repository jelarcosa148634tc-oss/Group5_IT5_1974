import base64
import html
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import customer_auth as auth

_LOGO = {}


def logo_data():
    if "url" not in _LOGO:
        url = ""

        for name in ("IWISHYOUWASHHERE.png", "IWISHYOUWASHHERE.jpg"):
            path = Path("assets") / name

            if path.exists():
                mime = "jpeg" if path.suffix.lower() == ".jpg" else "png"
                data = base64.b64encode(path.read_bytes()).decode()
                url = f"data:image/{mime};base64,{data}"
                break

        _LOGO["url"] = url

    return _LOGO["url"]


CSS = """<style>
div.st-key-topbar_box {
    position: fixed !important; top: 8px; right: 170px; z-index: 999990;
    width: 240px;
}
div.st-key-topbar_bar {
    position: fixed !important; top: 0; left: 0; right: 0; height: 62px;
    z-index: 999980; background: #FFFFFF; pointer-events: none;
    border-bottom: 1px solid #D5E3EF;
    box-shadow: 0 2px 10px rgba(16,19,47,.08);
}
div.st-key-topbar_box, div.st-key-topbar_edit {
    top: 8px !important; height: 46px !important; margin: 0 !important;
}
div.st-key-topbar_box > div, div.st-key-topbar_edit > div,
div.st-key-topbar_box [data-testid="stElementContainer"],
div.st-key-topbar_edit [data-testid="stElementContainer"],
div.st-key-topbar_box [data-testid="stPopover"] {
    margin: 0 !important; height: 46px !important;
}
div.st-key-topbar_box [data-testid="stPopover"] button,
div.st-key-topbar_edit button,
div.st-key-topbar_box .st-key-topbar_login button {
    height: 46px !important; min-height: 46px !important;
    margin: 0 !important; box-sizing: border-box !important;
}
html body [data-testid="stMainBlockContainer"] { padding-top: 4.4rem !important; }
html body [data-testid="stMainBlockContainer"] h1 {
    padding-top: 0 !important; margin-top: 0 !important;
}
html body [data-testid="stMainBlockContainer"]
[data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] > style:only-child) {
    display: none !important;
}
div.st-key-topbar_edit {
    position: fixed !important; top: 8px; right: 424px; z-index: 999990;
    width: 150px;
}
div.st-key-topbar_edit button {
    min-height: 46px !important; border-radius: 999px !important;
    background: #0B1033 !important; border: none !important;
    box-shadow: 0 4px 14px rgba(16,19,47,.18) !important;
}
div.st-key-topbar_edit button p {
    color: #FFFFFF !important; font-size: 15px !important;
    font-weight: 800 !important;
}
div.st-key-topbar_edit button:hover { background: #1B3A7A !important; }
div.st-key-topbar_box [data-testid="stPopover"] button::after {
    content: ""; position: absolute; right: 16px; top: 50%;
    width: 16px; height: 16px; transform: translateY(-50%);
    background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2364748B' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'><path d='M6 9l6 6 6-6'/></svg>") center/contain no-repeat;
}
div.st-key-topbar_box [data-testid="stPopover"] { width: 100% !important; }
div.st-key-topbar_box [data-testid="stPopover"] button,
div.st-key-topbar_box .st-key-topbar_login button {
    position: relative !important; width: 100% !important;
    min-height: 46px !important; border-radius: 999px !important;
    background: #FFFFFF !important; border: 1px solid #C9DCEB !important;
    box-shadow: 0 4px 14px rgba(16,19,47,.12) !important;
    justify-content: flex-start !important; text-align: left !important;
    padding: 4px 44px 4px 58px !important;
}
div.st-key-topbar_box [data-testid="stPopover"] button:hover,
div.st-key-topbar_box .st-key-topbar_login button:hover {
    box-shadow: 0 8px 20px rgba(16,19,47,.22) !important;
}
div.st-key-topbar_box [data-testid="stPopover"] button::before {
    content: var(--initials); position: absolute; left: 6px; top: 50%;
    transform: translateY(-50%); width: 36px; height: 36px; border-radius: 50%;
    background: #168BD2; color: #FFFFFF; font-size: 15px; font-weight: 800;
    display: flex; align-items: center; justify-content: center;
}
div.st-key-topbar_box [data-testid="stPopover"] button p,
div.st-key-topbar_box .st-key-topbar_login button p {
    color: #10132F !important; font-size: 16px !important;
    font-weight: 800 !important; margin: 0 !important;
    white-space: nowrap !important; overflow: hidden !important;
    text-overflow: ellipsis !important;
}
div.st-key-topbar_box [data-testid="stPopover"] button svg,
div.st-key-topbar_box [data-testid="stPopover"] [data-testid="stIconMaterial"] {
    display: none !important;
}
div.st-key-topbar_box .st-key-topbar_login button {
    padding: 4px 16px !important; justify-content: center !important;
    text-align: center !important;
    background: #0B1033 !important; border-color: #0B1033 !important;
}
div.st-key-topbar_box .st-key-topbar_login button p { color: #FFFFFF !important; }

[data-testid="stPopoverBody"] { border-radius: 18px !important; min-width: 290px !important; }
.cu-card { display: flex; align-items: center; gap: 14px; padding: 4px 2px 10px 2px; }
.cu-avatar {
    width: 56px; height: 56px; border-radius: 50%; background: #168BD2; flex: none;
    color: #FFFFFF; font-size: 20px; font-weight: 800;
    display: flex; align-items: center; justify-content: center;
}
.cu-name { color: #10132F; font-size: 19px; font-weight: 800; }
.cu-mail { color: #475569; font-size: 14px; font-weight: 600; word-break: break-all; }

.cu-lock {
    display: flex; align-items: center; gap: 14px;
    background: #FFFFFF; border: 2px solid #0B1033; border-radius: 16px;
    padding: 16px 20px; margin: 4px 0 14px 0;
    box-shadow: 0 6px 18px rgba(11,16,51,.16);
}
.cu-lock-icon { font-size: 28px; }
.cu-lock-text { color: #0B1033; font-size: 18px; font-weight: 800; }
.cu-lock-sub { color: #334155; font-size: 15px; font-weight: 600; }

div.st-key-nl_locked { position: relative; opacity: .66; filter: grayscale(.2); }
div.st-key-nl_locked::after {
    content: ""; position: absolute; inset: 0; z-index: 50; cursor: pointer;
}
div.st-key-cu_hidden_login {
    position: absolute !important; left: -9999px !important;
    width: 1px !important; height: 1px !important; overflow: hidden !important;
}
div.st-key-cu_hidden_js { height: 0 !important; overflow: hidden !important; }

div.st-key-cu_open_login button {
    background: #0B1033 !important; border: none !important;
    border-radius: 999px !important; min-height: 50px !important;
}
div.st-key-cu_open_login button p {
    color: #FFFFFF !important; font-size: 17px !important; font-weight: 800 !important;
}

div[data-testid="stDialog"] div[role="dialog"] {
    background: linear-gradient(170deg, #FFFFFF 0%, #F1F7FE 100%) !important;
    border-top: 10px solid #0B1033 !important;
    border-radius: 32px !important;
    box-shadow: 0 30px 70px rgba(11,16,51,.45) !important;
}
div[data-testid="stDialog"] div[role="dialog"] h2 {
    color: #0B1033 !important; font-size: 20px !important; font-weight: 900 !important;
    text-align: center !important; width: 100%;
}
.lg-logo { text-align: center; }
.lg-logo img {
    width: 110px; height: 110px; object-fit: contain; border-radius: 24px;
    background: #0A0F2E; box-shadow: 0 12px 28px rgba(11,16,51,.35);
}
.lg-title { text-align: center; color: #0B1033; font-size: 26px; font-weight: 900; margin-top: 12px; }
.lg-sub { text-align: center; color: #1B3A6B; font-size: 17px; font-weight: 600; margin: 2px 0 12px 0; }
.lg-error {
    background: #FDE8E7; border: 1px solid #F4B4AF; color: #7A1A12;
    border-radius: 14px; padding: 11px 14px; font-size: 15px; font-weight: 700; margin: 4px 0 10px 0;
}
div[data-testid="stDialog"] label p {
    color: #0B1033 !important; font-size: 15px !important; font-weight: 800 !important;
}
div[data-testid="stDialog"] [data-testid="stTextInputRootElement"],
div[data-testid="stDialog"] div[data-baseweb="input"],
div[data-testid="stDialog"] div[data-baseweb="base-input"] {
    background: #FFFFFF !important; border-radius: 999px !important;
    border: 1.5px solid #A9C6E8 !important; box-shadow: none !important;
}
div[data-testid="stDialog"] [data-testid="stTextInputRootElement"]:focus-within {
    border-color: #1E6FB8 !important; box-shadow: 0 0 0 3px rgba(30,111,184,.25) !important;
}
div[data-testid="stDialog"] [data-testid="stTextInputRootElement"] > div,
div[data-testid="stDialog"] div[data-baseweb="input"] > div,
div[data-testid="stDialog"] div[data-baseweb="base-input"] {
    background: transparent !important; border: none !important;
}
div[data-testid="stDialog"] input {
    background: transparent !important; color: #0B1033 !important;
    font-size: 17px !important; font-weight: 600 !important;
    padding: 14px 22px !important; height: 52px !important;
}
div[data-testid="stDialog"] [data-testid="stFormSubmitButton"] button {
    height: 56px !important; border-radius: 999px !important; border: none !important;
    background: linear-gradient(135deg, #0B1033 0%, #1B3A7A 100%) !important;
    box-shadow: 0 12px 26px rgba(11,16,51,.40) !important;
}
div[data-testid="stDialog"] [data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important; font-size: 19px !important; font-weight: 800 !important;
}
div[data-testid="stDialog"] [data-testid="stFormSubmitButton"] button:hover {
    background: linear-gradient(135deg, #1B3A7A 0%, #1E6FB8 100%) !important;
}
div[data-testid="stDialog"] form { border: none !important; padding: 0 !important; background: transparent !important; }
div[data-testid="stDialog"] div[class*="st-key-lg_link"] button {
    background: transparent !important; border: none !important; box-shadow: none !important;
    min-height: 40px !important;
}
div[data-testid="stDialog"] div[class*="st-key-lg_link"] button p {
    color: #1E6FB8 !important; font-size: 18px !important; font-weight: 800 !important;
}
div[data-testid="stDialog"] div[class*="st-key-lg_link"] button:hover p {
    color: #0B1033 !important; text-decoration: underline !important;
}
</style>"""


@st.dialog("Login first before fill up", width="medium")
def login_dialog():

    st.markdown(CSS, unsafe_allow_html=True)

    view = st.session_state.get("cu_view", "login")

    logo = logo_data()

    st.markdown(
        (f'<div class="lg-logo"><img src="{logo}" alt=""></div>' if logo else "")
        + '<div class="lg-title">I WISH YOU WASH HERE</div>'
        + '<div class="lg-sub">'
        + ("Sign in to continue" if view == "login"
           else "Create your customer account")
        + '</div>',
        unsafe_allow_html=True
    )

    error = st.session_state.pop("cu_error", None)

    if error:
        st.markdown(f'<div class="lg-error">{html.escape(error)}</div>',
                    unsafe_allow_html=True)

    if view == "login":

        with st.form("cu_login_form", border=False):
            email = st.text_input("Gmail", key="cu_login_email")
            password = st.text_input("Password", type="password",
                                     key="cu_login_password")
            go = st.form_submit_button("Sign In", use_container_width=True)

        if go:
            user = auth.authenticate(email, password)

            if user:
                auth.login(user)
                st.rerun()

            st.session_state["cu_error"] = "Incorrect Gmail or password."
            st.rerun(scope="fragment")

        with st.container(key="lg_link_register"):
            if st.button("Create an account", use_container_width=True):
                st.session_state["cu_view"] = "register"
                st.rerun(scope="fragment")

    else:

        with st.form("cu_signup_form", border=False):

            c1, c2 = st.columns(2)

            with c1:
                first = st.text_input("First Name", key="cu_su_first")

            with c2:
                last = st.text_input("Last Name", key="cu_su_last")

            email = st.text_input("Gmail", key="cu_su_email")
            password = st.text_input("Password", type="password",
                                     key="cu_su_password",
                                     help="At least 6 characters.")

            go = st.form_submit_button("Create Account",
                                       use_container_width=True)

        if go:
            ok, message, user = auth.register(first, last, email, password)

            if ok:
                auth.login(user)
                st.rerun()

            st.session_state["cu_error"] = message
            st.rerun(scope="fragment")

        with st.container(key="lg_link_back"):
            if st.button("Back to Sign In", use_container_width=True):
                st.session_state["cu_view"] = "login"
                st.rerun(scope="fragment")


def open_login():
    st.session_state["cu_view"] = "login"
    login_dialog()

def render_topbar():
    """White header: Edit Profile + the customer's name (or Log In button)."""

    st.markdown(CSS, unsafe_allow_html=True)

    user = auth.current_user()

    with st.container(key="topbar_bar"):
        st.markdown("", unsafe_allow_html=True)

    if user:
        with st.container(key="topbar_edit"):
            if st.button("Edit Profile", key="cu_edit_profile",
                         use_container_width=True):
                st.session_state["ep_first"] = user["first"]
                st.session_state["ep_last"] = user["last"]
                st.session_state["ep_new"] = ""
                st.session_state["ep_retype"] = ""
                edit_profile_dialog()

    if user:
        st.markdown(
            f'<style>div.st-key-topbar_box [data-testid="stPopover"] button '
            f'{{ --initials: "{html.escape(auth.initials(user))}"; }}</style>',
            unsafe_allow_html=True
        )

    with st.container(key="topbar_box"):

        if not user:

            with st.container(key="topbar_login"):
                if st.button("Log In / Sign Up", key="cu_topbar_login",
                             use_container_width=True):
                    open_login()

            return

        initials = html.escape(auth.initials(user))

        with st.popover(auth.display_name(user), use_container_width=True):

            st.markdown(
                '<div class="cu-card">'
                f'<div class="cu-avatar">{initials}</div><div>'
                f'<div class="cu-name">{html.escape(auth.display_name(user))}'
                '</div>'
                f'<div class="cu-mail">{html.escape(user["email"])}</div>'
                '</div></div>',
                unsafe_allow_html=True
            )

    notice = st.session_state.pop("cu_profile_saved", None)

    if notice:
        st.toast(notice)

@st.dialog("Edit Profile", width="medium")
def edit_profile_dialog():

    st.markdown(CSS, unsafe_allow_html=True)

    user = auth.current_user()

    if not user:
        st.rerun()

    error = st.session_state.pop("ep_error", None)

    if error:
        st.markdown(f'<div class="lg-error">{html.escape(error)}</div>',
                    unsafe_allow_html=True)

    with st.form("cu_edit_form", border=False):

        c1, c2 = st.columns(2)

        with c1:
            first = st.text_input("First Name", key="ep_first")

        with c2:
            last = st.text_input("Last Name", key="ep_last")

        new_password = st.text_input(
            "New Password", type="password", key="ep_new",
            help="Leave empty to keep your current password."
        )

        retype = st.text_input(
            "Retype Password", type="password", key="ep_retype"
        )

        go = st.form_submit_button("Save Changes", use_container_width=True)

    if go:
        if new_password != retype:
            st.session_state["ep_error"] = "The two passwords do not match."
            st.rerun(scope="fragment")

        ok, message, updated = auth.update_profile(
            user["id"], first, last, new_password or None
        )

        if not ok:
            st.session_state["ep_error"] = message
            st.rerun(scope="fragment")

        st.session_state["customer_user"] = updated

        st.session_state["new_laundry_first_name"] = updated["first"]
        st.session_state["new_laundry_last_name"] = updated["last"]
        st.session_state["cu_profile_saved"] = "Profile updated."
        st.rerun()


CLICK_CATCHER = """
<script>
(function () {
  var doc = window.parent.document;
  if (doc.__cuLockInstalled) return;
  doc.__cuLockInstalled = true;

  doc.addEventListener('click', function (e) {
    var locked = e.target.closest && e.target.closest('.st-key-nl_locked');
    if (!locked) return;
    var wrap = doc.querySelector('.st-key-cu_hidden_login');
    var btn = wrap && wrap.querySelector('button');
    if (btn) btn.click();
  }, true);
})();
</script>
"""


def banner(message, sub="", icon="🔒"):

    sub_html = f'<div class="cu-lock-sub">{html.escape(sub)}</div>' if sub else ""

    st.markdown(
        f'<div class="cu-lock"><div class="cu-lock-icon">{icon}</div><div>'
        f'<div class="cu-lock-text">{html.escape(message)}</div>{sub_html}'
        '</div></div>',
        unsafe_allow_html=True
    )


def render_new_laundry(place_order):
    """New Laundry: visitors can look, but every click on the form shows
    "Login first before fill up" and opens the login / register pop-up."""

    if st.session_state.get("submitted_order_id") is not None:
        place_order.render()
        return

    block = auth.order_block()

    if not block:
        place_order.render()
        return

    kind, message = block

    if kind == "login":
        banner(message, "You can look around, but you need an account to "
                        "send a laundry order.")

        with st.container(key="cu_open_login"):
            if st.button("Log In / Sign Up", key="cu_banner_login",
                         use_container_width=True):
                open_login()
    else:
        banner(message, icon="🌙" if kind == "closed" else "⏳")

    with st.container(key="cu_hidden_login"):
        if st.button("login", key="cu_hidden_login_btn"):
            st.toast(message)

            if kind == "login":
                open_login()

    with st.container(key="cu_hidden_js"):
        components.html(CLICK_CATCHER, height=0)

    with st.container(key="nl_locked"):
        place_order.render()


def guest_prompt(page):
    """Pages that only show something for a logged in customer."""

    banner(f"Login first to see your {page.lower()}.")

    with st.container(key="cu_open_login"):
        if st.button("Log In / Sign Up", key="cu_banner_login2",
                     use_container_width=True):
            open_login()