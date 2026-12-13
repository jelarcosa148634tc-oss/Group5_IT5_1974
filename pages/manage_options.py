import sqlite3
import streamlit as st
import options_store as store
import ui_kit as ui

CATEGORY_META = {
    store.DETERGENT: {
        "title": "Washing Preferences",
        "singular": "Washing Preference",
        "subtitle": "Manage detergent and washing options customers can select for their laundry.",
        "has_price": True,
        "price_label": "Extra Fee (₱) — 0 if Included",
        "placeholder_name": "e.g., Antibacterial Detergent",
        "placeholder_desc": "e.g., Deep-cleansing formula for heavily soiled items",
    },
    store.ADDON: {
        "title": "Additional Services",
        "singular": "Additional Service",
        "subtitle": "Configure optional add-on services and their corresponding fees.",
        "has_price": True,
        "price_label": "Add-on Fee (₱)",
        "placeholder_name": "e.g., Express Same-Day Rush",
        "placeholder_desc": "e.g., Priority washing and drying within 4 hours",
    },
    store.PAYMENT: {
        "title": "Payment Preferences",
        "singular": "Payment Method",
        "subtitle": "Enable or disable payment options accepted at the shop.",
        "has_price": False,
        "price_label": "Transaction Fee (₱)",
        "placeholder_name": "e.g., Maya / QRPh",
        "placeholder_desc": "e.g., Scan QR code via Maya or banking app at pickup",
    },
}


def render_options(category=store.DETERGENT):
    meta = CATEGORY_META.get(category, CATEGORY_META[store.DETERGENT])
    items = store.get_options(category)

    flash = st.session_state.pop(f"opt_flash_{category}", None)
    if flash:
        st.success(flash)

    total_count = len(items)
    active_count = sum(1 for i in items if i["active"])
    inactive_count = total_count - active_count

    ui.stat_cards([
        {
            "title": f"Total {meta['title']}",
            "value": total_count,
            "note": f"Configured {meta['title'].lower()}",
            "icon": "dashboard.png",
            "start": "#10132F",
            "end": "#1B2A5E",
        },
        {
            "title": "Active Options",
            "value": active_count,
            "note": "Visible and selectable by customers",
            "icon": "green_clean_clothes.png",
            "start": "#187A41",
            "end": "#2A9D5C",
        },
        {
            "title": "Inactive Options",
            "value": inactive_count,
            "note": "Disabled from customer selection",
            "icon": "red_clipboard.png",
            "start": "#B94F06",
            "end": "#D9690F",
        },
    ])

    with st.expander(f"Add New {meta['singular']}", expanded=False):
        with st.form(f"add_opt_form_{category}", clear_on_submit=True):
            if meta["has_price"]:
                c1, c2 = st.columns([2, 1])
                with c1:
                    opt_name = st.text_input(
                        f"{meta['singular']} Name *",
                        placeholder=meta["placeholder_name"],
                    )
                with c2:
                    opt_price = st.number_input(
                        meta["price_label"],
                        min_value=0.0,
                        value=0.0,
                        step=5.0,
                    )
            else:
                opt_name = st.text_input(
                    f"{meta['singular']} Name *",
                    placeholder=meta["placeholder_name"],
                )
                opt_price = 0.0

            opt_desc = st.text_input(
                "Short Description",
                placeholder=meta["placeholder_desc"],
            )

            submitted = st.form_submit_button(
                f"Add {meta['singular']}",
                type="primary",
                use_container_width=True,
            )

            if submitted:
                if not opt_name.strip():
                    st.error(f"Please enter a {meta['singular'].lower()} name.")
                else:
                    try:
                        store.add_option(category, opt_name, opt_desc, opt_price)
                        st.session_state[f"opt_flash_{category}"] = (
                            f"New {meta['singular'].lower()} '{opt_name.strip()}' added!"
                        )
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("An option with that name already exists in this section.")

    ui.section_title(meta["title"], total_count)

    if not items:
        st.info(f"No {meta['title'].lower()} configured yet.")
        return

    if active_count == 0:
        st.markdown(
            ui.callout(
                f"All {meta['title'].lower()} are currently inactive. Activate at least one option so customers can choose.",
                "warn",
            ),
            unsafe_allow_html=True,
        )

    columns = st.columns(2, gap="large")

    for index, item in enumerate(items):
        opt_id = item["id"]
        name = item["name"]
        desc = item["description"]
        price = item["price"]
        active = item["active"]

        if meta["has_price"]:
            price_txt = ui.peso(price) if price > 0 else "Included"
        else:
            price_txt = "Accepted" if active else "Disabled"

        status_badge = (
            ui.badge("Active", "#DCF5E6", "#14633B")
            if active
            else ui.badge("Inactive", "#FEF3C7", "#92400E")
        )

        with columns[index % 2]:
            with st.container(key=f"kc_opt_{opt_id}"):
                st.markdown(
                    '<div class="k-top"><div>'
                    f'<div class="k-ref">{ui.esc(name)}</div>'
                    f'<div class="k-date">{ui.esc(desc or "No description provided")}</div>'
                    '</div><div class="k-side">'
                    f'<div class="k-amount">{price_txt}</div>'
                    f'{status_badge}</div></div>',
                    unsafe_allow_html=True,
                )

                with st.expander(f"Edit {meta['singular']}"):
                    with st.form(f"edit_opt_{opt_id}"):
                        if meta["has_price"]:
                            ec1, ec2 = st.columns([2, 1])
                            with ec1:
                                new_name = st.text_input("Name", value=name)
                            with ec2:
                                new_price = st.number_input(
                                    meta["price_label"],
                                    min_value=0.0,
                                    value=float(price),
                                    step=5.0,
                                )
                        else:
                            new_name = st.text_input("Name", value=name)
                            new_price = 0.0

                        new_desc = st.text_input("Description", value=desc)

                        if st.form_submit_button("Save Changes", type="primary", use_container_width=True):
                            if not new_name.strip():
                                st.error("Name cannot be empty.")
                            else:
                                try:
                                    store.update_option(opt_id, new_name, new_desc, new_price)
                                    st.session_state[f"opt_flash_{category}"] = f"'{new_name.strip()}' updated!"
                                    st.rerun()
                                except sqlite3.IntegrityError:
                                    st.error("Another option already uses that name.")

                if active:
                    if st.button(
                        "Deactivate",
                        key=f"deactivate_opt_{opt_id}",
                        use_container_width=True,
                    ):
                        store.set_option_active(opt_id, False)
                        st.session_state[f"opt_flash_{category}"] = f"{name} was deactivated."
                        st.rerun()
                else:
                    if st.button(
                        "Activate",
                        key=f"activate_opt_{opt_id}",
                        type="primary",
                        use_container_width=True,
                    ):
                        store.set_option_active(opt_id, True)
                        st.session_state[f"opt_flash_{category}"] = f"{name} is active again."
                        st.rerun()