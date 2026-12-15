import json
import time

import streamlit as st

from database import get_orders, get_all_services, receive_laundry
import ui_kit as ui
import confirm_remove
import options_store as store
import walkin_store
from database import connect


HANGER = "Hanger Service"


def save_addons(order_id, addons):
    """Save the add-ons the customer finally wants (after the staff edit)."""

    total = sum(
        float(a.get("price", 0)) * int(a.get("quantity", 1)) for a in addons
    )

    with connect() as conn:
        conn.execute("""
            UPDATE orders
            SET add_ons = ?, add_ons_total = ?
            WHERE id = ?
        """, (json.dumps(addons), total, order_id))
        conn.commit()


def save_changes(order_id, service, detergent, addons, service_changed,
                 detergent_changed, addons_changed):
    """Apply what the staff changed at the counter (service / detergent /
    add-ons). Weight and amount are saved by receive_laundry()."""

    if service_changed:
        with connect() as conn:
            conn.execute("""
                UPDATE orders SET service_id = ?, service_name = ?
                WHERE id = ?
            """, (service[0], service[1], order_id))
            conn.commit()

    if detergent_changed:
        with connect() as conn:
            conn.execute("""
                UPDATE orders SET detergent_preference = ? WHERE id = ?
            """, (detergent, order_id))
            conn.commit()

    if addons_changed:
        save_addons(order_id, addons)


def addon_label(name, store_price):
    price = store_price.get(name)
    return f"{name} · ₱{price:,.2f}" if price is not None else name


@st.dialog("Confirm changes?")
def confirm_changes_dialog(payload):

    confirm_remove.load_css()
    st.markdown(
        """<style>
div[class*="st-key-rc_yes"] button[kind] {
    height: 50px !important; border-radius: 12px !important;
    background: #238B57 !important; border: none !important;
}
div[class*="st-key-rc_yes"] button[kind] p {
    color: #FFFFFF !important; font-weight: 800 !important;
    font-size: 16px !important;
}
div[class*="st-key-rc_yes"] button[kind]:hover { background: #176B4A !important; }
</style>""",
        unsafe_allow_html=True
    )

    st.markdown(
        '<div style="color:#10132F;font-size:17px;font-weight:700;">'
        'The customer changed their order at the shop. Are you sure you '
        'want to confirm these changes?</div>',
        unsafe_allow_html=True
    )

    lines = "".join(
        f'<div style="padding:4px 0;">• {ui.esc(line)}</div>'
        for line in payload["changes"]
    )

    st.markdown(
        '<div style="background:#FFF6DD;border:1px solid #F2DCA0;'
        'border-radius:12px;padding:14px 18px;color:#5F3B06;'
        f'font-size:16px;font-weight:600;margin:10px 0;">{lines}</div>'
        '<div style="color:#10132F;font-size:18px;font-weight:800;">'
        f'New final charge: {ui.peso(payload["final_amount"])}</div>',
        unsafe_allow_html=True
    )

    back_col, yes_col = st.columns(2)

    with back_col:
        with st.container(key="rm_cancel_box"):
            if st.button("Back", key="rc_back_btn", use_container_width=True):
                st.rerun()

    with yes_col:
        with st.container(key="rc_yes_box"):
            if st.button("Yes, confirm", key="rc_yes_btn",
                         use_container_width=True):
                finish_receive(payload)


def finish_receive(payload):

    receive_laundry(
        payload["order_id"], payload["actual_weight"], payload["final_amount"]
    )

    save_changes(
        payload["order_id"], payload["service"], payload["detergent"],
        payload["addons"], payload["service_changed"],
        payload["detergent_changed"], payload["addons_changed"]
    )

    st.session_state["receive_flash"] = (
        f"Order {ui.ref(payload['order_id'])} "
        "has been marked as Laundry Received!"
    )

    st.rerun()


