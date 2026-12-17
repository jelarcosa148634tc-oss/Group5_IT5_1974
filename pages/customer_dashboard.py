import base64
import html
from datetime import date
from pathlib import Path

import streamlit as st

import customer_auth

NAV_KEY = "customer_navigation"

def go_to(page_name):
    st.session_state["customer_navigation"] = page_name

    for key in list(st.session_state.keys()):
        if key.startswith("edit_order_"):
            st.session_state[key] = False

        elif key.startswith("confirm_cancel_"):
            st.session_state[key] = False

def get_image_data(filename):
    path = Path("assets") / filename
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode()


def load_dashboard_css():
    st.markdown(
        """<style>
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main { background-color: #BFEAF5 !important; }
[data-testid="stHeader"] { background: transparent !important; }
.block-container { background-color: transparent !important; }
h1, h2, h3, p { font-family: 'DM Sans', sans-serif; }

[class*="st-key-dash_card_"] {
    position: relative;
    border-radius: 16px;
}
.stat-card {
    height: 170px;
    box-sizing: border-box;
    padding: 20px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    gap: 16px;
    overflow: hidden;
    color: #FFFFFF;
    font-family: 'DM Sans', sans-serif;
    box-shadow: 0 4px 10px rgba(16, 19, 47, 0.18);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    text-rendering: optimizeLegibility;
}
[class*="st-key-dash_card_"]:hover .stat-card {
    transform: translateY(-6px);
    box-shadow: 0 14px 24px rgba(16, 19, 47, 0.30);
}
[class*="st-key-dash_card_"]:active .stat-card {
    transform: translateY(-2px) scale(0.985);
    box-shadow: 0 6px 12px rgba(16, 19, 47, 0.25);
}
.stat-card .icon-wrapper {
    width: 60px;
    height: 60px;
    flex: 0 0 60px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.22);
    display: flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.3s ease;
}
[class*="st-key-dash_card_"]:hover .stat-card .icon-wrapper {
    transform: rotate(-8deg) scale(1.12);
}
.stat-card .icon-wrapper img {
    width: 34px;
    height: 34px;
    object-fit: contain;
    filter: brightness(0) invert(1);
}
.stat-card .text-group {
    min-width: 0;
    flex: 1 1 auto;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.stat-card .title {
    font-weight: 700;
    font-size: clamp(16px, 1.25vw, 20px);
    line-height: 1.2;
    margin: 0 0 4px 0;
    overflow-wrap: anywhere;
}
.stat-card .count {
    font-weight: 700;
    font-size: clamp(30px, 2.4vw, 38px);
    line-height: 1.1;
    margin: 0 0 6px 0;
}
.stat-card .desc {
    font-weight: 500;
    font-size: clamp(12px, 0.95vw, 14px);
    line-height: 1.3;
    opacity: 0.95;
    overflow-wrap: anywhere;
}

[class*="st-key-dash_card_"] [data-testid="stElementContainer"]:has(button),
[class*="st-key-dash_card_"] [data-testid="stButton"] {
    position: absolute;
    inset: 0;
    z-index: 5;
    margin: 0;
}
[class*="st-key-dash_card_"] button {
    width: 100%;
    height: 100%;
    min-height: 100%;
    opacity: 0;
    cursor: pointer;
    border-radius: 16px;
}
[class*="st-key-dash_card_"] button:focus-visible {
    opacity: 1;
    background: transparent;
    outline: 3px solid #10132F;
    outline-offset: 2px;
}
</style>""",
        unsafe_allow_html=True,
    )


def render_stat_card(key, title, count, description, icon_filename,
                     gradient_start, gradient_end, target_page):
    icon_data = get_image_data(icon_filename)

    with st.container(key=f"dash_card_{key}"):
        st.markdown(
            f"""<div class="stat-card" style="background: linear-gradient(135deg, {gradient_start}, {gradient_end});">
<div class="icon-wrapper"><img src="data:image/png;base64,{icon_data}" alt="" /></div>
<div class="text-group">
<div class="title">{title}</div>
<div class="count">{count}</div>
<div class="desc">{description}</div>
</div>
</div>""",
            unsafe_allow_html=True,
        )
        st.button(
            f"Open {title}",
            key=f"dash_btn_{key}",
            on_click=go_to,
            args=(target_page,),
            use_container_width=True,
        )


