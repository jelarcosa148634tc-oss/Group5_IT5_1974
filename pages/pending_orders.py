import streamlit as st

from database import get_orders
import ui_kit as ui


def search_text(order):
    """Everything a staff member might type to find this order."""

    order_id = int(order[0])

    parts = [
        f"IWYWH-{order_id:04d}",
        f"{order_id:04d}",
        str(order_id),
        order[1],                                   # customer name
        order[2],                                   # contact number
        order[4],                                   # service
        order[5],                                   # estimated weight
        f"{float(order[5]):.1f} kg",
        order[8],                                   # special instructions
        order[9],                                   # date submitted
        order[13] if len(order) > 13 else "",       # detergent
        order[14] if len(order) > 14 else "",       # preferred payment
        order[15] if len(order) > 15 else "",       # location
    ]

    for addon in ui.get_addons(order):
        try:
            parts.append(addon.get("name", ""))
        except AttributeError:
            pass

    return " ".join(str(part) for part in parts if part is not None).lower()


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

    # SEARCH
    with st.container(key="kc_search"):

        query = st.text_input(
            "Search Pending Orders",
            placeholder=(
                "Search by order number, customer, contact, location, "
                "service, add-on, notes or date..."
            ),
            key="staff_pending_search"
        )

    terms = query.lower().split()

    if terms:
        filtered_orders = [
            order for order in pending_orders
            if all(term in search_text(order) for term in terms)
        ]
    else:
        filtered_orders = pending_orders

    if terms:
        st.markdown(
            ui.callout(
                f"Showing {len(filtered_orders)} of "
                f"{len(pending_orders)} pending orders",
                "info"
            ),
            unsafe_allow_html=True
        )

    if not filtered_orders:
        st.warning("No pending orders match your search.")
        return

    for order in filtered_orders:

        order_id = order[0]
        customer_name = order[1]
        contact = order[2]
        service_name = order[4]
        estimated_kg = order[5]
        notes = order[8]
        created_at = order[9]
        preferred_payment = order[14] if len(order) > 14 else None
        location = order[15] if len(order) > 15 else ""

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
                ("Location", ui.esc(location or "Not provided")),
                ("Laundry Service", ui.esc(service_name)),
                ("Estimated Weight", f"{float(estimated_kg):.1f} kg"),
                ("Preferred Payment", ui.esc(preferred_payment or "Not specified")),
            ])
            + ui.addon_chips(order)
        )

        if notes:
            card += ui.note_block("Special Instructions", notes)

        card += ui.callout(
            "Waiting for customer to bring laundry to the shop.",
            "warn"
        )

        card += '</div>'

        st.markdown(card, unsafe_allow_html=True)