def normalize(addons):
    return [
        (str(a.get("name")), float(a.get("price", 0)), int(a.get("quantity", 1)))
        for a in addons
    ]


MODE_CSS = """<style>
[class*="st-key-rmode_"] button {
    height: 54px !important; border-radius: 12px !important;
    border: 2px solid #176B4A !important; background: #FFFFFF !important;
    box-shadow: 0 2px 6px rgba(23, 107, 74, 0.12) !important;
    transition: all 0.18s ease !important;
}
[class*="st-key-rmode_"] button p {
    color: #176B4A !important; font-size: 17px !important;
    font-weight: 800 !important;
}
[class*="st-key-rmode_"] button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 14px rgba(23, 107, 74, 0.25) !important;
}
[class*="st-key-rmode_"] button[kind="primary"] {
    background: #176B4A !important;
}
[class*="st-key-rmode_"] button[kind="primary"] p { color: #FFFFFF !important; }
</style>"""


def render_mode_buttons():
    """Two big buttons: Online Orders / Walk-In Order."""

    st.markdown(MODE_CSS, unsafe_allow_html=True)

    if st.session_state.get("recv_mode") not in ("online", "walkin"):
        st.session_state["recv_mode"] = "online"

    def pick(mode):
        st.session_state["recv_mode"] = mode

    online_col, walkin_col = st.columns(2, gap="small")

    for column, mode, label in (
        (online_col, "online", "Online Orders"),
        (walkin_col, "walkin", "New Walk-In Order"),
    ):
        with column:
            with st.container(key=f"rmode_{mode}"):
                st.button(
                    label, key=f"rmode_btn_{mode}", on_click=pick,
                    args=(mode,), use_container_width=True,
                    type=("primary"
                          if st.session_state["recv_mode"] == mode
                          else "secondary")
                )

    return st.session_state["recv_mode"]


def tidy(text):
    """Remove extra spaces; fix ALL CAPS / all lower-case typing."""

    text = " ".join(str(text).split())

    if text and (text.islower() or text.isupper()):
        text = text.title()

    return text


def full_name(first, last):
    """Saved as 'Lastname, Firstname' (like the online orders)."""

    first, last = tidy(first), tidy(last)

    if first and last:
        return f"{last}, {first}"

    return last or first


