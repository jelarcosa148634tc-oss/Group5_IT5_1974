
import streamlit as st
import json
import html
from datetime import date, datetime

from database import (
    get_orders,
    get_services,
    update_order,
    cancel_order
)


TRACKER_STAGES = [
    "Order Placed",
    "Payment",
    "Washing & Drying",
    "Folding / Pressing",
    "Ready for Pickup",
    "Completed"
]


def get_current_stage(order):

    status = order[10]
    payment_status = order[11]

    if status == "Online Order Submitted":
        return 0

    if status == "Laundry Received":

        if payment_status == "Paid":
            return 2

        return 1

    if status == "Processing":
        return 2

    if status == "Folding / Pressing":
        return 3

    if status == "Ready for Pickup":
        return 4

    if status == "Claimed":
        return 5

    return 0


def render_progress_tracker(order):

    current_stage = get_current_stage(order)
    is_completed = order[10] == "Claimed"

    tracker_html = """
    <style>
    .laundry-tracker {
        display: flex;
        justify-content: space-between;
        gap: 4px;
        margin: 25px 0 15px 0;
    }

    .tracker-stage {
        flex: 1;
        min-width: 0;
        text-align: center;
    }

    .tracker-circle {
        width: 30px;
        height: 30px;
        border-radius: 50%;
        margin: 0 auto 8px auto;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 14px;
        font-weight: 700;
        color: white;
    }

    .tracker-label {
        font-size: 11px;
        font-weight: 600;
        color: #10132F;
        line-height: 1.3;
        overflow-wrap: anywhere;
    }
    </style>

    <div class="laundry-tracker">
    """

    

def get_addons(order):

    try:
        if len(order) > 16 and order[16]:
            return json.loads(order[16])
    except (json.JSONDecodeError, TypeError):
        pass

    return []




