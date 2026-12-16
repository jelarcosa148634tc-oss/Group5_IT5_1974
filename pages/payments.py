import streamlit as st

from database import get_orders, record_payment
import ui_kit as ui
import options_store as store
import confirm_remove
import period_bar
from database import connect


def column_value(order, index, default=None):
    if len(order) > index and order[index] is not None:
        return order[index]

    return default


def scroll_box(height=640):
    """A box with its own scroll bar, so long lists do not stretch the page.
    Falls back to a normal container on very old Streamlit versions."""

    try:
        return st.container(height=height, border=False)
    except TypeError:
        return st.container()


def toggle_open(order_id):
    """Only one payment form is open at a time: opening one closes the
    other; pressing the open one again closes it."""

    if st.session_state.get("payments_open") == order_id:
        st.session_state["payments_open"] = None
    else:
        st.session_state["payments_open"] = order_id


def cancel_order_record(order_id, label):
    """Cancel an order that has not been paid yet."""

    with connect() as conn:
        cursor = conn.execute("""
            UPDATE orders
            SET status = 'Cancelled'
            WHERE id = ?
            AND payment_status != 'Paid'
            AND status NOT IN ('Claimed', 'Cancelled')
        """, (order_id,))
        conn.commit()

    if cursor.rowcount:
        return True, f"{label} was cancelled."

    return False, "This order can no longer be cancelled."


def render_unpaid_card(order):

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
            f'{ui.order_type_badge(order_id)}'
            f'{ui.payment_badge("Unpaid")}'
            '</div></div>',
            unsafe_allow_html=True
        )

        is_open = st.session_state.get("payments_open") == order_id
        payment_key = f"payment_form_{order_id}"

        pay_col, cancel_col = st.columns([3, 1])

        with pay_col:
            st.button(
                "Close" if is_open else "Record Payment",
                key=f"open_{order_id}",
                type="secondary" if is_open else "primary",
                on_click=toggle_open,
                args=(order_id,),
                use_container_width=True
            )

        with cancel_col:
            with st.container(key=f"remove_cancelorder_{order_id}"):
                if st.button(
                    "Cancel Order",
                    key=f"cancel_order_btn_{order_id}",
                    use_container_width=True
                ):
                    label = ui.ref(order_id)

                    def remover(oid=order_id, text=label):
                        return cancel_order_record(oid, text)

                    confirm_remove.ask_to_confirm(
                        "Are you sure you want to cancel this order?",
                        f"{label} — {customer_name}",
                        "Use this when the customer no longer wants the "
                        "laundry service. It cannot be undone.",
                        "Yes, cancel order",
                        remover,
                        "payments_flash"
                    )

        if is_open:
            # keyed wrapper so the form can slide open (see the CSS)
            with st.container(key=f"payopen_{order_id}"):
                render_payment_form(order, payment_key)