def render_walkin():
    """Staff fills in a walk-in customer's order and weighs it right away."""

    if st.session_state.pop("wi_reset", False):
        for key in [k for k in st.session_state.keys()
                    if str(k).startswith("wi_")]:
            del st.session_state[key]

    services = [sv for sv in get_all_services() if sv[4]]
    payment_names = [
        o["name"] for o in store.get_options(store.PAYMENT, only_active=True)
    ] or ["Cash"]
    detergent_names = [
        o["name"] for o in store.get_options(store.DETERGENT, only_active=True)
    ] or ["Standard"]
    addon_options = store.get_options(store.ADDON, only_active=True)
    addon_price = {o["name"]: o["price"] for o in addon_options}

    if not services:
        st.warning("No laundry service is available. Activate one first.")
        return

    next_label = walkin_store.label_for(walkin_store.todays_count() + 1)

    left_col, right_col = st.columns([1.5, 1], gap="large")

    with left_col:

        with st.container(key="kc_walkin_form"):

            ui.section_title("Walk-In Customer")
            st.markdown(
                f'<div style="color:#10132F;font-size:16px;font-weight:700;'
                f'margin-bottom:8px;">This order will be numbered '
                f'<b>{next_label}</b> (the number restarts every day at '
                f'12:00 AM).</div>',
                unsafe_allow_html=True
            )

            first_col, last_col = st.columns(2)

            with first_col:
                first_name = st.text_input("First Name", key="wi_first_name")

            with last_col:
                last_name = st.text_input("Last Name", key="wi_last_name")

            name = full_name(first_name, last_name)
            contact = st.text_input("Contact Number (optional)", key="wi_contact")
            location = st.text_input("Location (optional)", key="wi_location")

            service = st.selectbox(
                "Laundry Service",
                services,
                format_func=lambda sv: f"{sv[1]} · ₱{float(sv[3]):,.2f} / kg",
                key="wi_service"
            )

            detergent = st.selectbox(
                "Detergent Preference", detergent_names, key="wi_detergent"
            )

            separate = st.checkbox(
                "Separate whites and colored clothes", key="wi_separate"
            )

            chosen = st.multiselect(
                "Add-ons",
                list(addon_price.keys()),
                format_func=lambda n: addon_label(n, addon_price),
                key="wi_addons"
            )

            addons = []

            for addon_name in chosen:

                if addon_name == HANGER:

                    mode = st.radio(
                        "Hanger Service Option",
                        ["Per Piece (+₱5 each)", "Per Load (+₱30)"],
                        key="wi_hanger_mode"
                    )

                    if mode.startswith("Per Piece"):
                        qty = st.number_input(
                            "Number of Clothes", min_value=1, max_value=100,
                            value=1, step=1, key="wi_hanger_qty"
                        )
                        addons.append(
                            {"name": HANGER, "price": 5.0, "quantity": int(qty)}
                        )
                    else:
                        addons.append(
                            {"name": HANGER, "price": 30.0, "quantity": 1}
                        )

                else:
                    addons.append({
                        "name": addon_name,
                        "price": float(addon_price.get(addon_name, 0)),
                        "quantity": 1
                    })

            notes = st.text_area("Special Instructions (optional)", key="wi_notes")

            payment_pref = st.selectbox(
                "Payment Preference", payment_names, key="wi_payment"
            )

    with right_col:

        with st.container(key="kc_sticky"):

            ui.section_title("Weigh Laundry")

            weight = st.number_input(
                "Actual Laundry Weight (kg)", min_value=0.0, max_value=100.0,
                value=0.0, step=0.1, key="wi_weight"
            )

            service_amount = weight * float(service[3])
            addons_amount = sum(
                a["price"] * a["quantity"] for a in addons
            )
            final_amount = service_amount + addons_amount

            st.markdown(
                ui.receipt([
                    (
                        f"Laundry ({weight:.1f} kg × ₱{float(service[3]):.2f})",
                        ui.peso(service_amount)
                    ),
                    (f"Add-ons ({len(addons)})", ui.peso(addons_amount)),
                ])
                + ui.money_box(
                    "Final Laundry Charge", ui.peso(final_amount),
                    "Laundry charge + add-ons"
                ),
                unsafe_allow_html=True
            )

            if st.button("Save Walk-In Order", type="primary",
                         use_container_width=True, key="wi_save"):

                signature = (
                    name, contact.strip(), service[0], round(weight, 2),
                    tuple((a["name"], a["quantity"]) for a in addons),
                    payment_pref
                )
                last = st.session_state.get("walkin_last_save")

                if not first_name.strip() or not last_name.strip():
                    confirm_remove.show_notice(
                        "Please enter the customer's first name and last name."
                    )

                elif (last and last[0] == signature
                        and time.time() - last[1] < 60):
                    pass

                elif weight <= 0:
                    confirm_remove.show_notice(
                        "Please enter the laundry weight (more than 0 kg)."
                    )

                else:
                    st.session_state["walkin_last_save"] = (signature, time.time())

                    order_id, label = walkin_store.create_walkin_order(
                        name.strip(), contact.strip(), service, weight,
                        final_amount, notes.strip(), separate, detergent,
                        payment_pref, location.strip(), addons
                    )

                    st.session_state["walkin_flash"] = (
                        f"Walk-in order {label} was saved for {name}."
                    )
                    st.session_state["wi_reset"] = True
                    st.rerun()


