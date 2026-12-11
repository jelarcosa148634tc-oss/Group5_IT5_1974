import streamlit as st

from database import get_orders
import ui_kit as ui


def render():

    ui.load_ui_css("staff")

    orders = get_orders()

    pending_orders = [
        order for order in orders
        if order[10] == "Online Order Submitted"
    ]

    ui.page_header(
        "Pending Laundry Orders",
        "Customer orders submitted online and waiting for laundry drop-off.",
        pill=f"{len(pending_orders)} pending"
    )

    if not pending_orders:
        st.success("There are no pending orders right now.")
        return

    for order in pending_orders:

        order_id = order[0]
        customer_name = order[1]
        contact = order[2]
        service_name = order[4]
        estimated_kg = order[5]
        notes = order[8]
        created_at = order[9]

        card = (
            '<div class="k-card">'
            '<div class="k-top"><div>'
            f'<div class="k-ref">{ui.ref(order_id)}</div>'
            f'<div class="k-date">Submitted: {ui.esc(created_at)}</div>'
            '</div>'
            f'{ui.status_badge("Online Order Submitted")}'
            '</div>'
            + ui.tiles([
                ("Customer Name", ui.esc(customer_name)),
                ("Contact Information", ui.esc(contact or "Not provided")),
                ("Laundry Service", ui.esc(service_name)),
                ("Estimated Weight", f"{float(estimated_kg):.1f} kg"),
            ])
        )

        if notes:
            card += ui.note_block("Special Instructions", notes)

        card += ui.callout(
            "Waiting for customer to bring laundry to the shop.",
            "warn"
        )

        card += '</div>'

        st.markdown(card, unsafe_allow_html=True)
