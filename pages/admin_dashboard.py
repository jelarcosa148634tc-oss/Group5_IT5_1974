import streamlit as st

from database import get_orders, get_services
import ui_kit as ui


STATUSES = [
    "Online Order Submitted",
    "Laundry Received",
    "Processing",
    "Ready for Pickup",
    "Claimed"
]


def render():

    ui.load_ui_css("admin")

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
        {
            "title": "Total Recorded Revenue",
            "value": ui.peso(total_revenue),
            "note": "From paid orders",
            "icon": "growth-graph.png",
            "start": "#187A41", "end": "#2A9D5C",
        },
    ])

    with st.container(key="kc_status"):

        ui.section_title("Order Status Overview")

        bars = []

        for status in STATUSES:

            count = sum(
                order[10] == status
                for order in orders
            )

            bars.append((
                status,
                f"{count} order(s)",
                count / total_orders if total_orders else 0,
                ui.STATUS_BAR_COLORS.get(status, "#2563A8")
            ))

        st.markdown(ui.bar_list(bars), unsafe_allow_html=True)

    ui.section_title("Recent Laundry Orders")

    if not orders:
        st.info("No laundry orders have been recorded yet.")
        return

    rows = ""

    for order in orders[:5]:

        rows += ui.row(
            f"{ui.ref(order[0])} — {ui.esc(order[1])}",
            [f"{ui.esc(order[4])} · {float(order[5]):.1f} kg"],
            ui.status_badge(order[10]) + ui.payment_badge(order[11])
        )

    st.markdown(rows, unsafe_allow_html=True)