def render_payment_form(order, payment_key):

    order_id = order[0]
    total_amount = float(order[7] or 0)

    st.divider()
    st.markdown("#### Record Customer Payment")

    with st.form(key=f"form_{order_id}"):

        # the customer may pay differently from what they chose online,
        # so staff picks the method actually used
        preferred = column_value(order, 14, "Cash")
        method_options = [
            o["name"]
            for o in store.get_options(store.PAYMENT, only_active=True)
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

        st.markdown(f"**Total Amount:** ₱{total_amount:,.2f}")

        submitted = st.form_submit_button(
            "Confirm Payment",
            type="primary",
            use_container_width=True
        )

    if submitted:

        if amount_received < total_amount:
            st.error("Amount received is insufficient.")

        elif record_payment(order_id, payment_method, amount_received):
            st.session_state["payments_open"] = None
            st.session_state["payments_flash"] = (
                f"Payment for {ui.ref(order_id)} recorded successfully!"
            )
            st.rerun()

        else:
            st.error(
                "Payment could not be recorded. Please refresh and try again."
            )


def render():

    ui.load_ui_css("staff")
    confirm_remove.load_css()
    st.markdown(
        """<style>
[data-testid="stMain"] div[class*="st-key-open_"] button {
    height: 52px !important; min-height: 52px !important;
}
/* the payment form slides down and fades in when a card is opened */
div[class*="st-key-payopen_"] {
    animation: payOpen 0.5s cubic-bezier(0.2, 0.8, 0.2, 1) both;
    transform-origin: top center;
}
@keyframes payOpen {
    0%   { opacity: 0; transform: translateY(-18px) scale(0.97); }
    60%  { opacity: 1; }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}
/* the opened card gets a green glow */
div[class*="st-key-kc_unpaid_"] {
    transition: box-shadow 0.35s ease, border-color 0.35s ease,
                transform 0.35s ease !important;
}
div[class*="st-key-kc_unpaid_"]:has(div[class*="st-key-payopen_"]) {
    border-color: #238B57 !important;
    box-shadow: 0 0 0 3px rgba(35, 139, 87, 0.22),
                0 12px 28px rgba(23, 107, 74, 0.22) !important;
}
@media (prefers-reduced-motion: reduce) {
    div[class*="st-key-payopen_"] { animation: none; }
}
</style>""",
        unsafe_allow_html=True
    )

    flash = st.session_state.pop("payments_flash", None)

    if flash:
        confirm_remove.show_success(flash)

    ui.page_header(
        "Laundry Payments",
        "Manage customer payments and payment records."
    )

    period, custom_range, period_label = period_bar.render("pay", show_print=False)

    orders = period_bar.filter_by_period(
        get_orders(), period, custom_range=custom_range
    )

    if period != "All Time":
        st.markdown(
            f'<div style="background:#EAF2FD;border:1px solid #C5D9F2;'
            f'border-radius:10px;color:#10132F;font-size:16px;font-weight:600;'
            f'padding:9px 14px;margin:6px 0 12px 0;">Showing orders submitted: '
            f'<b>{ui.esc(period_label)}</b></div>',
            unsafe_allow_html=True
        )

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

    # PAYMENT SUMMARY CARDS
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

    # UNPAID ORDERS (Online on the left, Walk-In on the right)

    if not unpaid_orders:

        st.info("There are no unpaid orders awaiting payment.")

    else:

        online_unpaid = [o for o in unpaid_orders if not ui.is_walkin_id(o[0])]
        walkin_unpaid = [o for o in unpaid_orders if ui.is_walkin_id(o[0])]

        online_col, walkin_col = st.columns(2, gap="large")

        for column, title, group in (
            (online_col, "Online Orders", online_unpaid),
            (walkin_col, "Walk-In Orders", walkin_unpaid),
        ):
            with column:

                ui.section_title(title, len(group))

                if not group:
                    st.info(f"No unpaid {title.lower()}.")

                else:
                    with scroll_box(620):
                        for order in group:
                            render_unpaid_card(order)

    # PAYMENT HISTORY + CANCELLED ORDERS (same table design as the
    # Recent Laundry Orders list of the dashboard)
    st.markdown("""<style>
.dd-title {
    display: flex; align-items: center; gap: 10px;
    color: #1B2430; font-size: 20px; font-weight: 800;
}
.dd-title::before {
    content: ""; width: 5px; height: 22px; border-radius: 3px;
    background: #F97316;
}
.dd-count { color: #374151; font-size: 16px; font-weight: 800; }
.dd-sub { color: #374151; font-size: 15px; font-weight: 600; margin: 4px 0 0 15px; }
.dd-table { margin-top: 14px; }
.dd-head, .dd-row {
    display: grid; grid-template-columns: 2.4fr 1.6fr 1.1fr 1.5fr;
    gap: 10px; align-items: center; padding: 13px 14px;
}
.dd-head {
    background: #F1F4F9; border-radius: 12px; color: #374151;
    font-size: 13px; font-weight: 800; letter-spacing: .05em;
    position: sticky; top: 0; z-index: 1;
}
.dd-row { border-bottom: 1px solid #E5E9F0; color: #111827; font-size: 16px; font-weight: 600; }
.dd-row:hover { background: #F3F8FF; }
.dd-ref { font-weight: 800; color: #0B1033; font-size: 16.5px; }
.dd-cust { color: #374151; font-size: 14.5px; font-weight: 600; margin-top: 3px; }
.dd-method { font-weight: 800; color: #111827; }
.dd-amount { font-weight: 800; color: #166534; font-size: 17px; }
.dd-amount.cx { color: #991B1B; }
.dd-empty { color: #374151; font-size: 16px; font-weight: 600; padding: 26px 8px; text-align: center; }
@media (max-width: 900px) {
    .dd-head, .dd-row { grid-template-columns: 1.8fr 1.4fr 1fr; }
    .dd-head div:nth-child(4), .dd-row div:nth-child(4) { display: none; }
}
</style>""", unsafe_allow_html=True)

    def title(text, count):
        return (f'<div class="dd-title">{text} '
                f'<span class="dd-count">({count})</span></div>')

    with st.container(key="kc_payment_history"):

        st.markdown(title("Payment History", len(paid_orders)),
                    unsafe_allow_html=True)

        if not paid_orders:

            st.markdown(
                '<div class="dd-empty">No completed payments yet.</div>',
                unsafe_allow_html=True
            )

        else:

            rows = (
                '<div class="dd-head"><div>ORDER NO.</div>'
                '<div>PAYMENT</div><div>AMOUNT</div><div>PAID ON</div></div>'
            )

            for order in paid_orders:

                method = column_value(order, 18, "Not recorded")
                paid_at = column_value(order, 21, "Not available")

                rows += (
                    '<div class="dd-row">'
                    f'<div><div class="dd-ref">{ui.ref(order[0])} '
                    f'{ui.order_type_badge(order[0])}</div>'
                    f'<div class="dd-cust">{ui.esc(order[1])} · '
                    f'{ui.esc(order[4])}</div></div>'
                    f'<div><div class="dd-method">{ui.esc(method)}</div>'
                    f'<div style="margin-top:4px;">{ui.payment_badge("Paid")}'
                    '</div></div>'
                    f'<div class="dd-amount">{ui.peso(order[7] or 0)}</div>'
                    f'<div>{ui.esc(paid_at)}</div>'
                    '</div>'
                )

            with scroll_box(520):
                st.markdown(f'<div class="dd-table">{rows}</div>',
                            unsafe_allow_html=True)

    cancelled_orders = [o for o in orders if o[10] == "Cancelled"]

    with st.container(key="kc_cancelled_history"):

        st.markdown(title("Cancelled Orders", len(cancelled_orders)),
                    unsafe_allow_html=True)

        if not cancelled_orders:

            st.markdown(
                '<div class="dd-empty">No cancelled orders.</div>',
                unsafe_allow_html=True
            )

        else:

            rows = (
                '<div class="dd-head"><div>ORDER NO.</div>'
                '<div>CUSTOMER</div><div>AMOUNT</div><div>SUBMITTED</div></div>'
            )

            for order in cancelled_orders:

                rows += (
                    '<div class="dd-row">'
                    f'<div><div class="dd-ref">{ui.ref(order[0])} '
                    f'{ui.order_type_badge(order[0])}</div>'
                    f'<div class="dd-cust">{ui.esc(order[4])} · '
                    f'{ui.status_badge("Cancelled")}</div></div>'
                    f'<div class="dd-method">{ui.esc(order[1])}</div>'
                    f'<div class="dd-amount cx">{ui.peso(order[7] or 0)}</div>'
                    f'<div>{ui.esc(order[9])}</div>'
                    '</div>'
                )

            with scroll_box(420):
                st.markdown(f'<div class="dd-table">{rows}</div>',
                            unsafe_allow_html=True)