from datetime import date

import streamlit as st

from database import get_orders, get_services
import ui_kit as ui

try:
    from pages.reports import order_date
except ImportError:
    from reports import order_date


STATUSES = [
    "Online Order Submitted",
    "Laundry Received",
    "Processing",
    "Ready for Pickup",
    "Claimed"
]


ALL_STATUSES = STATUSES[:3] + ["Folding / Pressing"] + STATUSES[3:] + ["Cancelled"]

CSS = """<style>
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
.dd-live {
    display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
    color: #173F73; font-size: 18px; font-weight: 800;
}
.dd-dot {
    width: 11px; height: 11px; border-radius: 50%; background: #16A34A;
    box-shadow: 0 0 0 0 rgba(22,163,74,.6); animation: ddPulse 1.6s infinite;
}
@keyframes ddPulse {
    70% { box-shadow: 0 0 0 10px rgba(22,163,74,0); }
    100% { box-shadow: 0 0 0 0 rgba(22,163,74,0); }
}
.dd-sub { color: #4B5563; font-size: 15px; margin-top: 4px; }
.dd-period {
    background: #EAF2FD; border: 1px solid #C5D9F2; border-radius: 10px;
    color: #10132F; font-size: 16px; font-weight: 600;
    padding: 9px 14px; margin: 8px 0 12px 0;
}
.dd-table { margin-top: 14px; max-height: 430px; overflow-y: auto; }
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


def time_text(order):
    text = str(order[9])
    return text[11:] if len(text) > 11 else text


def render():

    ui.load_ui_css("admin")
    st.markdown(CSS, unsafe_allow_html=True)

    orders = get_orders()
    services = get_services()

    total_orders = len(orders)

    total_customers = len(set(
        order[1].strip().lower()
        for order in orders
    ))

    available_services = len(services)

    completed_orders = sum(
        order[10] == "Claimed"
        for order in orders
    )

    total_revenue = sum(
        (order[7] or 0)
        for order in orders
        if order[11] == "Paid"
    )

    ui.page_header(
        "Admin Dashboard",
        "Welcome to the I WISH YOU WASH HERE administration panel. "
        "Monitor your laundry shop operations.",
        pill=f"{total_orders} total orders"
    )

    ui.section_title("Business Overview")

    ui.stat_cards([
        {
            "title": "Total Orders",
            "value": total_orders,
            "note": "All recorded orders",
            "icon": "wirte.png",
            "start": "#1E6FB8", "end": "#2F80D0",
        },
        {
            "title": "Total Customers",
            "value": total_customers,
            "note": "Unique customer names",
            "icon": "user.png",
            "start": "#0F766E", "end": "#14958B",
        },
        {
            "title": "Available Services",
            "value": available_services,
            "note": "Currently offered",
            "icon": "setting.png",
            "start": "#B94F06", "end": "#D9690F",
        },
        {
            "title": "Completed Orders",
            "value": completed_orders,
            "note": "Claimed by customers",
            "icon": "red_clipboard.png",
            "start": "#4C3FA3", "end": "#6455C7",
        },
    ])

    today = date.today()

    days = {today}
    for order in orders:
        day = order_date(order)
        if day:
            days.add(day)

    day_options = sorted(days, reverse=True)

    with st.container(key="kc_day_bar"):

        left, right = st.columns([2.2, 1])

        with right:
            selected_day = st.selectbox(
                "Choose a day",
                day_options,
                format_func=lambda d: (
                    f"Today — {day_label(d)}" if d == today else day_label(d)
                ),
                key="admin_dash_day"
            )

        day_orders = [o for o in orders if order_date(o) == selected_day]
        count = len(day_orders)

        claimed = sum(o[10] == "Claimed" for o in day_orders)
        cancelled = sum(o[10] == "Cancelled" for o in day_orders)
        received = sum(
            o[10] not in ("Online Order Submitted", "Cancelled")
            for o in day_orders
        )

        if selected_day == today:
            line = (
                f'<span class="dd-dot"></span>'
                f'{count} order(s) submitted today, {day_text(today)}'
            )
        else:
            line = (
                f'{count} order(s) submitted on {day_text(selected_day)}, '
                f'{selected_day.year}'
            )

        with left:
            st.markdown(
                f'<div class="dd-live">{line}</div>'
                f'<div class="dd-sub">{received} received by the shop · '
                f'{claimed} completed · {cancelled} cancelled</div>',
                unsafe_allow_html=True
            )

    left_col, right_col = st.columns([1, 2], gap="large")

    with left_col:

        paid_that_day = [
            o for o in day_orders if o[11] == "Paid"
        ]
        day_revenue = sum((o[7] or 0) for o in paid_that_day)
        cancelled_n, cancelled_total = ui.cancelled_value(day_orders)

        when = (
            f"today, {day_text(today)}" if selected_day == today
            else f"{day_text(selected_day)}, {selected_day.year}"
        )

        with st.container(key="kc_revenue"):
            st.markdown(
                '<div class="rv-title">Total Recorded Revenue</div>'
                f'<div class="rv-value">{ui.peso(day_revenue)}</div>'
                f'<div class="rv-note">From orders submitted {when} · '
                f'{len(paid_that_day)} paid order(s)</div>'
                '<div class="rv-note" style="margin-top:10px;color:#991B1B;'
                'font-weight:700;">'
                f'Cancelled: {cancelled_n} order(s) · '
                f'{ui.peso(cancelled_total)} (estimated, not earned)</div>'
                '<div class="rv-note" style="margin-top:8px;font-size:14px;">'
                f'All-time total: {ui.peso(total_revenue)}</div>',
                unsafe_allow_html=True
            )

        with st.container(key="kc_status"):

            st.markdown(
                '<div class="dd-title">Order Status Overview</div>',
                unsafe_allow_html=True
            )

            period_text = (
                f"Showing orders submitted <b>today</b>, {day_text(today)}"
                if selected_day == today
                else f"Showing orders submitted on <b>{day_text(selected_day)}, "
                     f"{selected_day.year}</b>"
            )

            st.markdown(
                f'<div class="dd-period">{period_text}</div>',
                unsafe_allow_html=True
            )

            def type_split(group):
                walkin = sum(ui.is_walkin_id(o[0]) for o in group)
                return len(group) - walkin, walkin

            bars = []

            for status in ALL_STATUSES:

                group = [o for o in day_orders if o[10] == status]
                online_n, walkin_n = type_split(group)

                bars.append((
                    status,
                    f"{len(group)} order(s) · {online_n} online · "
                    f"{walkin_n} walk-in",
                    len(group) / count if count else 0,
                    ui.STATUS_BAR_COLORS.get(status, "#2563A8")
                ))

            st.markdown(ui.bar_list(bars), unsafe_allow_html=True)

            online_total, walkin_total = type_split(day_orders)

            st.markdown(
                '<div class="dd-title" style="margin-top:18px;">'
                'By Order Type</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                ui.bar_list([
                    ("Online Orders", f"{online_total} order(s)",
                     online_total / count if count else 0, "#1E6FB8"),
                    ("Walk-In Orders", f"{walkin_total} order(s)",
                     walkin_total / count if count else 0, "#6D4CC2"),
                ]),
                unsafe_allow_html=True
            )

    with right_col:

        with st.container(key="kc_recent"):

            st.markdown(
                '<div class="dd-title">Recent Laundry Orders</div>',
                unsafe_allow_html=True
            )

            if not day_orders:
                st.markdown(
                    '<div class="dd-empty">No orders on this day.</div>',
                    unsafe_allow_html=True
                )

            else:
                rows = (
                    '<div class="dd-head"><div>ORDER NO.</div>'
                    '<div>STATUS</div><div>TOTAL</div><div>TIME</div></div>'
                )

                for order in day_orders:

                    rows += (
                        '<div class="dd-row">'
                        f'<div><div class="dd-ref">{ui.ref(order[0])} '
                        f'{ui.order_type_badge(order[0])}</div>'
                        f'<div class="dd-cust">{ui.esc(order[1])} · '
                        f'{ui.esc(order[4])}</div></div>'
                        f'<div>{ui.status_badge(order[10])}</div>'
                        f'<div>{ui.peso(order[7] or 0)}</div>'
                        f'<div>{ui.esc(time_text(order))}</div>'
                        '</div>'
                    )

                st.markdown(
                    f'<div class="dd-table">{rows}</div>',
                    unsafe_allow_html=True
                )