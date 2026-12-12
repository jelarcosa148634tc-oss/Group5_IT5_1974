from datetime import date, datetime, timedelta

import streamlit as st

from database import get_orders
import ui_kit as ui


PERIODS = ["All Time", "Today", "This Week", "This Month", "This Year"]


def order_date(order):
    """The day the order was submitted, or None if it cannot be read."""

    text = str(order[9])

    for fmt, size in (("%Y-%m-%d %I:%M %p", None), ("%Y-%m-%d", 10)):
        try:
            value = text if size is None else text[:size]
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue

    return None


def filter_by_period(orders, period, today=None):

    today = today or date.today()

    if period == "All Time":
        return list(orders)

    if period == "Today":
        start = today

    elif period == "This Week":
        start = today - timedelta(days=today.weekday())

    elif period == "This Month":
        start = today.replace(day=1)

    elif period == "This Year":
        start = today.replace(month=1, day=1)

    else:
        return list(orders)

    result = []

    for order in orders:
        day = order_date(order)

        if day is not None and start <= day <= today:
            result.append(order)

    return result


def render():

    ui.load_ui_css("admin")

    all_orders = get_orders()

    ui.page_header(
        "Business Reports",
        "Review the shop's laundry operations, revenue, and order performance."
    )

    if not all_orders:
        st.info("No data is available for reports yet.")
        return

    with st.container(key="kc_period"):

        period = st.selectbox(
            "Report Period (by date the order was submitted)",
            PERIODS,
            key="report_period"
        )

    orders = filter_by_period(all_orders, period)

    if not orders:
        st.info(f"There are no orders for the period: {period}.")
        return

    total_orders = len(orders)

    paid_orders = [
        order for order in orders
        if order[11] == "Paid"
    ]

    unpaid_orders = [
        order for order in orders
        if order[11] == "Unpaid"
    ]

    total_revenue = sum(
        order[7] or 0
        for order in paid_orders
    )

    completed_orders = sum(
        order[10] == "Claimed"
        for order in orders
    )

    ui.stat_cards([
        {
            "title": "Total Orders",
            "value": total_orders,
            "note": period,
            "icon": "wirte.png",
            "start": "#1E6FB8", "end": "#2F80D0",
        },
        {
            "title": "Total Revenue",
            "value": ui.peso(total_revenue),
            "note": "From paid orders",
            "icon": "growth-graph.png",
            "start": "#187A41", "end": "#2A9D5C",
        },
        {
            "title": "Paid Orders",
            "value": len(paid_orders),
            "note": "Payments completed",
            "icon": "bill.png",
            "start": "#0F766E", "end": "#14958B",
        },
        {
            "title": "Unpaid Orders",
            "value": len(unpaid_orders),
            "note": "Waiting for payment",
            "icon": "warning-sign.png",
            "start": "#B94F06", "end": "#D9690F",
        },
        {
            "title": "Claimed Orders",
            "value": completed_orders,
            "note": "Completed orders",
            "icon": "red_clipboard.png",
            "start": "#4C3FA3", "end": "#6455C7",
        },
    ])

    left, right = st.columns(2, gap="large")

    with left:

        with st.container(key="kc_report_status"):

            ui.section_title("Orders by Status")

            status_counts = {}

            for order in orders:

                status = order[10]

                status_counts[status] = (
                    status_counts.get(status, 0) + 1
                )

            st.markdown(
                ui.bar_list([
                    (
                        status,
                        f"{count} order(s)",
                        count / total_orders,
                        ui.STATUS_BAR_COLORS.get(status, "#2563A8")
                    )
                    for status, count in status_counts.items()
                ]),
                unsafe_allow_html=True
            )

    with right:

        with st.container(key="kc_report_revenue"):

            ui.section_title("Revenue by Laundry Service")

            service_revenue = {}

            for order in paid_orders:

                service = order[4]
                amount = order[7] or 0

                service_revenue[service] = (
                    service_revenue.get(service, 0) + amount
                )

            if service_revenue:

                top = max(service_revenue.values()) or 1

                st.markdown(
                    ui.bar_list([
                        (service, ui.peso(revenue), revenue / top, "#2563A8")
                        for service, revenue in sorted(
                            service_revenue.items(),
                            key=lambda item: item[1],
                            reverse=True
                        )
                    ]),
                    unsafe_allow_html=True
                )

            else:
                st.info("No recorded revenue yet.")

    with st.container(key="kc_report_payment"):

        ui.section_title("Payment Summary")

        paid_percentage = (
            len(paid_orders) / total_orders
        ) * 100

        st.markdown(
            f'<div class="k-big">{paid_percentage:.1f}%</div>'
            + ui.bar_list([
                (
                    "Payment Completion Rate",
                    f"{len(paid_orders)} of {total_orders} orders paid",
                    paid_percentage / 100,
                    "#187A41"
                )
            ]),
            unsafe_allow_html=True
        )