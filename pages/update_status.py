
import streamlit as st

from database import get_orders, update_order_status


def render():

    st.title("Update Laundry Status")

    st.write(
        "Track and update the progress of customer laundry orders."
    )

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

    st.subheader("Select an Order")

    selected_order = st.selectbox(
        "Customer Order",
        active_orders,
        format_func=lambda order: (
            f"IWYWH-{order[0]:04d} | "
            f"{order[1]} | {order[10]}"
        )
    )

    order_id = selected_order[0]
    current_status = selected_order[10]
    payment_status = selected_order[11]

    st.divider()

    st.subheader("Order Information")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Order Reference**")
        st.write(f"IWYWH-{order_id:04d}")

        st.write("**Customer Name**")
        st.write(selected_order[1])

        st.write("**Service**")
        st.write(selected_order[4])

    with col2:
        st.write("**Current Laundry Status**")
        st.info(current_status)

        st.write("**Actual Weight**")
        st.write(
            f"{selected_order[6]:.1f} kg"
            if selected_order[6] is not None
            else "Not yet weighed"
        )

        st.write("**Payment Status**")
        st.write(payment_status)

    st.divider()

    st.subheader("Update Laundry Progress")

    if current_status == "Laundry Received":

        if payment_status != "Paid":
            st.warning(
                "Payment must be completed before "
                "washing and drying can begin."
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

        st.success(
            f"IWYWH-{order_id:04d} has been updated to "
            f"{new_status}."
        )

        st.rerun()
