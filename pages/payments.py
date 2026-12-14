import streamlit as st

from database import get_orders, record_payment
import ui_kit as ui
import options_store as store


def column_value(order, index, default=None):
    if len(order) > index and order[index] is not None:
        return order[index]

    return default


def render():

    ui.load_ui_css("staff")

    ui.page_header(
        "Laundry Payments",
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

    ui.stat_cards([
        {
            "title": "Total Payments",
            "value": ui.peso(total_paid),
            "note": "Recorded so far",
            "icon": "hand.png",
            "start": "#1E6FB8", "end": "#2F80D0",
        },
        {
            "title": "Paid Orders",
            "value": len(paid_orders),
            "note": "Payments completed",
            "icon": "bill.png",
            "start": "#187A41", "end": "#2A9D5C",
        },
        {
            "title": "Unpaid Orders",
            "value": len(unpaid_orders),
            "note": "Weighed, waiting for payment",
            "icon": "warning-sign.png",
            "start": "#B94F06", "end": "#D9690F",
        },
        {
            "title": "Pending Amount",
            "value": ui.peso(pending_amount),
            "note": "Still to be collected",
            "icon": "file.png",
            "start": "#B42318", "end": "#D92D20",
        },
    ])

    ui.section_title("Unpaid Orders", len(unpaid_orders))

    if not unpaid_orders:

        st.info("There are no unpaid orders awaiting payment.")

    else:

        for order in unpaid_orders:

            order_id = order[0]
            customer_name = order[1]
            service_name = order[4]
            actual_kg = float(order[6] or 0)
            total_amount = float(order[7] or 0)

            with st.container(key=f"kc_unpaid_{order_id}"):

                st.markdown(
                    '<div class="k-top"><div>'
                    f'<div class="k-ref">{ui.ref(order_id)} — '
                    f'{ui.esc(customer_name)}</div>'
                    f'<div class="k-date">{ui.esc(service_name)} · '
                    f'{actual_kg:.1f} kg</div>'
                    '</div><div class="k-side">'
                    f'<div class="k-amount">{ui.peso(total_amount)}</div>'
                    f'{ui.payment_badge("Unpaid")}'
                    '</div></div>',
                    unsafe_allow_html=True
                )

                payment_key = f"payment_form_{order_id}"

                if st.button(
                    "Record Payment",
                    key=f"open_{order_id}",
                    type="primary",
                    use_container_width=True
                ):
                    st.session_state[payment_key] = True

                if st.session_state.get(payment_key, False):

                    st.divider()
                    st.markdown("#### Record Customer Payment")

                    with st.form(key=f"form_{order_id}"):

                        preferred = column_value(order, 14, "Cash")
                        method_options = [
                            o["name"]
                            for o in store.get_options(
                                store.PAYMENT, only_active=True
                            )
                        ] or ["Cash", "GCash", "Maya"]

                        if preferred not in method_options:
                            method_options.append(preferred)

                        payment_method = st.selectbox(
                            "Payment Method (actually used)",
                            method_options,
                            index=method_options.index(preferred),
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
                                        f"Payment for {ui.ref(order_id)} "
                                        "recorded successfully!"
                                    )

                                    st.rerun()

                                else:

                                    st.error(
                                        "Payment could not be recorded. "
                                        "Please refresh and try again."
                                    )

    ui.section_title("Payment History", len(paid_orders))

    if not paid_orders:

        st.info("No completed payments yet.")

    else:

        rows = ""

        for order in paid_orders:

            method = column_value(order, 18, "Not recorded")
            paid_at = column_value(order, 21, "Not available")

            rows += ui.row(
                f"{ui.ref(order[0])} — {ui.esc(order[1])}",
                [
                    f"Service: {ui.esc(order[4])}",
                    f"Payment Method: {ui.esc(method)} · "
                    f"Paid on {ui.esc(paid_at)}",
                ],
                f'<div class="k-amount">{ui.peso(order[7] or 0)}</div>'
                + ui.payment_badge("Paid")
            )

        st.markdown(rows, unsafe_allow_html=True)