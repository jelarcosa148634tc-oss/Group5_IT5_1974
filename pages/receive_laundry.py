import streamlit as st

from database import get_orders, get_all_services, receive_laundry
import ui_kit as ui
import confirm_remove


def render():

    ui.load_ui_css("staff")

    ui.page_header(
        "Receive Customer Laundry",
        "Verify the online order, weigh the laundry, and confirm the final charge."
    )

    # Pop-up left by the previous run (the page reloads after saving)
    received_flash = st.session_state.pop("receive_flash", None)

    if received_flash:
        confirm_remove.show_success(
            received_flash,
            "The customer can now proceed with payment at the shop."
        )

    orders = get_orders()

    pending_orders = [
        order for order in orders
        if order[10] == "Online Order Submitted"
    ]

    if not pending_orders:
        st.info("There are no online orders waiting for laundry drop-off.")
        return

    left_col, right_col = st.columns([1.5, 1], gap="large")

    # =====================================================
    # LEFT: PICK AN ORDER AND CHECK ITS DETAILS
    # =====================================================
    with left_col:

        with st.container(key="kc_pick"):

            ui.section_title("Orders Awaiting Drop-off", len(pending_orders))

            selected_order = st.selectbox(
                "Select Customer Order",
                pending_orders,
                format_func=lambda order: (
                    f"{ui.ref(order[0])} | {order[1]} | "
                    f"{order[4]} | Estimated: {order[5]:.1f} kg"
                )
            )

        with st.container(key="kc_info"):

            ui.section_title("Order Information")

            location = (
                selected_order[15] if len(selected_order) > 15 else ""
            )
            detergent = (
                selected_order[13] if len(selected_order) > 13 else None
            )
            preferred_payment = (
                selected_order[14] if len(selected_order) > 14 else None
            )
            separate = (
                "Yes" if len(selected_order) > 12 and selected_order[12]
                else "No"
            )

            info = ui.tiles([
                ("Order Reference", ui.ref(selected_order[0])),
                ("Customer Name", ui.esc(selected_order[1])),
                ("Contact", ui.esc(selected_order[2] or "Not provided")),
                ("Location", ui.esc(location or "Not provided")),
                ("Laundry Service", ui.esc(selected_order[4])),
                ("Estimated Weight", f"{float(selected_order[5]):.1f} kg"),
                ("Detergent", ui.esc(detergent or "Standard")),
                ("Separate Whites / Colors", separate),
                ("Preferred Payment", ui.esc(preferred_payment or "Not specified")),
            ])

            info += ui.addon_chips(selected_order)

            if selected_order[8]:
                info += ui.note_block(
                    "Special Instructions", selected_order[8]
                )

            st.markdown(info, unsafe_allow_html=True)

    # =====================================================
    # RIGHT: WEIGH AND CHARGE (stays on screen while scrolling)
    # =====================================================
    with right_col:

        with st.container(key="kc_sticky"):

            ui.section_title("Weigh Laundry")

            actual_weight = st.number_input(
                "Actual Laundry Weight (kg)",
                min_value=0.1,
                max_value=100.0,
                value=float(selected_order[5]),
                step=0.1
            )

            service_price = next(
                (
                    service[3]
                    for service in get_all_services()
                    if service[0] == selected_order[3]
                ),
                None
            )

            if service_price is None:
                st.error("The original service is no longer available.")
                return

            service_amount = actual_weight * service_price
            add_ons_amount = ui.addons_total(selected_order)
            add_ons_count = len(ui.get_addons(selected_order))

            # laundry weight charge + the add-ons the customer chose
            final_amount = service_amount + add_ons_amount

            st.markdown(
                ui.receipt([
                    (
                        f"Laundry ({actual_weight:.1f} kg × ₱{service_price:.2f})",
                        ui.peso(service_amount)
                    ),
                    (
                        f"Add-ons ({add_ons_count})",
                        ui.peso(add_ons_amount)
                    ),
                ])
                + ui.money_box(
                    "Final Laundry Charge",
                    ui.peso(final_amount),
                    "Laundry charge + add-ons"
                ),
                unsafe_allow_html=True
            )

            if st.button(
                "Confirm Laundry Received",
                type="primary",
                use_container_width=True
            ):

                receive_laundry(
                    selected_order[0],
                    actual_weight,
                    final_amount
                )

                st.session_state["receive_flash"] = (
                    f"Order {ui.ref(selected_order[0])} "
                    "has been marked as Laundry Received!"
                )

                st.rerun()