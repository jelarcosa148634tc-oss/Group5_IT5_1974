
import streamlit as st
import base64
from pathlib import Path

from database import get_orders, record_payment


def get_icon(filename):
    image_path = Path("assets") / filename

    if not image_path.exists():
        return ""

    image_data = base64.b64encode(
        image_path.read_bytes()
    ).decode()

    return f"data:image/png;base64,{image_data}"


def render():

    st.title("Laundry Payments")

    st.markdown(
        "Manage customer payments and payment records."
    )

    orders = get_orders()

    unpaid_orders = [
        order for order in orders
        if order[10] == "Laundry Received"
        and order[11] == "Unpaid"
    ]

    paid_orders = [
        order for order in orders
        if order[11] == "Paid"
    ]

    total_paid = sum(
        float(order[7] or 0)
        for order in paid_orders
    )

    pending_amount = sum(
        float(order[7] or 0)
        for order in unpaid_orders
    )

    payment_cards = [
        {
            "title": "Total Payments",
            "value": f"₱{total_paid:,.2f}",
            "icon": "hand.png",
            "color": "#6baed6"
        },
        {
            "title": "Paid Orders",
            "value": str(len(paid_orders)),
            "icon": "bill.png",
            "color": "#74c476"
        },
        {
            "title": "Unpaid Orders",
            "value": str(len(unpaid_orders)),
            "icon": "warning-sign.png",
            "color": "#fdae6b"
        },
        {
            "title": "Pending Amount",
            "value": f"₱{pending_amount:,.2f}",
            "icon": "file.png",
            "color": "#ef3b2c"
        }
    ]

        # PAYMENT SUMMARY CARDS
    columns = st.columns(4)

    for index, card in enumerate(payment_cards):

        icon = get_icon(card["icon"])

        with columns[index]:

            html = f"""
<div style="
    background-color: {card['color']};
    border-radius: 14px;
    padding: 20px;
    min-height: 145px;
    color: white;
">
    <div style="
        display: flex;
        justify-content: space-between;
        align-items: center;
    ">
        <span style="
            font-size: 20px;
            font-weight: 700;
            color: white;
        ">
            {card['title']}
        </span>

        <img src="{icon}" style="
            width: 45px;
            height: 45px;
            object-fit: contain;
            filter: brightness(0) invert(1);
        ">
    </div>

    <div style="
        font-size: 25px;
        font-weight: 700;
        margin-top: 20px;
        color: white;
    ">
        {card['value']}
    </div>
</div>
"""

            st.html(html)


    # UNPAID ORDERS
    st.subheader("Unpaid Orders")

    if not unpaid_orders:

        st.info("There are no unpaid orders awaiting payment.")

    else:

        for order in unpaid_orders:

            order_id = order[0]
            customer_name = order[1]
            service_name = order[4]
            actual_kg = float(order[6] or 0)
            total_amount = float(order[7] or 0)

            with st.container(border=True):

                st.markdown(
                    f"### FF-{order_id:04d} — {customer_name}"
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.write(f"**Service:** {service_name}")
                    st.write(f"**Actual Weight:** {actual_kg:.1f} kg")

                with col2:
                    st.write("**Payment Status:** Unpaid")
                    st.markdown(f"### ₱{total_amount:,.2f}")

                payment_key = f"payment_form_{order_id}"

                if st.button(
                    "Record Payment",
                    key=f"open_{order_id}",
                    use_container_width=True
                ):
                    st.session_state[payment_key] = True

                if st.session_state.get(payment_key, False):

                    st.divider()
                    st.markdown("#### Record Customer Payment")

                    with st.form(key=f"form_{order_id}"):

                        payment_method = st.selectbox(
                            "Payment Method",
                            ["Cash", "GCash", "Maya"],
                            key=f"method_{order_id}"
                        )

                        amount_received = st.number_input(
                            "Amount Received (₱)",
                            min_value=0.0,
                            value=total_amount,
                            step=10.0,
                            key=f"amount_{order_id}"
                        )

                        change = max(
                            0,
                            amount_received - total_amount
                        )

                        st.markdown(
                            f"**Total Amount:** ₱{total_amount:,.2f}"
                        )

                        st.markdown(
                            f"**Change:** ₱{change:,.2f}"
                        )

                        submitted = st.form_submit_button(
                            "Confirm Payment",
                            type="primary",
                            use_container_width=True
                        )

                        if submitted:

                            if amount_received < total_amount:

                                st.error(
                                    "Amount received is insufficient."
                                )

                            else:

                                success = record_payment(
                                    order_id,
                                    payment_method,
                                    amount_received
                                )

                                if success:

                                    st.session_state[payment_key] = False

                                    st.success(
                                        f"Payment for FF-{order_id:04d} recorded successfully!"
                                    )

                                    st.rerun()

                                else:

                                    st.error(
                                        "Payment could not be recorded. Please refresh and try again."
                                    )

    st.divider()

    # PAYMENT HISTORY
    st.subheader("Payment History")

    if not paid_orders:

        st.info("No completed payments yet.")

    else:

        for order in paid_orders:

            with st.container(border=True):

                st.markdown(
                    f"**FF-{order[0]:04d} — {order[1]}**"
                )

                col1, col2 = st.columns(2)

                with col1:

                    st.write(f"Service: {order[4]}")
                    st.write(
                        f"Payment Method: {order[18] or 'Not recorded'}"
                    )

                with col2:

                    st.markdown(
                        f"### ₱{(order[7] or 0):,.2f}"
                    )

                    st.success("Paid")

                st.caption(
                    f"Payment Date: {order[21] or 'Not available'}"
                )
