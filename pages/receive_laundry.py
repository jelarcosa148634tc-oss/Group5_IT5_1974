import json

import streamlit as st

from database import get_orders, get_all_services, receive_laundry
import ui_kit as ui
import confirm_remove
import options_store as store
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


def normalize(addons):
    return [
        (str(a.get("name")), float(a.get("price", 0)), int(a.get("quantity", 1)))
        for a in addons
    ]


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

        with st.container(key="kc_info"):

            ui.section_title("Order Information")

            location = (
                selected_order[15] if len(selected_order) > 15 else ""
            )
            detergent = (
                selected_order[13] if len(selected_order) > 13 else None
            )
            preferred_payment = (
                selected_order[14] if len(selected_order) > 14 else None
            )
            separate = (
                "Yes" if len(selected_order) > 12 and selected_order[12]
                else "No"
            )

            info = ui.tiles([
                ("Order Reference", ui.ref(selected_order[0])),
                ("Customer Name", ui.esc(selected_order[1])),
                ("Contact", ui.esc(selected_order[2] or "Not provided")),
                ("Location", ui.esc(location or "Not provided")),
                ("Laundry Service", ui.esc(selected_order[4])),
                ("Estimated Weight", f"{float(selected_order[5]):.1f} kg"),
                ("Detergent", ui.esc(detergent or "Standard")),
                ("Separate Whites / Colors", separate),
                ("Preferred Payment", ui.esc(preferred_payment or "Not specified")),
            ])

            info += ui.addon_chips(selected_order)

            if selected_order[8]:
                info += ui.note_block(
                    "Special Instructions", selected_order[8]
                )

            st.markdown(info, unsafe_allow_html=True)

        with st.container(key="kc_addons_edit"):

            ui.section_title("Adjust Add-ons")
            st.markdown(
                '<div style="color:#10132F;font-size:15px;font-weight:600;'
                'margin-bottom:8px;">If the customer changed their mind at '
                'the shop, add or remove add-ons here. The final charge and '
                'the reports follow what you save.</div>',
                unsafe_allow_html=True
            )

            order_id_key = selected_order[0]
            current_addons = ui.get_addons(selected_order)
            current_by_name = {str(a.get("name")): a for a in current_addons}

            store_options = store.get_options(store.ADDON, only_active=True)
            store_price = {o["name"]: o["price"] for o in store_options}

            names = list(current_by_name.keys())
            for option in store_options:
                if option["name"] not in names:
                    names.append(option["name"])

            chosen = st.multiselect(
                "Add-ons for this order",
                names,
                default=list(current_by_name.keys()),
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

            if addons_changed:
                parts = []
                if added:
                    parts.append("Added: " + ", ".join(added))
                if removed:
                    parts.append("Removed: " + ", ".join(removed))
                st.markdown(
                    ui.callout(
                        " · ".join(parts) if parts
                        else "Add-on quantity / price updated.",
                        "warn"
                    ),
                    unsafe_allow_html=True
                )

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

            service_price = next(
                (
                    service[3]
                    for service in get_all_services()
                    if service[0] == selected_order[3]
                ),
                None
            )

            if service_price is None:
                st.error("The original service is no longer available.")
                return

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

                receive_laundry(
                    selected_order[0],
                    actual_weight,
                    final_amount
                )

                if addons_changed:
                    save_addons(selected_order[0], edited_addons)

                st.session_state["receive_flash"] = (
                    f"Order {ui.ref(selected_order[0])} "
                    "has been marked as Laundry Received!"
                )

                st.rerun()