def render_progress_tracker(order):

    current_stage = get_current_stage(order)
    is_completed = order[10] == "Claimed"

    st.divider()

    columns = st.columns(6)

    for index, stage in enumerate(TRACKER_STAGES):

        if is_completed or index < current_stage:
            background = "#238B57"
            text_color = "#FFFFFF"
            symbol = "✓"

        elif index == current_stage:
            background = "#E6AC25"
            text_color = "#10132F"
            symbol = str(index + 1)

        else:
            background = "#D1D5DB"
            text_color = "#10132F"
            symbol = str(index + 1)

        with columns[index]:

            st.markdown(
                f"""
                <div style="text-align: center;">
                    <div style="
                        width: 46px;
                        height: 46px;
                        border-radius: 50%;
                        background-color: {background};
                        color: {text_color};
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 19px;
                        font-weight: 700;
                        margin: 0 auto 10px auto;
                    ">
                        {symbol}
                    </div>
                    <p style="
                        color: #10132F;
                        font-size: 14px;
                        font-weight: 700;
                        line-height: 1.4;
                        margin: 0;
                    ">
                        {stage}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()

def render_edit_form(order):

    order_id = order[0]
    edit_key = f"edit_order_{order_id}"

    st.markdown("#### Edit Order Information")

    services = get_services()
    service_options = list(services)

    current_service = (
        order[3],
        order[4],
        "",
        0.0
    )

    if not any(service[0] == order[3] for service in service_options):
        service_options.append(current_service)

    service_ids = [service[0] for service in service_options]
    current_service_index = service_ids.index(order[3])

    customer_parts = order[1].split(",", 1)

    if len(customer_parts) == 2:
        default_last_name = customer_parts[0].strip()
        default_first_name = customer_parts[1].strip()
    else:
        default_first_name = order[1]
        default_last_name = ""

    with st.form(key=f"edit_order_form_{order_id}"):

        name_col1, name_col2 = st.columns(2)

        with name_col1:
            first_name = st.text_input(
                "First Name",
                value=default_first_name
            )

        with name_col2:
            last_name = st.text_input(
                "Last Name",
                value=default_last_name
            )

        contact = st.text_input(
            "Contact Number",
            value=order[2] or ""
        )

        customer_location = st.text_input(
            "Customer Location",
            value=order[15] if len(order) > 15 and order[15] else ""
        )

        selected_service = st.selectbox(
            "Laundry Service",
            service_options,
            index=current_service_index,
            format_func=lambda service: service[1]
        )

        estimated_weight = st.number_input(
            "Estimated Laundry Weight (kg)",
            min_value=0.5,
            max_value=100.0,
            value=float(order[5]),
            step=0.5
        )

        separate_clothes = st.checkbox(
            "Separate white and colored clothes",
            value=bool(order[12])
        )

        detergent_options = [
            "Standard",
            "Hypoallergenic",
            "Own Detergent"
        ]

        detergent_preference = st.selectbox(
            "Detergent Preference",
            detergent_options,
            index=(
                detergent_options.index(order[13])
                if order[13] in detergent_options
                else 0
            )
        )

        payment_options = ["Cash", "GCash", "Maya"]

        payment_preference = st.selectbox(
            "Preferred Payment Method",
            payment_options,
            index=(
                payment_options.index(order[14])
                if order[14] in payment_options
                else 0
            )
        )

        notes = st.text_area(
            "Special Care Notes",
            value=order[8] or ""
        )

        st.caption(
            "Your currently selected add-ons will be retained "
            "when you save your changes."
        )

        save_col, discard_col = st.columns(2)

        with save_col:
            submitted = st.form_submit_button(
                "Save Changes",
                use_container_width=True,
                key=f"save_edit_{order_id}"
            )

        with discard_col:
            discarded = st.form_submit_button(
                "Discard Changes",
                use_container_width=True,
                key=f"discard_edit_{order_id}"
            )

    if submitted:

        if not first_name.strip():
            st.error("Please enter your first name.")

        elif not last_name.strip():
            st.error("Please enter your last name.")

        elif not contact.strip():
            st.error("Please enter your contact number.")

        elif not customer_location.strip():
            st.error("Please enter your location.")

        else:

            customer_name = (
                f"{last_name.strip()}, {first_name.strip()}"
            )

            existing_addons = get_addons(order)

            updated = update_order(
                order_id=order_id,
                customer_name=customer_name,
                contact=contact.strip(),
                service_id=selected_service[0],
                service_name=selected_service[1],
                estimated_kg=estimated_weight,
                notes=notes.strip(),
                separate_whites_coloreds=separate_clothes,
                detergent_preference=detergent_preference,
                payment_preference=payment_preference,
                customer_location=customer_location.strip(),
                add_ons=existing_addons
            )

            if updated:
                st.session_state[edit_key] = False
                st.rerun()

            else:
                st.error(
                    "This order can no longer be edited."
                )

        if discarded:
            st.session_state[edit_key] = False
            st.rerun()



@st.dialog("Edit Laundry Order", width="large")
def show_edit_dialog(order):
    render_edit_form(order)


@st.dialog("Cancel Laundry Order", width="small")
def show_cancel_dialog(order):

    order_id = order[0]
    confirm_key = f"confirm_cancel_{order_id}"

    st.markdown("""
        <div style="
            background-color: #FDE8E7;
            padding: 22px;
            border-radius: 12px;
            border: 1px solid #E8A09A;
            margin-bottom: 18px;
        ">
            <h3 style="color: #991B1B; margin-top: 0;">
                Are you sure you want to cancel this order?
            </h3>
            <p style="color: #7F1D1D; margin-bottom: 0;">
                Once cancelled, this order will no longer continue.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("""
        <style>
        [class*="st-key-keep_order_"] button {
            background-color: #74C476 !important;
            color: #102A17 !important;
            border: none !important;
            font-weight: 700 !important;
        }

        [class*="st-key-keep_order_"] button:hover {
            background-color: #74C476 !important;
            color: #102A17 !important;
        }

        [class*="st-key-confirm_yes_"] button {
            background-color: white !important;
            color: #B42318 !important;
            border: 1px solid #C0392B !important;
            font-weight: 600 !important;
        }

        [class*="st-key-confirm_yes_"] button:hover {
            background-color: white !important;
            color: #B42318 !important;
            border: 1px solid #C0392B !important;
        }
        </style>
    """, unsafe_allow_html=True)

    keep_col, cancel_col = st.columns(2)

    with keep_col:
        if st.button(
            "Keep Order",
            key=f"keep_order_{order_id}",
            type="primary",
            use_container_width=True
        ):
            st.session_state[confirm_key] = False
            st.rerun()

    with cancel_col:
        if st.button(
            "Yes, Cancel Order",
            key=f"confirm_yes_{order_id}",
            type="secondary",
            use_container_width=True
        ):
            cancelled = cancel_order(order_id)

            st.session_state[confirm_key] = False

            if cancelled:
                st.rerun()
            else:
                st.error(
                    "This order can no longer be cancelled."
                )




def render_order_card(order, show_actions=False):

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

    customer_location = (
        order[15] if len(order) > 15 else ""
    )

    addons = get_addons(order)

    can_manage = (
        show_actions
        and status == "Online Order Submitted"
        and payment_status != "Paid"
    )

    edit_key = f"edit_order_{order_id}"
    confirm_key = f"confirm_cancel_{order_id}"

    with st.container(key=f"order_card_{order_id}", border=True):

        if can_manage:

            header_col, actions_col = st.columns(
                [8, 2],
                vertical_alignment="center",
                gap="small"
            )

            with header_col:
                st.subheader(f"Order IWYWH-{order_id:04d}")

            with actions_col:
                with st.container(
                    horizontal=True,
                    horizontal_alignment="right",
                    gap=0
                ):

                    if st.button(
                        "",
                        icon=":material/edit:",
                        help="Edit Order",
                        key=f"edit_icon_{order_id}"
                    ):
                        st.session_state[edit_key] = "open"
                        st.session_state[confirm_key] = "closed"
                        st.rerun()

                    if st.button(
                        "",
                        icon=":material/delete:",
                        help="Cancel Order",
                        key=f"delete_icon_{order_id}"
                    ):
                        st.session_state[confirm_key] = "open"
                        st.session_state[edit_key] = "closed"
                        st.rerun()

        else:
            st.subheader(f"Order IWYWH-{order_id:04d}")


        st.markdown(
            f"""
            <p style="
                font-size: 16px;
                font-weight: 600;
                color: #10132F;
                margin-top: -5px;
                margin-bottom: 15px;
            ">
                Submitted: {created_at}
            </p>
            """,
            unsafe_allow_html=True
        )

        if show_actions:
            render_progress_tracker(order)

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Customer**")
            st.write(customer_name)

            st.write("**Contact Number**")
            st.write(contact or "Not provided")

            st.write("**Location**")
            st.write(customer_location or "Not provided")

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

        if addons:

            st.write("**Selected Add-ons**")

            for addon in addons:

                addon_total = (
                    float(addon.get("price", 0)) *
                    int(addon.get("quantity", 1))
                )

                st.write(
                    f"- {addon.get('name', 'Add-on')} — "
                    f"₱{addon_total:,.2f}"
                )

        if notes:
            st.write("**Special Instructions**")
            st.write(notes)

        if status == "Ready for Pickup":
            st.success("Your laundry is ready for pickup.")

        elif status == "Claimed":
            st.success("Your laundry order is completed.")

        elif status == "Online Order Submitted":
            st.warning(
                "Please bring your laundry to the shop "
                "and present your order reference."
            )

        if can_manage and st.session_state.get(edit_key) == "open":
            show_edit_dialog(order)

        elif can_manage and st.session_state.get(confirm_key) == "open":
            show_cancel_dialog(order)



def render(page="Active Orders"):

    orders = get_orders()

    if page == "Active Orders":

        st.title("Active Orders")
        st.markdown(
            """
            <p style="
                font-size: 17px;
                font-weight: 600;
                color: #10132F;
                margin-top: -8px;
                margin-bottom: 20px;
            ">
                Track the progress of your laundry orders.
            </p>
            """,
            unsafe_allow_html=True
        )

        active_orders = [
            order for order in orders
            if order[10] not in ["Claimed", "Cancelled"]
        ]

        if not active_orders:
            st.info("There are no active orders at the moment.")
            return

        for order in active_orders:
            render_order_card(order, show_actions=True)

    elif page == "Payment":

        st.title("Payment")
        st.caption(
            "View the payment status of your laundry orders."
        )

        payment_orders = [
            order for order in orders
            if order[10] != "Cancelled"
        ]

        if not payment_orders:
            st.info("No payment records available yet.")
            return

        for order in payment_orders:
            render_order_card(order)

    
    elif page == "Today's Order":

        today = date.today()
        today_string = today.strftime("%Y-%m-%d")

        todays_orders = [
            order for order in orders
            if str(order[9]).startswith(today_string)
            and order[10] != "Cancelled"
        ]

        todays_orders.sort(
            key=lambda order: str(order[9])
        )

        queue_rows = []

        for index, order in enumerate(todays_orders, start=1):

            order_id = order[0]
            service_name = html.escape(str(order[4]))
            estimated_kg = float(order[5] or 0)

            try:
                submitted_time = datetime.strptime(
                    str(order[9]),
                    "%Y-%m-%d %I:%M %p"
                ).strftime("%I:%M %p")

            except ValueError:
                submitted_time = str(order[9])

            order_reference = f"IWYWH-{int(order_id):04d}"

            queue_rows.append(f"""
                <div class="queue-row">

                    <div class="queue-details">

                        <div class="queue-top">
                            <span class="queue-number">
                                {index:02d}
                            </span>

                            <span class="queue-reference">
                                {order_reference}
                            </span>
                        </div>

                        <div class="queue-service">
                            {service_name} · {estimated_kg:.1f} kg
                        </div>

                    </div>

                    <div class="queue-time">
                        {html.escape(submitted_time)}
                    </div>

                </div>
            """)

        if not todays_orders:
            st.info("There are no laundry orders submitted today.")

        else:

            queue_html = f"""
            <style>

                .queue-card {{
                    background: #FFFFFF;
                    border: 1px solid #C8E5DF;
                    border-radius: 22px;
                    overflow: hidden;
                    margin-top: 10px;
                }}

                .queue-header {{
                    background: #E2F0E5;
                    padding: 24px 28px;
                    border-bottom: 1px solid #C8E5DF;
                }}

                .queue-title {{
                    color: #10132F;
                    font-size: 23px;
                    font-weight: 700;
                }}

                .queue-count {{
                    color: #10132F;
                    font-size: 16px;
                    font-weight: 700;
                    margin-top: 5px;
                }}

                .queue-row {{
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    gap: 15px;
                    padding: 19px 28px;
                    border-bottom: 1px solid #E2EFEB;
                }}

                .queue-row:last-child {{
                    border-bottom: none;
                }}

                .queue-top {{
                    display: flex;
                    align-items: center;
                    gap: 12px;
                }}

                .queue-number {{
                    background: #E2F0E5;
                    color: #238B57;
                    width: 30px;
                    height: 30px;
                    border-radius: 50%;
                    display: inline-flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 13px;
                    font-weight: 700;
                }}

                .queue-reference {{
                    color: #10132F;
                    font-size: 16px;
                    font-weight: 700;
                }}

                .queue-service {{
                    color: #52645F;
                    font-size: 14px;
                    margin: 8px 0 0 42px;
                }}

                .queue-status {{
                    color: #238B57;
                    font-size: 13px;
                    font-weight: 700;
                    margin: 5px 0 0 42px;
                }}

                .queue-time {{
                    background: #EAF4F2;
                    color: #176B70;
                    padding: 9px 15px;
                    border-radius: 25px;
                    font-size: 14px;
                    font-weight: 600;
                    white-space: nowrap;
                }}

                .queue-footer {{
                    background: #EAF4F2;
                    padding: 16px 28px;
                    color: #176B70;
                    font-size: 13px;
                }}

                @media (max-width: 600px) {{
                    .queue-row {{
                        padding: 16px;
                    }}

                    .queue-header {{
                        padding: 20px;
                    }}

                    .queue-time {{
                        font-size: 12px;
                        padding: 7px 10px;
                    }}
                }}

            </style>

            <div class="queue-card">

                <div class="queue-header">

                    <div class="queue-title">
                        Today's Laundry Queue
                    </div>

                    <div class="queue-count">
                        {len(todays_orders)} order(s) submitted today,
                        {today.strftime('%A, %B')} {today.day}
                    </div>

                </div>

                {''.join(queue_rows)}

                <div class="queue-footer">
                    Confirmed pickups only
                </div>

            </div>
            """

            st.html(queue_html)