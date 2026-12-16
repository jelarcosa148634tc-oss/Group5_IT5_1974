import base64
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

    total_new = sum(o[10] == "Online Order Submitted" for o in orders)
    total_active = sum(o[10] not in ["Cancelled", "Claimed"] for o in orders)
    total_payment_pending = sum(
        o[11] == "Unpaid" for o in orders if o[10] != "Cancelled"
    )

    today_str = date.today().strftime("%Y-%m-%d")
    total_today = sum(str(o[9]).startswith(today_str) for o in orders)

    cols = st.columns(4, gap="large")
    card_data = [
        ("new", "New Laundry", total_new, "Place a new laundry order",
         "blue_add.png", "#1E6FB8", "#3A8DDE", "New Laundry"),
        ("active", "Active Orders", total_active, "Your ongoing laundry orders",
         "green_clean_clothes.png", "#1F8F4E", "#34B26B", "Active Orders"),
        ("payment", "Payment", total_payment_pending, "Pending payment orders",
         "orange_hand.png", "#C85A08", "#E8801F", "Payment"),
        ("today", "Today's Order", total_today, "Orders submitted today",
         "red_clipboard.png", "#C62828", "#E53935", "Today's Order"),
    ]

    for col, card in zip(cols, card_data):
        with col:
            render_stat_card(*card)

    st.markdown("---")

    st.markdown(
        """
        <div style="
            padding: 24px;
            background: white;
            border-radius: 15px;
            box-shadow: 0 5px 10px rgba(0,0,0,0.05);
            margin-bottom: 30px;">
            <h2 style='color:#14213D; font-weight:700;'>Welcome Back!</h2>
            <p style='color:#718096; font-size:16px; max-width:600px;'>
                Manage your laundry orders easily with
                <strong>I WISH YOU WASH HERE</strong>.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    active_orders = [
        o for o in orders
        if o[10] not in ["Cancelled", "Claimed"]
    ]

    if active_orders:
        st.subheader("Your Active Orders Summary")

        for order in sorted(
            active_orders,
            key=lambda o: o[9],
            reverse=True
        )[:3]:
            st.markdown(
                f"""
                <div style="
                    background: white;
                    border-radius: 12px;
                    box-shadow: 0 2px 6px rgba(38,132,199,0.1);
                    padding: 14px 20px;
                    margin-bottom: 14px;
                ">
                    <b>Order IWYWH-{order[0]:04d}</b> — {order[4]} <br/>
                    Submitted: {order[9]} |
                    Status: <span style='color:#2684C7;'>{order[10]}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("No active laundry orders at the moment.")