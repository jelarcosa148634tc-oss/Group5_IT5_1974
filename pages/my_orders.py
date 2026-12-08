
import streamlit as st
from datetime import date

from database import get_orders


def render_order_card(order, show_payment=False):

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

    payment_method = (
        order[14] if len(order) > 14 else "Not specified"
    )

    with st.container(border=True):

        st.subheader(f"Order IWYWH-{order_id:04d}")
        st.caption(f"Submitted: {created_at}")

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Customer**")
            st.write(customer_name)

            st.write("**Contact Number**")
            st.write(contact or "Not provided")

            st.write("**Service**")
            st.write(service_name)

            st.write("**Estimated Weight**")
            st.write(f"{estimated_kg:.1f} kg")

            st.write("**Actual Weight**")
            st.write(
                f"{actual_kg:.1f} kg"
                if actual_kg is not None
                else "Not yet weighed"
            )

        with col2:

            st.write("**Order Status**")
            st.info(status)

            st.write("**Payment Status**")
            st.write(payment_status)

            st.write("**Payment Method**")
            st.write(payment_method)

            st.write("**Final Amount**")
            st.write(
                f"₱{total_amount:,.2f}"
                if total_amount is not None
                else "To be confirmed"
            )

        if notes:
            st.write("**Special Instructions**")
            st.write(notes)

        if status == "Ready for Pickup":
            st.success("Your laundry is ready for pickup.")

        elif status == "Claimed":
            st.success("This order has been claimed.")

        elif status == "Online Order Submitted":
            st.warning("Please bring your laundry to the shop.")


def render(page="Active Orders"):

    orders = get_orders()

    if page == "Active Orders":

        st.title("Active Orders")
        st.caption("Track the progress of your laundry orders.")

        active_orders = [
            order for order in orders
            if str(order[10]).strip().lower() != "claimed"
        ]

        if not active_orders:
            st.info("There are no active orders at the moment.")
            return

        for order in active_orders:
            render_order_card(order)

    elif page == "Payment":

        st.title("Payment")
        st.caption("View the payment status of your laundry orders.")

        if not orders:
            st.info("No payment records available yet.")
            return

        for order in orders:
            render_order_card(order, show_payment=True)

    elif page == "Today's Order":

        st.title("Today's Order")
        st.caption("View laundry orders submitted today.")

        today = date.today().strftime("%Y-%m-%d")

        todays_orders = [
            order for order in orders
            if str(order[9]).startswith(today)
        ]

        if not todays_orders:
            st.info("There are no orders submitted today.")
            return

        for order in todays_orders:
            render_order_card(order)