def render():
    load_dashboard_css()

    st.title("Dashboard")

    orders = customer_auth.my_orders()
    user = customer_auth.current_user()

    total_new = sum(o[10] == "Online Order Submitted" for o in orders)
    total_active = sum(o[10] not in ["Cancelled", "Claimed"] for o in orders)
    total_payment_pending = sum(
        o[11] == "Unpaid" for o in orders if o[10] != "Cancelled"
    )

    total_today = len(customer_auth.todays_queue())

    cols = st.columns(4, gap="large")
    card_data = [
        ("new", "New Laundry", total_new, "Place a new laundry order",
         "blue_add.png", "#1E6FB8", "#3A8DDE", "New Laundry"),
        ("active", "Active Orders", total_active, "Your ongoing laundry orders",
         "green_clean_clothes.png", "#1F8F4E", "#34B26B", "Active Orders"),
        ("payment", "Payment", total_payment_pending, "Pending payment orders",
         "orange_hand.png", "#C85A08", "#E8801F", "Payment"),
        ("today", "Today's Order", total_today, "Orders in the shop today",
         "red_clipboard.png", "#C62828", "#E53935", "Today's Order"),
    ]

    for col, card in zip(cols, card_data):
        with col:
            render_stat_card(*card)

    render_hero(user)

    if user:
        render_active_orders(orders)

    render_how_it_works()

    render_services()


DASH_CSS = """<style>
.hero {
    margin-top: 0;
    background: linear-gradient(135deg, #0B1033 0%, #1B3A7A 60%, #1E6FB8 100%);
    border-radius: 22px; padding: 30px 34px; color: #FFFFFF;
    box-shadow: 0 14px 34px rgba(11,16,51,.28); margin: 6px 0 18px 0;
    position: relative; overflow: hidden;
}
.hero::after {
    content: ""; position: absolute; right: -60px; top: -60px;
    width: 260px; height: 260px; border-radius: 50%;
    background: rgba(255,255,255,.07);
}
.hero-hi { font-size: 18px; font-weight: 800; color: #BFEAF5; letter-spacing: .4px; }
.hero-title { font-size: 40px; color: #FFFFFF; font-weight: 900; line-height: 1.15; margin: 4px 0 8px 0; }
.hero-sub { font-size: 19px; font-weight: 600; color: #FFFFFF; max-width: 760px; line-height: 1.45; }
.store-pill {
    display: inline-flex; align-items: center; gap: 8px; margin-top: 16px;
    padding: 8px 16px; border-radius: 999px; font-size: 16px; font-weight: 800;
}
.store-pill.open { background: #DCF5E6; color: #14633B; }
.store-pill.closed { background: #FDE8E7; color: #991B1B; }
.store-pill .dot { width: 9px; height: 9px; border-radius: 50%; background: currentColor; }

div[class*="st-key-hero_btn_"] button {
    min-height: 50px !important; border-radius: 999px !important;
    border: none !important; background: #FFFFFF !important;
    box-shadow: 0 6px 16px rgba(11,16,51,.18) !important;
}
div[class*="st-key-hero_btn_"] button p {
    color: #0B1033 !important; font-weight: 800 !important; font-size: 16px !important;
}
div[class*="st-key-hero_btn_"] button:hover { background: #BFEAF5 !important; }
div.st-key-hero_btn_b button { background: #0B1033 !important; }
div.st-key-hero_btn_b button p { color: #FFFFFF !important; }
div.st-key-hero_btn_b button:hover { background: #1B3A7A !important; }

.sec-title { color: #10132F; font-size: 26px; font-weight: 900; margin: 22px 0 4px 0; }
.sec-sub { color: #1F2937; font-size: 17px; font-weight: 600; margin-bottom: 12px; }

.ao-card {
    background: #FFFFFF; border-radius: 16px; padding: 16px 20px; margin-bottom: 12px;
    box-shadow: 0 4px 14px rgba(11,16,51,.08); border-left: 6px solid #1E6FB8;
}
.ao-top { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.ao-ref { color: #10132F; font-size: 18px; font-weight: 900; }
.ao-meta { color: #1F2937; font-size: 15px; font-weight: 600; }
.ao-badge { background: #E0EEFB; color: #1E4E8C; border-radius: 999px; padding: 5px 12px; font-size: 13px; font-weight: 800; }
.ao-bar { height: 8px; background: #E2E8F0; border-radius: 99px; margin: 14px 0 6px 0; overflow: hidden; }
.ao-fill { height: 100%; background: linear-gradient(90deg, #1E6FB8, #2A9D5C); border-radius: 99px; }
.ao-steps { display: flex; justify-content: space-between; color: #475569; font-size: 14px; font-weight: 700; }
.ao-steps .on { color: #10132F; }

.steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.step {
    background: #FFFFFF; border-radius: 16px; padding: 18px 18px 16px 18px;
    box-shadow: 0 4px 14px rgba(11,16,51,.08); position: relative;
}
.step-n {
    width: 34px; height: 34px; border-radius: 50%; background: #0B1033; color: #FFFFFF;
    display: flex; align-items: center; justify-content: center; font-weight: 900; margin-bottom: 10px;
}
.step-t { color: #10132F; font-size: 18px; font-weight: 900; }
.step-d { color: #1F2937; font-size: 16px; font-weight: 600; margin-top: 4px; line-height: 1.4; }

.svc-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; }
.svc {
    background: #FFFFFF; border-radius: 16px; padding: 18px; border-top: 5px solid #1E6FB8;
    box-shadow: 0 4px 14px rgba(11,16,51,.08);
}
.svc-name { color: #10132F; font-size: 19px; font-weight: 900; }
.svc-desc { color: #1F2937; font-size: 15px; font-weight: 600; margin: 4px 0 10px 0; min-height: 38px; }
.svc-price { color: #168BD2; font-size: 24px; font-weight: 900; }
.svc-price small { color: #64748B; font-size: 13px; font-weight: 700; }
.hours-note {
    background: #FFF7E0; border: 1px solid #F3D98B; color: #7A5A00; border-radius: 14px;
    padding: 14px 18px; font-size: 16px; font-weight: 800; margin-top: 18px;
}
@media (max-width: 900px) { .steps { grid-template-columns: repeat(2, 1fr); } }
</style>"""