def render():

    ui.load_ui_css("staff")

    ui.page_header(
        "Receive Customer Laundry",
        "Verify the online order, weigh the laundry, and confirm the final charge."
    )

    received_flash = st.session_state.pop("receive_flash", None)

    if received_flash:
        confirm_remove.show_success(
            received_flash,
            "The customer can now proceed with payment at the shop."
        )

    walkin_flash = st.session_state.pop("walkin_flash", None)

    if walkin_flash:
        confirm_remove.show_success(
            walkin_flash,
            "The order is now Laundry Received. The customer can pay at "
            "Payments."
        )

    if render_mode_buttons() == "walkin":
        render_walkin()
        return

    orders = get_orders()

    pending_orders = [
        order for order in orders
        if order[10] == "Online Order Submitted"
    ]

    if not pending_orders:
        st.info("There are no online orders waiting for laundry drop-off.")
        return

    left_col, right_col = st.columns([1.5, 1], gap="large")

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

        order_id_key = selected_order[0]

        with st.container(key="kc_info"):

            ui.section_title("Order Information")
            info_slot = st.container()

        with st.container(key="kc_addons_edit"):

            ui.section_title("Adjust Order")
            st.markdown(
                '<div style="color:#10132F;font-size:15px;font-weight:600;'
                'margin-bottom:8px;">If the customer changed their mind at '
                'the shop, change the service, detergent or add-ons here. '
                'The final charge and the reports follow what you save.</div>',
                unsafe_allow_html=True
            )

            all_services = get_all_services()
            current_service = next(
                (sv for sv in all_services if sv[0] == selected_order[3]),
                None
            )
            service_choices = [sv for sv in all_services if sv[4]]

            if current_service and current_service not in service_choices:
                service_choices.insert(0, current_service)

            if not service_choices:
                st.error("No laundry service is available.")
                return

            default_service = (
                service_choices.index(current_service)
                if current_service in service_choices else 0
            )

            chosen_service = st.selectbox(
                "Laundry Service",
                service_choices,
                index=default_service,
                format_func=lambda sv: f"{sv[1]} · ₱{float(sv[3]):,.2f} / kg",
                key=f"recv_service_{order_id_key}"
            )

            current_detergent = (
                selected_order[13]
                if len(selected_order) > 13 and selected_order[13]
                else "Standard"
            )
            detergent_choices = [
                o["name"]
                for o in store.get_options(store.DETERGENT, only_active=True)
            ]

            if current_detergent not in detergent_choices:
                detergent_choices.insert(0, current_detergent)

            chosen_detergent = st.selectbox(
                "Detergent Preference",
                detergent_choices,
                index=detergent_choices.index(current_detergent),
                key=f"recv_detergent_{order_id_key}"
            )

            current_addons = ui.get_addons(selected_order)
            current_by_name = {str(a.get("name")): a for a in current_addons}

            store_options = store.get_options(store.ADDON, only_active=True)
            store_price = {o["name"]: o["price"] for o in store_options}

            for name, addon in current_by_name.items():
                store_price.setdefault(name, float(addon.get("price", 0)))

            names = list(current_by_name.keys())
            for option in store_options:
                if option["name"] not in names:
                    names.append(option["name"])

            chosen = st.multiselect(
                "Add-ons for this order",
                names,
                default=list(current_by_name.keys()),
                format_func=lambda n: addon_label(n, store_price),
                key=f"recv_addons_{order_id_key}"
            )

            edited_addons = []

            for name in chosen:

                if name == HANGER:

                    old = current_by_name.get(HANGER, {})
                    old_per_piece = float(old.get("price", 5)) == 5.0
                    old_qty = int(old.get("quantity", 1)) if old_per_piece else 1

                    hanger_mode = st.radio(
                        "Hanger Service Option",
                        ["Per Piece (+₱5 each)", "Per Load (+₱30)"],
                        index=0 if (old_per_piece or not old) else 1,
                        key=f"recv_hanger_mode_{order_id_key}"
                    )

                    if hanger_mode.startswith("Per Piece"):
                        qty = st.number_input(
                            "Number of Clothes",
                            min_value=1, max_value=100,
                            value=max(1, old_qty), step=1,
                            key=f"recv_hanger_qty_{order_id_key}"
                        )
                        edited_addons.append(
                            {"name": HANGER, "price": 5.0, "quantity": int(qty)}
                        )
                    else:
                        edited_addons.append(
                            {"name": HANGER, "price": 30.0, "quantity": 1}
                        )

                elif name in current_by_name:
                    edited_addons.append(current_by_name[name])

                else:
                    edited_addons.append({
                        "name": name,
                        "price": float(store_price.get(name, 0)),
                        "quantity": 1
                    })

            old_names = set(current_by_name.keys())
            new_names = {a["name"] for a in edited_addons}
            added = sorted(new_names - old_names)
            removed = sorted(old_names - new_names)

            addons_changed = (
                normalize(edited_addons) != normalize(current_addons)
            )
            service_changed = (
                current_service is None
                or chosen_service[0] != current_service[0]
            )
            detergent_changed = chosen_detergent != current_detergent

            changes = []

            if service_changed:
                changes.append(
                    f"Service: {selected_order[4]} → {chosen_service[1]}"
                )
            if detergent_changed:
                changes.append(
                    f"Detergent: {current_detergent} → {chosen_detergent}"
                )
            if added:
                changes.append("Added add-ons: " + ", ".join(added))
            if removed:
                changes.append("Removed add-ons: " + ", ".join(removed))
            if addons_changed and not added and not removed:
                changes.append("Add-on quantity / price updated")

            if changes:
                st.markdown(
                    ui.callout(" · ".join(changes), "warn"),
                    unsafe_allow_html=True
                )

        updated_order = list(selected_order)
        if len(updated_order) > 16:
            updated_order[16] = json.dumps(edited_addons)

        location = selected_order[15] if len(selected_order) > 15 else ""
        preferred_payment = (
            selected_order[14] if len(selected_order) > 14 else None
        )
        separate = (
            "Yes" if len(selected_order) > 12 and selected_order[12] else "No"
        )

        def mark(text, changed):
            return ui.esc(text) + (" (changed)" if changed else "")

        with info_slot:

            info = ui.tiles([
                ("Order Reference", ui.ref(selected_order[0])),
                ("Customer Name", ui.esc(selected_order[1])),
                ("Contact", ui.esc(selected_order[2] or "Not provided")),
                ("Location", ui.esc(location or "Not provided")),
                ("Laundry Service",
                 mark(chosen_service[1], service_changed)),
                ("Estimated Weight", f"{float(selected_order[5]):.1f} kg"),
                ("Detergent", mark(chosen_detergent, detergent_changed)),
                ("Separate Whites / Colors", separate),
                ("Preferred Payment",
                 ui.esc(preferred_payment or "Not specified")),
            ])

            info += ui.addon_chips(
                updated_order,
                "Selected Add-ons (updated)" if addons_changed
                else "Selected Add-ons"
            )

            if selected_order[8]:
                info += ui.note_block(
                    "Special Instructions", selected_order[8]
                )

            st.markdown(info, unsafe_allow_html=True)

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

            service_price = float(chosen_service[3])
            service_amount = actual_weight * service_price
            add_ons_amount = sum(
                float(a.get("price", 0)) * int(a.get("quantity", 1))
                for a in edited_addons
            )
            add_ons_count = len(edited_addons)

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

                payload = {
                    "order_id": selected_order[0],
                    "actual_weight": actual_weight,
                    "final_amount": final_amount,
                    "service": chosen_service,
                    "detergent": chosen_detergent,
                    "addons": edited_addons,
                    "service_changed": service_changed,
                    "detergent_changed": detergent_changed,
                    "addons_changed": addons_changed,
                    "changes": changes,
                }

                if changes:
                    confirm_changes_dialog(payload)

                else:
                    finish_receive(payload)