import streamlit as st

from database import get_orders, update_order_status
import ui_kit as ui
import walkin_store
import confirm_remove


STAGES = [
    "Laundry Received",
    "Processing",
    "Folding / Pressing",
    "Ready for Pickup",
    "Claimed"
]


def render():

    ui.load_ui_css("staff")
    confirm_remove.load_css()

    ui.page_header(
        "Update Laundry Status",
        "Track and update the progress of customer laundry orders."
    )

    flash = st.session_state.pop("status_flash", None)

    if flash:
        confirm_remove.show_success(flash)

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

    walkin_ids = walkin_store.walkin_ids()
    online_active = [o for o in active_orders if o[0] not in walkin_ids]
    walkin_active = [o for o in active_orders if o[0] in walkin_ids]

    st.markdown(
        """<style>
[class*="st-key-stype_"] button {
    height: 54px !important; border-radius: 12px !important;
    border: 2px solid #176B4A !important; background: #FFFFFF !important;
    box-shadow: 0 2px 6px rgba(23, 107, 74, 0.12) !important;
    transition: all 0.18s ease !important;
}
[class*="st-key-stype_"] button p {
    color: #176B4A !important; font-size: 17px !important;
    font-weight: 800 !important;
}
[class*="st-key-stype_"] button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 14px rgba(23, 107, 74, 0.25) !important;
}
[class*="st-key-stype_"] button[kind="primary"] { background: #176B4A !important; }
[class*="st-key-stype_"] button[kind="primary"] p { color: #FFFFFF !important; }
</style>""",
        unsafe_allow_html=True
    )

    if st.session_state.get("status_type") not in ("online", "walkin"):
        st.session_state["status_type"] = "online"

    def pick_type(kind):
        st.session_state["status_type"] = kind

    online_col, walkin_col = st.columns(2, gap="small")

    for column, kind, label in (
        (online_col, "online", f"Online Orders ({len(online_active)})"),
        (walkin_col, "walkin", f"Walk-In Orders ({len(walkin_active)})"),
    ):
        with column:
            with st.container(key=f"stype_{kind}"):
                st.button(
                    label, key=f"stype_btn_{kind}", on_click=pick_type,
                    args=(kind,), use_container_width=True,
                    type=("primary"
                          if st.session_state["status_type"] == kind
                          else "secondary")
                )

    active_orders = (
        online_active if st.session_state["status_type"] == "online"
        else walkin_active
    )

    if not active_orders:
        st.info(
            "There are no active online orders to update."
            if st.session_state["status_type"] == "online"
            else "There are no active walk-in orders to update."
        )
        return

    with st.container(key="kc_select"):

        ui.section_title("Select an Order", len(active_orders))

        orders_by_id = {order[0]: order for order in active_orders}

        if st.session_state.get("update_status_order") not in orders_by_id:
            st.session_state.pop("update_status_order", None)

        selected_id = st.selectbox(
            "Customer Order",
            list(orders_by_id.keys()),
            format_func=lambda oid: (
                f"{ui.ref(oid)} | "
                f"{orders_by_id[oid][1]} | {orders_by_id[oid][10]}"
            ),
            key="update_status_order"
        )

        selected_order = orders_by_id[selected_id]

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

        def field(index, default=None):
            if len(selected_order) > index and selected_order[index] not in (None, ""):
                return selected_order[index]
            return default

        amount = field(7)
        final_amount = (
            ui.peso(amount) if amount is not None else "Not yet computed"
        )

        info = ui.stepper(STAGES, current_index) + ui.tiles([
            ("Order Reference", ui.ref(order_id)),
            ("Order Type", ui.order_type_badge(order_id)),
            ("Customer Name", ui.esc(selected_order[1])),
            ("Contact", ui.esc(field(2, "Not provided"))),
            ("Location", ui.esc(field(15, "Not provided"))),
            ("Service", ui.esc(selected_order[4])),
            ("Estimated Weight", f"{float(selected_order[5]):.1f} kg"),
            ("Actual Weight", actual_text),
            ("Detergent", ui.esc(field(13, "Standard"))),
            ("Separate Whites / Colors",
             "Yes" if field(12) else "No"),
            ("Preferred Payment", ui.esc(field(14, "Not specified"))),
            ("Current Laundry Status", ui.status_badge(current_status)),
            ("Payment Status", ui.payment_badge(payment_status)),
            ("Final Amount", final_amount, True),
        ])

        info += ui.addon_chips(selected_order)

        if field(8):
            info += ui.note_block("Special Instructions", field(8))

        st.markdown(info, unsafe_allow_html=True)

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
            available_statuses,
            key=f"next_stage_{order_id}_{current_status}"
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