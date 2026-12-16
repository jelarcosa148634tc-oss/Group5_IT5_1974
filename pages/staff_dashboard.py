from datetime import date

import streamlit as st

from database import get_orders
import ui_kit as ui
import walkin_store
import period_bar

ALL_TIME = "ALL_TIME"

CSS = """<style>
.sd-live {
    display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
    color: #176B4A; font-size: 18px; font-weight: 800;
}
.sd-dot {
    width: 11px; height: 11px; border-radius: 50%; background: #16A34A;
    box-shadow: 0 0 0 0 rgba(22,163,74,.6); animation: sdPulse 1.6s infinite;
}
@keyframes sdPulse {
    70% { box-shadow: 0 0 0 10px rgba(22,163,74,0); }
    100% { box-shadow: 0 0 0 0 rgba(22,163,74,0); }
}
.sd-sub { color: #374151; font-size: 15px; font-weight: 600; margin-top: 4px; }
.rv-title, .dd-title {
    display: flex; align-items: center; gap: 10px;
    color: #1B2430; font-size: 19px; font-weight: 800;
}
.rv-title::before, .dd-title::before {
    content: ""; width: 5px; height: 22px; border-radius: 3px;
    background: #F97316;
}
.rv-value {
    color: #16A34A; font-size: 42px; font-weight: 900;
    margin: 18px 0 10px 0; line-height: 1.1;
}
.rv-note { color: #5B6573; font-size: 16px; }
.ov-line {
    display: flex; align-items: baseline; gap: 16px; flex-wrap: wrap;
    margin: 6px 0 10px 0;
}
.ov-title { color: #10132F; font-size: 26px; font-weight: 800; }
.ov-note { color: #1F2937; font-size: 17px; font-weight: 600; }
.ov-note b { color: #0F5132; font-weight: 800; }
.dd-period {
    background: #EAF2FD; border: 1px solid #C5D9F2; border-radius: 10px;
    color: #10132F; font-size: 17px; font-weight: 600;
    padding: 11px 16px; margin: 4px 0 14px 0; display: inline-block;
}
.dd-period b { color: #173F73; font-weight: 800; }
.dd-period span { color: #4B5563; font-weight: 600; font-size: 15px; }
[data-testid="stMain"] div[class*="st-key-kc_total_orders"],
[data-testid="stMain"] div[class*="st-key-kc_claimed"] {
    box-sizing: border-box; height: 190px; min-height: 190px;
    max-height: 190px; overflow: hidden;
}
.mini-value { font-size: 40px; font-weight: 900; margin: 14px 0 8px 0; line-height: 1.1; }
.dd-table { margin-top: 14px; max-height: 520px; overflow-y: auto; }
.dd-head, .dd-row {
    display: grid; grid-template-columns: 2.1fr 1.5fr 1fr 1.2fr;
    gap: 10px; align-items: center; padding: 12px 14px;
}
.dd-head {
    background: #F5F7FA; border-radius: 12px; color: #6B7280;
    font-size: 13px; font-weight: 800; letter-spacing: .05em;
    position: sticky; top: 0; z-index: 1;
}
.dd-row { border-bottom: 1px solid #EEF1F5; color: #1F2937; font-size: 15px; }
.dd-row:hover { background: #F8FBFF; }
.dd-ref { font-weight: 700; }
.dd-cust { color: #6B7280; font-size: 13px; margin-top: 2px; }
.dd-empty { color: #6B7280; font-size: 16px; padding: 26px 8px; text-align: center; }
@media (max-width: 900px) {
    .dd-head, .dd-row { grid-template-columns: 1.6fr 1.3fr 1fr; }
    .dd-head div:nth-child(4), .dd-row div:nth-child(4) { display: none; }
}
</style>"""


def day_text(day):
    return f"{day:%A, %B} {day.day}"


def day_label(day):
    return f"{day:%A, %B} {day.day}, {day.year}"


def scroll_box(height=460):
    try:
        return st.container(height=height, border=False)
    except TypeError:
        return st.container()