def greeting():
    hour = customer_auth._now().hour

    if hour < 12:
        return "Good morning"

    if hour < 18:
        return "Good afternoon"

    return "Good evening"


def render_hero(user):
    import customer_ui

    st.markdown(DASH_CSS, unsafe_allow_html=True)

    is_open = customer_auth.store_is_open()

    if is_open:
        pill = (
            '<span class="store-pill open"><span class="dot"></span>'
            f'Store open until {customer_auth.CLOSING_TEXT}</span>'
        )
    else:
        pill = (
            '<span class="store-pill closed"><span class="dot"></span>'
            f'Store closed (closes at {customer_auth.CLOSING_TEXT}). '
            'See you tomorrow!</span>'
        )

    if user:
        hi = f"{greeting()}, {html.escape(user['first'])}!"
        title = "Ready for fresh, clean laundry?"
        sub = (
            "Send your laundry order online, bring it to the shop before "
            f"{customer_auth.CLOSING_TEXT}, and track every step from here."
        )
    else:
        hi = "WELCOME"
        title = "Fresh Laundry, Done Right."
        sub = (
            "Browse our services and the shop queue. Log in or create a free "
            "account to send your laundry order."
        )

    st.markdown(
        f'<div class="hero"><div class="hero-hi">{hi}</div>'
        f'<div class="hero-title">{title}</div>'
        f'<div class="hero-sub">{sub}</div>{pill}</div>',
        unsafe_allow_html=True,
    )

    left, right, _ = st.columns([1, 1, 2.2])

    with left:
        with st.container(key="hero_btn_a"):
            if user:
                st.button("New Laundry", key="hero_new", on_click=go_to,
                          args=("New Laundry",), use_container_width=True)
            elif st.button("Log In / Sign Up", key="hero_login",
                           use_container_width=True):
                customer_ui.open_login()

    with right:
        with st.container(key="hero_btn_b"):
            if user:
                st.button("Track My Orders", key="hero_track", on_click=go_to,
                          args=("Active Orders",), use_container_width=True)
            else:
                st.button("View Today's Queue", key="hero_queue",
                          on_click=go_to, args=("Today's Order",),
                          use_container_width=True)


