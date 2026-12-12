import streamlit as st

from database import get_orders, update_order_status
import ui_kit as ui


STAGES = [
    "Laundry Received",
    "Processing",
    "Folding / Pressing",
    "Ready for Pickup",
    "Claimed"
]


def render():

    ui.load_ui_css("staff")

    ui.page_header(
        "Update Laundry Status",
        "Track and update the progress of customer laundry orders."
    )

    # Message left by the previous run (the page reloads after a save)
    flash = st.session_state.pop("status_flash", None)

    if flash:
        st.success(flash)

    orders = get_orders()

    active_orders = [
        order for order in orders
        if order[10] in [
            "Laundry Received",
            "Processing",
            "Folding / Pressing",
            "Ready for Pickup"
        ]
    ]

    if not active_orders:
        st.info("There are no active laundry orders to update.")
        return

    with st.container(key="kc_select"):

        ui.section_title("Select an Order", len(active_orders))

        selected_order = st.selectbox(
            "Customer Order",
            active_orders,
            format_func=lambda order: (
                f"{ui.ref(order[0])} | "
                f"{order[1]} | {order[10]}"
            )
        )

    order_id = selected_order[0]
    current_status = selected_order[10]
    payment_status = selected_order[11]

    with st.container(key="kc_details"):

        ui.section_title("Order Information")

        actual_text = (
            f"{selected_order[6]:.1f} kg"
            if selected_order[6] is not None
            else "Not yet weighed"
        )

        current_index = (
            STAGES.index(current_status)
            if current_status in STAGES
            else 0
        )

        st.markdown(
            ui.stepper(STAGES, current_index)
            + ui.tiles([
                ("Order Reference", ui.ref(order_id)),
                ("Customer Name", ui.esc(selected_order[1])),
                ("Service", ui.esc(selected_order[4])),
                ("Current Laundry Status", ui.status_badge(current_status)),
                ("Actual Weight", actual_text),
                ("Payment Status", ui.payment_badge(payment_status)),
            ]),
            unsafe_allow_html=True
        )

    with st.container(key="kc_update"):

        ui.section_title("Update Laundry Progress")

        if current_status == "Laundry Received":

            if payment_status != "Paid":
                st.markdown(
                    ui.callout(
                        "Payment must be completed before "
                        "washing and drying can begin.",
                        "warn"
                    ),
                    unsafe_allow_html=True
                )
                return

            available_statuses = ["Processing"]

        elif current_status == "Processing":

            available_statuses = ["Folding / Pressing"]

        elif current_status == "Folding / Pressing":

            available_statuses = ["Ready for Pickup"]

        elif current_status == "Ready for Pickup":

            available_statuses = ["Claimed"]

        else:
            st.info("This order cannot be updated at this stage.")
            return

        new_status = st.selectbox(
            "Next Laundry Stage",
            available_statuses
        )

        if st.button(
            "Save Status Update",
            type="primary",
            use_container_width=True
        ):

            update_order_status(order_id, new_status)

            st.session_state["status_flash"] = (
                f"{ui.ref(order_id)} has been updated to {new_status}."
            )

            st.rerun()