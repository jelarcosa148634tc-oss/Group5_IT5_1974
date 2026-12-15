import streamlit as st

from database import get_orders
import ui_kit as ui


def render():

    ui.load_ui_css("admin")

    orders = get_orders()

    ui.page_header(
        "Manage Laundry Orders",
        "Monitor all customer orders and their progress "
        "throughout the laundry process.",
        pill=f"{len(orders)} orders"
    )

    if not orders:
        st.info("No laundry orders have been recorded yet.")
        return

    statuses = sorted(set(order[10] for order in orders))

    with st.container(key="kc_filters"):

        ui.section_title("Filter Orders")

        col1, col_type, col2 = st.columns([1, 1, 1.4])

        with col1:
            selected_status = st.selectbox(
                "Order Status",
                ["All"] + statuses
            )

        with col_type:
            selected_type = st.selectbox(
                "Order Type",
                ["All", "Online Orders", "Walk-In Orders"]
            )

        with col2:
            search_reference = st.text_input(
                "Search Orders",
                placeholder=(
                    "Order number, customer, contact, location, "
                    "service, add-on, date..."
                )
            )

    filtered_orders = orders

    if selected_type == "Online Orders":
        filtered_orders = [
            o for o in filtered_orders if not ui.is_walkin_id(o[0])
        ]
    elif selected_type == "Walk-In Orders":
        filtered_orders = [
            o for o in filtered_orders if ui.is_walkin_id(o[0])
        ]

    if selected_status != "All":
        filtered_orders = [
            order for order in filtered_orders
            if order[10] == selected_status
        ]

    terms = search_reference.strip().lower().split()

    if terms:
        filtered_orders = [
            order for order in filtered_orders
            if all(term in ui.search_text(order) for term in terms)
        ]

    ui.section_title("Orders", len(filtered_orders))

    if not filtered_orders:
        st.warning("No orders match your filters.")
        return

    for order in filtered_orders:

        order_id = order[0]
        customer_name = order[1]
        contact = order[2]
        service_name = order[4]
        estimated_kg = order[5]
        actual_kg = order[6]
        total_amount = order[7]
        notes = order[8]
        created_at = order[9]
        status = order[10]
        payment_status = order[11]

        location = order[15] if len(order) > 15 else ""
        preferred_payment = order[14] if len(order) > 14 else None
        paid_method = order[18] if len(order) > 18 else None

        actual_text = (
            f"{actual_kg:.1f} kg"
            if actual_kg is not None
            else "Not yet weighed"
        )

        amount_text = (
            ui.peso(total_amount)
            if total_amount is not None
            else "Not yet calculated"
        )

        card = (
            '<div class="k-card">'
            '<div class="k-top"><div>'
            f'<div class="k-ref">{ui.ref(order_id)} — {ui.esc(customer_name)}</div>'
            f'<div class="k-date">Submitted: {ui.esc(created_at)}</div>'
            '</div><div class="k-side">'
            f'{ui.order_type_badge(order_id)}'
            f'{ui.status_badge(status)}{ui.payment_badge(payment_status)}'
            '</div></div>'
            + ui.tiles([
                ("Contact", ui.esc(contact or "Not provided")),
                ("Location", ui.esc(location or "Not provided")),
                ("Service", ui.esc(service_name)),
                ("Estimated Weight", f"{float(estimated_kg):.1f} kg"),
                ("Actual Weight", actual_text),
                (
                    "Payment Method",
                    ui.esc(paid_method or preferred_payment or "Not specified")
                ),
                ("Final Amount", amount_text, True),
            ])
            + ui.addon_chips(order)
        )

        if notes:
            card += ui.note_block("Special Instructions", notes)

        card += '</div>'

        st.markdown(card, unsafe_allow_html=True)