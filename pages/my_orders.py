import streamlit as st
import walkin_store
import customer_auth
import options_store as store
import json
import html
from datetime import date, datetime

from database import (
    get_orders,
    get_services,
    get_all_services,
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

    steps = ""

    for index, stage in enumerate(TRACKER_STAGES):

        if is_completed or index < current_stage:
            state, symbol = "done", "✓"

        elif index == current_stage:
            state, symbol = "current", str(index + 1)

        else:
            state, symbol = "todo", str(index + 1)

        steps += (
            f'<div class="tk-step {state}">'
            f'<div class="tk-dot">{symbol}</div>'
            f'<div class="tk-label">{html.escape(stage)}</div>'
            f'</div>'
        )

    st.markdown(
        f'<div class="tk">{steps}</div>',
        unsafe_allow_html=True
    )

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

    prefix = f"eo_{order_id}_"

    def clear_state():
        for key in list(st.session_state.keys()):
            if str(key).startswith(prefix):
                del st.session_state[key]

    with st.container():

        name_col1, name_col2 = st.columns(2)

        with name_col1:
            first_name = st.text_input(
                "First Name",
                value=default_first_name,
                key=prefix + "first",
                disabled=True
            )

        with name_col2:
            last_name = st.text_input(
                "Last Name",
                value=default_last_name,
                key=prefix + "last",
                disabled=True
            )

        contact = st.text_input(
            "Contact Number",
            value=order[2] or "",
            key=prefix + "contact"
        )

        customer_location = st.text_input(
            "Customer Location",
            value=order[15] if len(order) > 15 and order[15] else "",
            key=prefix + "location"
        )

        selected_service = st.selectbox(
            "Laundry Service",
            service_options,
            index=current_service_index,
            format_func=lambda service: service[1],
            key=prefix + "service"
        )

        estimated_weight = st.number_input(
            "Estimated Laundry Weight (kg)",
            min_value=0.5,
            max_value=100.0,
            value=float(order[5]),
            step=0.5,
            key=prefix + "kg"
        )

        separate_clothes = st.checkbox(
            "Separate white and colored clothes",
            value=bool(order[12]),
            key=prefix + "sep"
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
            ),
            key=prefix + "det"
        )

        payment_options = ["Cash", "GCash", "Maya"]

        payment_preference = st.selectbox(
            "Preferred Payment Method",
            payment_options,
            index=(
                payment_options.index(order[14])
                if order[14] in payment_options
                else 0
            ),
            key=prefix + "pay"
        )

        notes = st.text_area(
            "Special Care Notes",
            value=order[8] or "",
            key=prefix + "notes"
        )

        current_addons = get_addons(order)
        current_names = {item.get("name") for item in current_addons}

        st.markdown("**Selected Add-ons**")

        edit_addons = []
        listed_names = set()

        all_options = store.get_options(store.ADDON)

        for group in dict.fromkeys(o["group"] for o in all_options):

            if group:
                st.markdown(
                    f'<div style="font-weight:800;color:#10132F;'
                    f'margin:10px 0 2px 0;">{html.escape(group)}</div>',
                    unsafe_allow_html=True
                )

            for opt in [o for o in all_options if o["group"] == group]:

                is_hanger = opt["code"] == "hanger"
                label = f"{opt['name']}  (+₱{opt['price']:,.2f})"

                on_now = (
                    "Hanger Service" in current_names if is_hanger
                    else opt["name"] in current_names
                )

                if not opt["active"] and not on_now:
                    continue

                listed_names.add("Hanger Service" if is_hanger else opt["name"])

                ticked = st.checkbox(
                    label, value=on_now, key=f"{prefix}ao_{opt['id']}"
                )

                if not ticked:
                    continue

                if is_hanger:
                    mode = st.radio(
                        "Hanger Service Option",
                        ["Per Piece (+₱5 each)", "Per Load (+₱30)"],
                        key=prefix + "hanger_mode", horizontal=True
                    )

                    if mode.startswith("Per Piece"):
                        old = next((i for i in current_addons
                                    if i.get("name") == "Hanger Service"
                                    and float(i.get("price", 0)) == 5.0), None)
                        qty = st.number_input(
                            "Number of Clothes", min_value=1, max_value=100,
                            value=int(old["quantity"]) if old else 1,
                            step=1, key=prefix + "hanger_qty"
                        )
                        edit_addons.append({"name": "Hanger Service",
                                            "price": 5.0, "quantity": int(qty)})
                    else:
                        edit_addons.append({"name": "Hanger Service",
                                            "price": 30.0, "quantity": 1})
                else:
                    edit_addons.append({"name": opt["name"],
                                        "price": float(opt["price"]),
                                        "quantity": 1})

        for item in current_addons:
            if item.get("name") not in listed_names:
                if st.checkbox(
                    f"{item.get('name')}  (+₱{float(item.get('price', 0)):,.2f})",
                    value=True,
                    key=f"{prefix}old_{item.get('name')}"
                ):
                    edit_addons.append(item)

        addons_total = sum(
            float(i.get("price", 0)) * int(i.get("quantity", 1))
            for i in edit_addons
        )

        service_price = float(selected_service[3] or 0)
        service_total = service_price * float(estimated_weight)

        st.markdown(
            '<div style="background:#10132F;color:#FFFFFF;border-radius:14px;'
            'padding:14px 18px;margin:14px 0 6px 0;">'
            '<div style="display:flex;justify-content:space-between;'
            'font-size:15px;font-weight:600;"><span>Service '
            f'({float(estimated_weight):g} kg × ₱{service_price:,.2f})</span>'
            f'<span>₱{service_total:,.2f}</span></div>'
            '<div style="display:flex;justify-content:space-between;'
            'font-size:15px;font-weight:600;margin-top:4px;">'
            f'<span>Add-ons ({len(edit_addons)})</span>'
            f'<span>₱{addons_total:,.2f}</span></div>'
            '<div style="display:flex;justify-content:space-between;'
            'font-size:20px;font-weight:900;margin-top:8px;'
            'border-top:1px solid rgba(255,255,255,.3);padding-top:8px;">'
            '<span>Estimated Total</span>'
            f'<span>₱{service_total + addons_total:,.2f}</span></div>'
            '<div style="font-size:13px;opacity:.85;margin-top:6px;">'
            'Final amount will be confirmed by staff after weighing.</div>'
            '</div>',
            unsafe_allow_html=True
        )

        save_col, discard_col = st.columns(2)

        with save_col:
            submitted = st.button(
                "Save Changes",
                use_container_width=True,
                key=f"save_edit_{order_id}"
            )

        with discard_col:
            discarded = st.button(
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

            existing_addons = edit_addons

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
                clear_state()
                st.session_state[edit_key] = False
                st.rerun()

            else:
                st.error(
                    "This order can no longer be edited."
                )

    if discarded:
        clear_state()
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




STATUS_STYLES = {
    "Online Order Submitted": ("#E3F0FB", "#0F4C81"),
    "Laundry Received": ("#E0F5F2", "#0F5F59"),
    "Processing": ("#FEF3C7", "#92400E"),
    "Folding / Pressing": ("#FFE8D1", "#9A3F08"),
    "Ready for Pickup": ("#DCF5E6", "#14633B"),
    "Claimed": ("#DCF5E6", "#14633B"),
    "Cancelled": ("#FDE8E7", "#991B1B"),
    "Expired": ("#FEF3C7", "#92400E"),
}


def load_order_css():
    st.markdown(
        """<style>
.pg-sub {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-wrap: wrap;
    margin: -8px 0 20px 0;
    font-size: 17px;
    font-weight: 600;
    color: #10132F;
}
.pg-count {
    background: #168BD2;
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 700;
    padding: 4px 14px;
    border-radius: 20px;
}

div[class*="st-key-order_card_"] {
    background: #FFFFFF !important;
    border: 1px solid #D5E5EE !important;
    border-radius: 18px !important;
    padding: 22px 24px !important;
    margin-bottom: 18px;
    box-shadow: 0 4px 14px rgba(16, 19, 47, 0.07);
    transition: box-shadow 0.25s ease, border-color 0.25s ease;
}
div[class*="st-key-order_card_"]:hover {
    border-color: #9CCBE8 !important;
    box-shadow: 0 12px 26px rgba(22, 139, 210, 0.18);
}

.oc-top {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-wrap: wrap;
}
.oc-ref {
    color: #10132F;
    font-size: 22px;
    font-weight: 700;
    line-height: 1.2;
}
.oc-date {
    color: #4B5B70;
    font-size: 14px;
    font-weight: 500;
    margin-top: 2px;
}
.oc-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 700;
    white-space: nowrap;
}

.oc-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 12px;
    margin-top: 6px;
}
.oc-tile {
    background: #F5FAFD;
    border: 1px solid #E1EDF4;
    border-radius: 12px;
    padding: 12px 14px;
    min-width: 0;
}
.oc-tile.hl {
    background: #10132F;
    border-color: #10132F;
}
.oc-k {
    color: #4B5B70;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}
.oc-v {
    color: #10132F;
    font-size: 16px;
    font-weight: 600;
    margin-top: 4px;
    overflow-wrap: anywhere;
}
.oc-tile.hl .oc-k {
    color: #BFEAF5;
}
.oc-tile.hl .oc-v {
    color: #FFFFFF;
    font-size: 20px;
    font-weight: 700;
}

.oc-label {
    color: #4B5B70;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin: 16px 0 8px 0;
}
.oc-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.oc-chip {
    background: #EAF5FC;
    border: 1px solid #BFE0F2;
    color: #0F4C81;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 14px;
    font-weight: 600;
}
.oc-note {
    background: #FFFBEB;
    border: 1px solid #F2E2A8;
    border-radius: 12px;
    padding: 12px 16px;
    color: #10132F;
    font-size: 15px;
}
.oc-callout {
    border-radius: 12px;
    padding: 12px 16px;
    margin-top: 16px;
    font-size: 15px;
    font-weight: 600;
    border: 1px solid;
}
.oc-callout.ok {
    background: #E8F7EE;
    border-color: #BFE6CE;
    color: #14633B;
}
.oc-callout.warn {
    background: #FFF6DD;
    border-color: #F2DCA0;
    color: #7A4B07;
}

.tk {
    display: flex;
    padding: 18px 0 14px 0;
    margin: 14px 0 16px 0;
    border-top: 1px solid #E3EEF4;
    border-bottom: 1px solid #E3EEF4;
}
.tk-step {
    flex: 1;
    position: relative;
    text-align: center;
    min-width: 0;
}
.tk-step:not(:first-child)::before {
    content: "";
    position: absolute;
    top: 19px;
    right: 50%;
    width: 100%;
    height: 5px;
    background: #D1D5DB;
    z-index: 0;
}
.tk-step.done:not(:first-child)::before,
.tk-step.current:not(:first-child)::before {
    background: #238B57;
}
.tk-dot {
    position: relative;
    z-index: 1;
    width: 43px;
    height: 43px;
    border-radius: 50%;
    margin: 0 auto 8px auto;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    font-weight: 700;
}
.tk-step.done .tk-dot {
    background: #238B57;
    color: #FFFFFF;
}
.tk-step.current .tk-dot {
    background: #E6AC25;
    color: #10132F;
    animation: tkPulse 1.8s ease-out infinite;
}
.tk-step.todo .tk-dot {
    background: #D1D5DB;
    color: #374151;
}
.tk-label {
    color: #10132F;
    font-size: 13px;
    font-weight: 700;
    line-height: 1.3;
    padding: 0 4px;
    overflow-wrap: anywhere;
}
.tk-step.todo .tk-label {
    color: #4B5B70;
    font-weight: 600;
}
@keyframes tkPulse {
    0%   { box-shadow: 0 0 0 0 rgba(230, 172, 37, 0.55); }
    70%  { box-shadow: 0 0 0 11px rgba(230, 172, 37, 0); }
    100% { box-shadow: 0 0 0 0 rgba(230, 172, 37, 0); }
}
@media (max-width: 700px) {
    .tk-dot { width: 34px; height: 34px; font-size: 15px; }
    .tk-step:not(:first-child)::before { top: 15px; }
    .tk-label { font-size: 11px; }
}

.pay-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 16px;
    margin: 6px 0 22px 0;
}
.pay-card {
    border-radius: 16px;
    padding: 18px 22px;
    min-height: 118px;
    color: #FFFFFF;
    box-shadow: 0 4px 10px rgba(16, 19, 47, 0.18);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
    -webkit-font-smoothing: antialiased;
}
.pay-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 14px 24px rgba(16, 19, 47, 0.28);
}
.pay-card .pk {
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 600;
}
.pay-card .pv {
    color: #FFFFFF;
    font-size: 32px;
    font-weight: 700;
    line-height: 1.1;
    margin-top: 6px;
    overflow-wrap: anywhere;
}
.pay-card .pn {
    color: #FFFFFF;
    font-size: 13px;
    margin-top: 6px;
}
.pay-howto {
    background: #EAF5FC;
    border: 1px solid #BFE0F2;
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 18px;
    color: #10132F;
    font-size: 15px;
}
.pay-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
    background: #FFFFFF;
    border: 1px solid #D5E5EE;
    border-radius: 16px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: 0 2px 8px rgba(16, 19, 47, 0.06);
    transition: transform 0.25s ease, box-shadow 0.25s ease,
                border-color 0.25s ease;
}
.pay-row:hover {
    transform: translateY(-2px);
    border-color: #9CCBE8;
    box-shadow: 0 10px 22px rgba(22, 139, 210, 0.16);
}
.pay-main {
    flex: 1 1 240px;
    min-width: 0;
}
.pay-ref {
    color: #10132F;
    font-size: 17px;
    font-weight: 700;
}
.pay-meta {
    color: #4B5B70;
    font-size: 14px;
    margin-top: 3px;
    overflow-wrap: anywhere;
}
.pay-side {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 6px;
}
.pay-amt {
    color: #10132F;
    font-size: 22px;
    font-weight: 700;
}
.pay-amt.pending {
    color: #7A4B07;
    font-size: 15px;
}

[class*="st-key-edit_icon_"] button,
[class*="st-key-delete_icon_"] button {
    transition: transform 0.2s ease;
}
[class*="st-key-edit_icon_"] button:hover,
[class*="st-key-delete_icon_"] button:hover {
    transform: translateY(-2px);
}
</style>""",
        unsafe_allow_html=True,
    )


def badge_html(text, background, color):
    return (
        f'<div class="oc-badge" '
        f'style="background:{background};color:{color};">'
        f'{html.escape(str(text))}</div>'
    )


def tile_html(label, value_html, extra_class=""):
    return (
        f'<div class="oc-tile {extra_class}">'
        f'<div class="oc-k">{label}</div>'
        f'<div class="oc-v">{value_html}</div>'
        f'</div>'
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

    order_expired = (
        status == "Cancelled" and customer_auth.is_expired(order[0])
    )

    if order_expired:
        status = "Expired"
    payment_status = order[11]

    payment_method = (
        order[14] if len(order) > 14 else None
    ) or "Not specified"

    customer_location = (
        order[15] if len(order) > 15 else ""
    ) or ""

    addons = get_addons(order)

    can_manage = (
        show_actions
        and status == "Online Order Submitted"
        and payment_status != "Paid"
    )

    edit_key = f"edit_order_{order_id}"
    confirm_key = f"confirm_cancel_{order_id}"

    status_background, status_color = STATUS_STYLES.get(
        status, ("#E5E7EB", "#374151")
    )

    header_html = (
        '<div class="oc-top"><div>'
        f'<div class="oc-ref">Order IWYWH-{order_id:04d}</div>'
        f'<div class="oc-date">Submitted: {html.escape(str(created_at))}</div>'
        '</div>'
        f'{badge_html(status, status_background, status_color)}'
        '</div>'
    )

    with st.container(key=f"order_card_{order_id}", border=True):

        if can_manage:

            header_col, actions_col = st.columns(
                [8, 2],
                vertical_alignment="center",
                gap="small"
            )

            with header_col:
                st.markdown(header_html, unsafe_allow_html=True)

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
            st.markdown(header_html, unsafe_allow_html=True)

        if show_actions:
            render_progress_tracker(order)

        payment_background, payment_color = (
            ("#DCF5E6", "#14633B")
            if payment_status == "Paid"
            else ("#FEF3C7", "#92400E")
        )

        actual_text = (
            f"{actual_kg:.1f} kg"
            if actual_kg is not None
            else "Not yet weighed"
        )

        amount_value, amount_final = amount_info(order)

        amount_text = (
            f"₱{amount_value:,.2f}" if amount_final
            else f"₱{amount_value:,.2f} (estimated)"
        )

        details = (
            '<div class="oc-grid">'
            + tile_html("Customer", html.escape(str(customer_name)))
            + tile_html(
                "Contact Number", html.escape(str(contact or "Not provided"))
            )
            + tile_html(
                "Location",
                html.escape(str(customer_location or "Not provided"))
            )
            + tile_html("Service", html.escape(str(service_name)))
            + tile_html("Estimated Weight", f"{estimated_kg:.1f} kg")
            + tile_html("Actual Weight", actual_text)
            + tile_html("Payment Method", html.escape(str(payment_method)))
            + tile_html(
                "Payment Status",
                badge_html(payment_status, payment_background, payment_color)
            )
            + tile_html(
                "Final Amount" if amount_final else "Estimated Amount",
                amount_text, "hl"
            )
            + '</div>'
        )

        if addons:

            chips = ""

            for addon in addons:

                addon_total = (
                    float(addon.get("price", 0)) *
                    int(addon.get("quantity", 1))
                )

                chips += (
                    '<div class="oc-chip">'
                    f'{html.escape(str(addon.get("name", "Add-on")))}'
                    f' · ₱{addon_total:,.2f}</div>'
                )

            details += (
                '<div class="oc-label">Selected Add-ons</div>'
                f'<div class="oc-chips">{chips}</div>'
            )

        if notes:
            details += (
                '<div class="oc-label">Special Instructions</div>'
                f'<div class="oc-note">{html.escape(str(notes))}</div>'
            )

        if status == "Ready for Pickup":
            details += (
                '<div class="oc-callout ok">'
                'Your laundry is ready for pickup.</div>'
            )

        elif status == "Claimed":
            details += (
                '<div class="oc-callout ok">'
                'Your laundry order is completed.</div>'
            )

        elif status == "Online Order Submitted":
            details += (
                '<div class="oc-callout warn">'
                'Please bring your laundry to the shop before '
                '7:00 PM today and present your order reference. '
                'This request expires at 7:00 PM.</div>'
            )

        elif status == "Expired":
            details += (
                '<div class="oc-callout warn">'
                'This request expired because the laundry was not brought '
                'to the shop before 7:00 PM. Please send a new order '
                'tomorrow, before 7:00 PM.</div>'
            )

        st.markdown(details, unsafe_allow_html=True)

        if can_manage and st.session_state.get(edit_key) == "open":
            show_edit_dialog(order)

        elif can_manage and st.session_state.get(confirm_key) == "open":
            show_cancel_dialog(order)



def column_value(order, index, default=None):
    """Safely read a column from an order row."""

    if len(order) > index and order[index] is not None:
        return order[index]

    return default


def amount_info(order):
    """(amount, is_final).  After staff weighs the laundry the amount is the
    staff's real total; before that it is the estimate (estimated kg x the
    service price + add-ons)."""

    if order[7] is not None:
        return float(order[7]), True

    price = 0.0

    for service in get_services():
        if service[0] == order[3]:
            price = float(service[3] or 0)

    for service in get_all_services():
        if service[0] == order[3]:
            price = float(service[3] or 0)

    add_ons = float(order[17] or 0) if len(order) > 17 else 0.0

    return float(order[5] or 0) * price + add_ons, False


def payment_row_html(order):

    order_id = order[0]
    service_name = html.escape(str(order[4]))
    estimated_kg = order[5]
    actual_kg = order[6]
    total_amount = order[7]
    created_at = html.escape(str(order[9]))
    order_status = html.escape(str(order[10]))
    is_paid = order[11] == "Paid"

    if actual_kg is not None:
        weight_text = f"{float(actual_kg):.1f} kg"
    else:
        weight_text = f"{float(estimated_kg):.1f} kg (estimated)"

    if is_paid:

        method = html.escape(
            str(column_value(order, 18) or column_value(order, 14, "Not recorded"))
        )
        paid_at = html.escape(str(column_value(order, 21, "Not available")))
        received = float(column_value(order, 19, 0) or 0)
        change = float(column_value(order, 20, 0) or 0)

        meta = (
            f'<div class="pay-meta">{service_name} · {weight_text}</div>'
            f'<div class="pay-meta">Paid on {paid_at} · {method}'
            f' · Received ₱{received:,.2f} · Change ₱{change:,.2f}</div>'
        )

        badge = badge_html("Paid", "#DCF5E6", "#14633B")

    else:

        method = html.escape(
            str(column_value(order, 14, "Not specified"))
        )

        meta = (
            f'<div class="pay-meta">{service_name} · {weight_text}</div>'
            f'<div class="pay-meta">Submitted {created_at} · '
            f'Order status: {order_status} · Preferred: {method}</div>'
        )

        badge = badge_html("Unpaid", "#FEF3C7", "#92400E")

    amount_value, amount_final = amount_info(order)

    if amount_final:
        amount = f'<div class="pay-amt">₱{amount_value:,.2f}</div>'
    else:
        amount = (
            f'<div class="pay-amt">₱{amount_value:,.2f}</div>'
            '<div class="pay-meta">Estimated · final price after weighing'
            '</div>'
        )

    return (
        '<div class="pay-row">'
        '<div class="pay-main">'
        f'<div class="pay-ref">Order IWYWH-{order_id:04d}</div>'
        f'{meta}'
        '</div>'
        f'<div class="pay-side">{amount}{badge}</div>'
        '</div>'
    )


def render_payment_page(orders):

    st.title("Payment")

    st.markdown(
        '<div class="pg-sub">'
        '<div>See your balance and the payment status of your orders.</div>'
        '</div>',
        unsafe_allow_html=True
    )

    payment_orders = [
        order for order in orders
        if order[10] != "Cancelled"
    ]

    if not payment_orders:
        st.info("No payment records available yet.")
        return

    paid_orders = [o for o in payment_orders if o[11] == "Paid"]
    unpaid_orders = [o for o in payment_orders if o[11] != "Paid"]

    total_paid = sum(float(o[7] or 0) for o in paid_orders)
    balance = sum(amount_info(o)[0] for o in unpaid_orders)
    awaiting_price = sum(1 for o in unpaid_orders if o[7] is None)

    if awaiting_price:
        balance_note = (
            f"Includes {awaiting_price} estimated order(s), "
            "final price after weighing"
        )
    elif unpaid_orders:
        balance_note = "Pay at the shop"
    else:
        balance_note = "You are all paid up"

    st.markdown(
        '<div class="pay-grid">'
        '<div class="pay-card" '
        'style="background: linear-gradient(135deg, #B42318, #D92D20);">'
        '<div class="pk">Balance to Pay</div>'
        f'<div class="pv">₱{balance:,.2f}</div>'
        f'<div class="pn">{balance_note}</div></div>'
        '<div class="pay-card" '
        'style="background: linear-gradient(135deg, #187A41, #2A9D5C);">'
        '<div class="pk">Total Paid</div>'
        f'<div class="pv">₱{total_paid:,.2f}</div>'
        f'<div class="pn">{len(paid_orders)} paid order(s)</div></div>'
        '<div class="pay-card" '
        'style="background: linear-gradient(135deg, #B94F06, #D9690F);">'
        '<div class="pk">Unpaid Orders</div>'
        f'<div class="pv">{len(unpaid_orders)}</div>'
        '<div class="pn">Waiting for payment</div></div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="pay-howto">Payments are made at the shop after staff '
        'weighs your laundry and confirms the final price.</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """<style>
[class*="st-key-paytab_"] button {
    height: 52px !important;
    border-radius: 12px !important;
    border: 2px solid #10132F !important;
    background: #FFFFFF !important;
    box-shadow: 0 2px 6px rgba(16, 19, 47, 0.10) !important;
    transition: all 0.18s ease !important;
}
[class*="st-key-paytab_"] button p {
    color: #10132F !important;
    font-size: 17px !important;
    font-weight: 800 !important;
}
[class*="st-key-paytab_"] button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 14px rgba(16, 19, 47, 0.22) !important;
}
[class*="st-key-paytab_"] button[kind="primary"] {
    background: #10132F !important;
}
[class*="st-key-paytab_"] button[kind="primary"] p {
    color: #FFFFFF !important;
}
</style>""",
        unsafe_allow_html=True
    )

    if st.session_state.get("payment_view") not in ("unpaid", "paid"):
        st.session_state["payment_view"] = "unpaid"

    def pick_view(view):
        st.session_state["payment_view"] = view

    unpaid_col, paid_col = st.columns(2, gap="small")

    for column, view, label in (
        (unpaid_col, "unpaid", f"Unpaid ({len(unpaid_orders)})"),
        (paid_col, "paid", f"Paid ({len(paid_orders)})"),
    ):
        with column:
            with st.container(key=f"paytab_{view}"):
                st.button(
                    label,
                    key=f"paytab_btn_{view}",
                    on_click=pick_view,
                    args=(view,),
                    use_container_width=True,
                    type=(
                        "primary"
                        if st.session_state["payment_view"] == view
                        else "secondary"
                    )
                )

    if st.session_state["payment_view"] == "unpaid":

        if unpaid_orders:
            st.markdown(
                "".join(payment_row_html(o) for o in unpaid_orders),
                unsafe_allow_html=True
            )
        else:
            st.success("You have no unpaid orders.")

    else:

        if paid_orders:
            st.markdown(
                "".join(payment_row_html(o) for o in paid_orders),
                unsafe_allow_html=True
            )
        else:
            st.info("No completed payments yet.")


def render(page="Active Orders"):

    load_order_css()

    orders = customer_auth.my_orders()

    if page == "Active Orders":

        active_orders = [
            order for order in orders
            if order[10] not in ["Claimed", "Cancelled"]
        ]

        st.title("Active Orders")

        st.markdown(
            '<div class="pg-sub">'
            '<div>Track the progress of your laundry orders.</div>'
            f'<div class="pg-count">{len(active_orders)} active</div>'
            '</div>',
            unsafe_allow_html=True
        )

        if not active_orders:
            st.info("There are no active orders at the moment.")
            return

        for order in active_orders:
            render_order_card(order, show_actions=True)

    elif page == "Payment":

        render_payment_page(orders)


    elif page == "Today's Order":

        today = date.today()
        today_string = today.strftime("%Y-%m-%d")

        walkin_labels = walkin_store.labels()

        todays_orders = customer_auth.todays_queue()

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

            order_reference = walkin_labels.get(
                order_id, f"IWYWH-{int(order_id):04d}"
            )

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
                            {service_name} · {estimated_kg:.1f} kg ·
                            {html.escape(str(order[10]))}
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