def render():

    ui.load_ui_css("staff")
    st.markdown(CSS, unsafe_allow_html=True)

    all_orders = get_orders()
    today = date.today()

    ui.page_header(
        "Staff Dashboard",
        "Monitor incoming laundry orders and shop operations."
    )

    title_slot = st.container()

    cards_slot = st.container()

    days = {today}
    for order in all_orders:
        day = period_bar.order_date(order)
        if day:
            days.add(day)

    options = [ALL_TIME] + sorted(days, reverse=True)

    def option_label(value):
        if value == ALL_TIME:
            return "All Time"
        if value == today:
            return f"Today — {day_label(value)}"
        return day_label(value)

    left_col, right_col = st.columns([1, 2], gap="large")

    with left_col:
        side_slot = st.container()

    with right_col:
        recent_box = st.container(key="kc_recent")

    with recent_box:

        head_left, head_right = st.columns([1.6, 1])

        with head_right:
            selected = st.selectbox(
                "Choose a day",
                options,
                index=options.index(today),
                format_func=option_label,
                key="staff_dash_day"
            )

        if selected == ALL_TIME:
            scope = list(all_orders)
        else:
            scope = [o for o in all_orders
                     if period_bar.order_date(o) == selected]

        with head_left:

            st.markdown('<div class="dd-title">Recent Laundry Orders</div>',
                        unsafe_allow_html=True)

            if selected == ALL_TIME:
                line = f"{len(scope)} order(s) in total (all time)"
            elif selected == today:
                line = (
                    f'<span class="sd-dot"></span>{len(scope)} order(s) '
                    f'submitted today, {day_text(today)}'
                )
            else:
                line = (
                    f"{len(scope)} order(s) submitted on "
                    f"{day_text(selected)}, {selected.year}"
                )

            st.markdown(f'<div class="sd-live">{line}</div>',
                        unsafe_allow_html=True)

        if not scope:
            st.markdown('<div class="dd-empty">No orders for this day.</div>',
                        unsafe_allow_html=True)

        else:
            rows = (
                '<div class="dd-head"><div>ORDER NO.</div>'
                '<div>STATUS</div><div>TOTAL</div><div>TIME</div></div>'
            )

            for order in scope:

                created = str(order[9])
                when = created if selected == ALL_TIME else created[11:]

                rows += (
                    '<div class="dd-row">'
                    f'<div><div class="dd-ref">{ui.ref(order[0])} '
                    f'{ui.order_type_badge(order[0])}</div>'
                    f'<div class="dd-cust">{ui.esc(order[1])} · '
                    f'{ui.esc(order[4])}</div></div>'
                    f'<div>{ui.status_badge(order[10])}</div>'
                    f'<div>{ui.peso(order[7] or 0)}</div>'
                    f'<div>{ui.esc(when)}</div>'
                    '</div>'
                )

            st.markdown(f'<div class="dd-table">{rows}</div>',
                        unsafe_allow_html=True)

    walkin_ids = walkin_store.walkin_ids()

    def count(status):
        return sum(order[10] == status for order in scope)

    walkin_count = sum(o[0] in walkin_ids for o in scope)
    online_count = len(scope) - walkin_count
    processing_count = count("Processing") + count("Folding / Pressing")
    revenue = sum((o[7] or 0) for o in scope
                  if o[11] == "Paid" and o[10] != "Cancelled")
    cancelled_n, cancelled_total = ui.cancelled_value(scope)

    if selected == ALL_TIME:
        scope_text = "All time"
    elif selected == today:
        scope_text = "Today"
    else:
        scope_text = f"{selected:%b} {selected.day}, {selected.year}"

    with title_slot:
        st.markdown(
            '<div class="ov-line"><div class="ov-title">Order Overview</div>'
            f'<div class="ov-note">Showing: <b>{ui.esc(scope_text)}</b> · '
            'orders by the date they were submitted · change it in '
            '“Choose a day” below</div></div>',
            unsafe_allow_html=True
        )

    with cards_slot:

        ui.stat_cards([
            {
                "title": "Online Orders",
                "value": online_count,
                "note": f"Placed online · {count('Online Order Submitted')} "
                        "waiting for drop-off",
                "icon": "file.png",
                "start": "#1E6FB8", "end": "#2F80D0",
            },
            {
                "title": "Walk-In Orders",
                "value": walkin_count,
                "note": "Placed at the shop counter",
                "icon": "user.png",
                "start": "#6D4CC2", "end": "#8660DC",
            },
            {
                "title": "Laundry Received",
                "value": count("Laundry Received"),
                "note": "Weighed, waiting for payment",
                "icon": "package.png",
                "start": "#0F766E", "end": "#14958B",
            },
            {
                "title": "Processing",
                "value": processing_count,
                "note": "Washing, drying, folding",
                "icon": "sync.png",
                "start": "#B94F06", "end": "#D9690F",
            },
            {
                "title": "Ready for Pickup",
                "value": count("Ready for Pickup"),
                "note": "Customers can claim these",
                "icon": "green_clean_clothes.png",
                "start": "#187A41", "end": "#2A9D5C",
            },
        ])


    with side_slot:

        with st.container(key="kc_revenue"):
            st.markdown(
                '<div class="rv-title">Total Recorded Revenue</div>'
                f'<div class="rv-value">{ui.peso(revenue)}</div>'
                f'<div class="rv-note">From paid orders · '
                f'{ui.esc(scope_text)}</div>'
                f'<div class="rv-note" style="margin-top:8px;color:#991B1B;'
                f'font-weight:700;">Cancelled: {ui.peso(cancelled_total)} '
                f'(estimated, not earned)</div>',
                unsafe_allow_html=True
            )

        mini_a, mini_b = st.columns(2)

        with mini_a:
            with st.container(key="kc_total_orders"):
                st.markdown(
                    '<div class="dd-title">Total Orders</div>'
                    f'<div class="mini-value" style="color:#10132F;">'
                    f'{len(scope)}</div>'
                    f'<div class="rv-note" style="color:#991B1B;font-weight:800;">'
                    f'{cancelled_n} cancelled</div>',
                    unsafe_allow_html=True
                )

        with mini_b:
            with st.container(key="kc_claimed"):
                st.markdown(
                    '<div class="dd-title">Claimed</div>'
                    f'<div class="mini-value" style="color:#4C3FA3;">'
                    f'{count("Claimed")}</div>'
                    f'<div class="rv-note">Completed orders</div>',
                    unsafe_allow_html=True
                )