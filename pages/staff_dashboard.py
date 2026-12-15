import streamlit as st

from database import get_orders
import ui_kit as ui
import walkin_store


def render():

    ui.load_ui_css("staff")

    orders = get_orders()
    walkin_ids = walkin_store.walkin_ids()
    walkin_total = sum(o[0] in walkin_ids for o in orders)
    walkin_today = walkin_store.todays_count()

    def count(status):
        return sum(order[10] == status for order in orders)

    ui.page_header(
        "Staff Dashboard",
        "Monitor incoming laundry orders and shop operations.",
        pill=f"{len(orders)} total orders"
    )

    ui.section_title("Order Overview")

    ui.stat_cards([
        {
            "title": "Online Orders",
            "value": count("Online Order Submitted"),
            "note": "Waiting for drop-off",
            "icon": "file.png",
            "start": "#1E6FB8", "end": "#2F80D0",
        },
        {
            "title": "Walk-In Orders",
            "value": walkin_total,
            "note": f"{walkin_today} today",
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
            "value": count("Processing"),
            "note": "Washing and drying",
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
        {
            "title": "Claimed",
            "value": count("Claimed"),
            "note": "Completed orders",
            "icon": "red_clipboard.png",
            "start": "#4C3FA3", "end": "#6455C7",
        },
        {
            "title": "Total Orders",
            "value": len(orders),
            "note": "All recorded orders",
            "icon": "dashboard.png",
            "start": "#10132F", "end": "#1B2A5E",
        },
    ])

    ui.section_title("Recent Laundry Orders")

    if not orders:
        st.info("No laundry orders have been submitted yet.")
        return

    rows = ""

    for order in orders[:5]:

        order_id = order[0]
        customer_name = order[1]
        service_name = order[4]
        estimated_kg = order[5]
        status = order[10]
        payment_status = order[11]

        rows += ui.row(
            f"{ui.ref(order_id)} — {ui.esc(customer_name)}",
            [f"{ui.esc(service_name)} · {float(estimated_kg):.1f} kg"],
            ui.order_type_badge(order_id)
            + ui.status_badge(status) + ui.payment_badge(payment_status)
        )

    st.markdown(rows, unsafe_allow_html=True)