def get_current_stage(order):
    status, paid = order[10], order[11]

    if status == "Laundry Received":
        return 2 if paid == "Paid" else 1

    return {
        "Online Order Submitted": 0, "Processing": 2,
        "Folding / Pressing": 3, "Ready for Pickup": 4, "Claimed": 5,
    }.get(status, 0)


STAGES = ["Submitted", "Received", "Processing", "Folding", "Ready", "Claimed"]


def render_active_orders(orders):
    active = [o for o in orders if o[10] not in ["Cancelled", "Claimed"]]

    st.markdown('<div class="sec-title">Your Active Orders</div>',
                unsafe_allow_html=True)

    if not active:
        st.markdown(
            '<div class="sec-sub">No active orders right now. Tap '
            '<b>New Laundry</b> to send one.</div>',
            unsafe_allow_html=True,
        )
        return

    st.markdown('<div class="sec-sub">Where your laundry is right now.</div>',
                unsafe_allow_html=True)

    for order in sorted(active, key=lambda o: o[9], reverse=True)[:3]:

        stage = get_current_stage(order)
        percent = int(stage / (len(STAGES) - 1) * 100)

        steps = "".join(
            f'<span class="{"on" if i <= stage else ""}">{label}</span>'
            for i, label in enumerate(STAGES)
        )

        st.markdown(
            '<div class="ao-card"><div class="ao-top"><div>'
            f'<div class="ao-ref">IWYWH-{int(order[0]):04d} · '
            f'{html.escape(str(order[4]))}</div>'
            f'<div class="ao-meta">Submitted {html.escape(str(order[9]))}</div>'
            f'</div><span class="ao-badge">{html.escape(str(order[10]))}</span>'
            '</div>'
            f'<div class="ao-bar"><div class="ao-fill" style="width:{percent}%">'
            '</div></div>'
            f'<div class="ao-steps">{steps}</div></div>',
            unsafe_allow_html=True,
        )


def render_how_it_works():
    st.markdown('<div class="sec-title">How It Works</div>'
                '<div class="sec-sub">Four easy steps from your door to a '
                'folded, fresh pile.</div>', unsafe_allow_html=True)

    items = [
        ("Create an account", "Sign up free with your Gmail."),
        ("Send your order", "Choose a service and your preferences."),
        ("Bring it to the shop",
         f"Drop your laundry before {customer_auth.CLOSING_TEXT}."),
        ("Track and pick up", "Follow the status until it is ready."),
    ]

    html_steps = "".join(
        f'<div class="step"><div class="step-n">{i}</div>'
        f'<div class="step-t">{t}</div><div class="step-d">{d}</div></div>'
        for i, (t, d) in enumerate(items, start=1)
    )

    st.markdown(f'<div class="steps">{html_steps}</div>',
                unsafe_allow_html=True)


def render_services():
    from database import get_services

    st.markdown('<div class="sec-title">Our Services</div>'
                '<div class="sec-sub">Prices are per kilogram. The final '
                'amount is confirmed after your laundry is weighed.</div>',
                unsafe_allow_html=True)

    cards = "".join(
        '<div class="svc">'
        f'<div class="svc-name">{html.escape(str(s[1]))}</div>'
        f'<div class="svc-desc">{html.escape(str(s[2] or ""))}</div>'
        f'<div class="svc-price">₱{float(s[3]):,.2f} <small>/ kg</small></div>'
        '</div>'
        for s in get_services()
    )

    if not cards:
        st.info("Services are not available right now.")
        return

    st.markdown(f'<div class="svc-grid">{cards}</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="hours-note">One order at a time. Orders not brought '
        f'to the shop before {customer_auth.CLOSING_TEXT} expire.</div>',
        unsafe_allow_html=True,
    )