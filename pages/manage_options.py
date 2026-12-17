import streamlit as st

import ui_kit as ui
import options_store as store
import confirm_remove

TEXT = {
    store.DETERGENT: {
        "title": "Washing Preferences",
        "sub": "Detergent choices customers can pick when placing an order.",
        "singular": "Washing Preference",
        "key": "wp",
    },
    store.ADDON: {
        "title": "Additional Services",
        "sub": "Extras customers can add to their order (flat price each).",
        "singular": "Additional Service",
        "key": "as",
    },
    store.PAYMENT: {
        "title": "Payment Preferences",
        "sub": "Ways customers can choose to pay at the shop.",
        "singular": "Payment Method",
        "key": "pm",
    },
}


def render_options(kind):
    """One tab: add form + list of existing options with Activate/Deactivate."""

    info = TEXT[kind]
    k = info["key"]
    is_addon = kind == store.ADDON
    options = store.get_options(kind)
    active_count = sum(1 for o in options if o["active"])

    flash = st.session_state.pop(f"opt_flash_{k}", None)
    if flash:
        confirm_remove.show_success(flash)

    st.markdown(
        """<style>
.opt-hint {
    color: #10132F; font-size: 16px; font-weight: 700;
    margin: 4px 0 14px 0;
}
div[class*="st-key-kc_opt_"] .k-ref {
    color: #10132F !important; font-size: 22px !important;
    font-weight: 800 !important;
}
div[class*="st-key-kc_opt_"] .k-date {
    color: #1F2937 !important; font-size: 16px !important;
    font-weight: 600 !important;
}
div[class*="st-key-kc_opt_"] .k-amount {
    color: #10132F !important; font-weight: 800 !important;
}
div[class*="st-key-kc_opt_"] [data-testid="stExpander"] summary p {
    color: #10132F !important; font-size: 16px !important;
    font-weight: 700 !important;
}
</style>""",
        unsafe_allow_html=True
    )

    st.markdown(f'<div class="k-sub"><div>{ui.esc(info["sub"])}</div></div>',
                unsafe_allow_html=True)

    with st.container(key=f"kc_add_opt_{k}"):

        ui.section_title(f"Add {info['singular']}")

        with st.form(f"add_opt_form_{k}", clear_on_submit=True):

            name = st.text_input("Name")

            if is_addon:
                price = st.number_input(
                    "Price (₱)", min_value=0.0, value=20.0, step=5.0
                )
                existing_groups = []
                for o in options:
                    if o["group"] and o["group"] not in existing_groups:
                        existing_groups.append(o["group"])
                group = st.selectbox(
                    "Group", existing_groups + ["+ New group"]
                ) if existing_groups else ""
                new_group = st.text_input(
                    "New group name (only if you chose '+ New group')"
                )
                if group == "+ New group" or not group:
                    group = new_group
                description = ""
            else:
                price, group = 0.0, ""
                description = st.text_input("Short description (optional)")

            submitted = st.form_submit_button(
                f"Add {info['singular']}", type="primary",
                use_container_width=True
            )

        if submitted:

            if not name.strip():
                st.error("Please enter a name.")

            elif any(o["name"].lower() == name.strip().lower() for o in options):
                st.error("That name already exists.")

            elif is_addon and not group.strip():
                st.error("Please choose or type a group name.")

            else:
                store.add_option(kind, name, description, group, price)
                st.session_state[f"opt_flash_{k}"] = f"{name.strip()} added!"
                st.rerun()

    ui.section_title(f"Existing {info['title']}", len(options))

    if active_count == 0 and options:
        if kind == store.ADDON:
            st.markdown(ui.callout(
                "All additional services are inactive. Customers will see "
                "them blurred and cannot add any.", "warn"),
                unsafe_allow_html=True)
    else:
        st.markdown(ui.callout(
            "Inactive items stay visible to customers, but are blurred "
            "and cannot be selected. Old orders are not affected.", "info"),
            unsafe_allow_html=True)

    if kind != store.ADDON:
        st.markdown(
            '<div class="opt-hint">At least one option must stay active so '
            'customers can still place orders.</div>',
            unsafe_allow_html=True
        )

    columns = st.columns(2, gap="large")

    if is_addon:
        options = sorted(
            options, key=lambda o: (o["group"] or "zzz").lower()
        )

    last_group = object()
    position = 0

    for opt in options:

        oid = opt["id"]

        if is_addon and (opt["group"] or "") != last_group:
            last_group = opt["group"] or ""
            group_total = sum(
                1 for o in options if (o["group"] or "") == last_group
            )
            st.markdown(
                '<div style="margin:22px 0 8px 0;padding:8px 14px;'
                'background:#10132F;border-radius:10px;color:#FFFFFF;'
                'font-size:17px;font-weight:800;display:flex;'
                'justify-content:space-between;align-items:center;">'
                f'<span>{ui.esc(last_group or "No group")}</span>'
                f'<span style="font-size:14px;opacity:.85;">'
                f'{group_total} item(s)</span></div>',
                unsafe_allow_html=True
            )
            columns = st.columns(2, gap="large")
            position = 0

        index = position
        position += 1

        with columns[index % 2]:

            with st.container(key=f"kc_opt_{k}_{oid}"):

                status = (
                    ui.badge("Active", "#DCF5E6", "#14633B")
                    if opt["active"]
                    else ui.badge("Inactive", "#FEF3C7", "#92400E")
                )

                if is_addon:
                    side = ui.peso(opt["price"]) if opt["code"] != "hanger" \
                        else "From " + ui.peso(opt["price"])
                    sub = opt["group"] or "No group"
                else:
                    side = ""
                    sub = opt["description"] or "No description"

                st.markdown(
                    '<div class="k-top"><div>'
                    f'<div class="k-ref">{ui.esc(opt["name"])}</div>'
                    f'<div class="k-date">{ui.esc(sub)}</div>'
                    '</div><div class="k-side">'
                    f'<div class="k-amount">{side}</div>{status}</div></div>',
                    unsafe_allow_html=True
                )

                with st.expander("Edit"):

                    with st.form(f"edit_opt_{k}_{oid}"):

                        new_name = st.text_input("Name", value=opt["name"])

                        if is_addon:
                            locked = opt["code"] == "hanger"
                            new_price = st.number_input(
                                "Price (₱)", min_value=0.0,
                                value=opt["price"], step=5.0,
                                disabled=locked,
                                help="Hanger Service has per-piece / per-load "
                                     "pricing set in the order form."
                                     if locked else None
                            )
                            new_group = st.text_input("Group", value=opt["group"])
                            new_desc = ""
                        else:
                            new_price, new_group = 0.0, ""
                            new_desc = st.text_input(
                                "Short description", value=opt["description"]
                            )

                        save = st.form_submit_button("Save Changes")

                    if save:

                        if not new_name.strip():
                            st.error("Name cannot be empty.")

                        elif any(
                            o["id"] != oid
                            and o["name"].lower() == new_name.strip().lower()
                            for o in options
                        ):
                            st.error("Another item already uses that name.")

                        else:
                            store.update_option(
                                oid, new_name, new_desc,
                                new_group if is_addon else "",
                                new_price if is_addon else 0.0
                            )
                            st.session_state[f"opt_flash_{k}"] = "Saved!"
                            st.rerun()

                action_col, remove_col = st.columns([3, 1])

                with action_col:

                    if opt["active"]:

                        if st.button(
                            "Deactivate", key=f"deactivate_opt_{k}_{oid}",
                            use_container_width=True
                        ):
                            if kind != store.ADDON and active_count <= 1:
                                confirm_remove.show_notice(
                                    "At least one must stay active. Activate "
                                    "another one first."
                                )
                            else:
                                store.set_active(oid, False)
                                st.session_state[f"opt_flash_{k}"] = (
                                    f"{opt['name']} was deactivated."
                                )
                                st.rerun()

                    else:

                        if st.button(
                            "Activate", key=f"activate_opt_{k}_{oid}",
                            type="primary", use_container_width=True
                        ):
                            store.set_active(oid, True)
                            st.session_state[f"opt_flash_{k}"] = (
                                f"{opt['name']} is active again."
                            )
                            st.rerun()

                with remove_col:

                    with st.container(key=f"remove_opt_{k}_{oid}"):

                        if st.button("Remove", key=f"remove_btn_{k}_{oid}",
                                     use_container_width=True):

                            if (kind != store.ADDON and opt["active"]
                                    and active_count <= 1):
                                confirm_remove.show_notice(
                                    "This is the only active option, so it "
                                    "cannot be removed. Activate another one "
                                    "first."
                                )

                            else:
                                def remover(option_id=oid, option_name=opt["name"]):
                                    store.delete_option(option_id)
                                    return True, f"{option_name} was removed."

                                confirm_remove.ask_to_remove(
                                    info["singular"], opt["name"], remover,
                                    f"opt_flash_{k}"
                                )