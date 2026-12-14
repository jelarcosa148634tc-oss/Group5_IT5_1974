import sqlite3
import streamlit as st

from database import (
    get_all_services,
    add_service,
    update_service,
    deactivate_service
)
import ui_kit as ui
import options_store as store
import confirm_remove
from database import connect
try:
    from pages.manage_options import render_options
except ImportError:
    from manage_options import render_options

try:
    from database import activate_service
except ImportError:
    from database import connect

    def activate_service(service_id):

        with connect() as conn:

            conn.execute("""
                UPDATE services
                SET active = 1
                WHERE id = ?
            """, (service_id,))

            conn.commit()


def remove_service(service_id, name):
    """Delete a laundry service, unless orders are still using it."""

    with connect() as conn:

        in_progress = conn.execute("""
            SELECT COUNT(*) FROM orders
            WHERE service_id = ?
            AND status NOT IN ('Claimed', 'Cancelled')
        """, (service_id,)).fetchone()[0]

        if in_progress:
            return False, (
                f"{name} cannot be removed: {in_progress} order(s) using it "
                "are still in progress. Deactivate it instead, or remove it "
                "after those orders are done."
            )

        conn.execute("DELETE FROM services WHERE id = ?", (service_id,))
        conn.commit()

    return True, f"{name} was removed."


def render():

    ui.load_ui_css("admin")
    confirm_remove.load_css()

    st.markdown(
        """<style>
[class*="st-key-mtab_"] button {
    height: 54px !important;
    border-radius: 12px !important;
    border: 1.5px solid #C9D8EC !important;
    background: #FFFFFF !important;
    box-shadow: 0 2px 6px rgba(23, 63, 115, 0.08) !important;
    transition: all 0.18s ease !important;
}
[class*="st-key-mtab_"] button p {
    color: #173F73 !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    white-space: nowrap !important;
}
[class*="st-key-mtab_"] button:hover {
    transform: translateY(-2px) !important;
    border-color: #2563A8 !important;
    box-shadow: 0 6px 14px rgba(23, 63, 115, 0.18) !important;
}
[class*="st-key-mtab_"] button[kind="primary"] {
    background: #173F73 !important;
    border-color: #173F73 !important;
}
[class*="st-key-mtab_"] button[kind="primary"] p {
    color: #FFFFFF !important;
}
@media (max-width: 900px) {
    [class*="st-key-mtab_"] button p {
        font-size: 13px !important;
        white-space: normal !important;
    }
}
[class*="st-key-deactivate_"] button {
    border-color: #D92D20 !important;
}
[class*="st-key-deactivate_"] button p {
    color: #B42318 !important;
}
[class*="st-key-deactivate_"] button:hover {
    background-color: #FDE8E7 !important;
}
</style>""",
        unsafe_allow_html=True
    )

    ui.page_header(
        "Manage Laundry Services",
        "Manage the services, washing preferences, additional services "
        "and payment options offered by I WISH YOU WASH HERE."
    )

    SECTIONS = [
        ("services", "Laundry Services"),
        ("wash", "Washing Preferences"),
        ("addons", "Additional Services"),
        ("pay", "Payment Preferences"),
    ]

    if st.session_state.get("manage_section") not in [k for k, _ in SECTIONS]:
        st.session_state["manage_section"] = "services"

    def pick(section):
        st.session_state["manage_section"] = section

    columns = st.columns(4, gap="small")

    for column, (key, label) in zip(columns, SECTIONS):

        with column:
            with st.container(key=f"mtab_{key}"):
                st.button(
                    label,
                    key=f"mtab_btn_{key}",
                    on_click=pick,
                    args=(key,),
                    use_container_width=True,
                    type=(
                        "primary"
                        if st.session_state["manage_section"] == key
                        else "secondary"
                    )
                )

    section = st.session_state["manage_section"]

    if section == "services":
        render_services()

    elif section == "wash":
        render_options(store.DETERGENT)

    elif section == "addons":
        render_options(store.ADDON)

    else:
        render_options(store.PAYMENT)


def render_services():

    services = get_all_services()

    flash = st.session_state.pop("service_flash", None)

    if flash:
        confirm_remove.show_success(flash)

    with st.container(key="kc_add_service"):

        ui.section_title("Add New Service")

        with st.form("add_service_form"):

            service_name = st.text_input("Service Name")

            description = st.text_area("Service Description")

            price = st.number_input(
                "Price per Kilogram (₱)",
                min_value=1.0,
                value=55.0,
                step=5.0
            )

            submitted = st.form_submit_button(
                "Add Service",
                type="primary",
                use_container_width=True
            )

        if submitted:

            if not service_name.strip():
                st.error("Please enter a service name.")

            else:
                try:
                    add_service(
                        service_name.strip(),
                        description.strip(),
                        price
                    )

                    st.session_state["service_flash"] = (
                        "New laundry service added!"
                    )
                    st.rerun()

                except sqlite3.IntegrityError:
                    st.error("A service with this name already exists.")

    ui.section_title("Existing Services", len(services))

    if not services:
        st.info("No services have been added yet.")
        return

    if not any(service[4] for service in services):
        st.markdown(
            ui.callout(
                "All services are inactive. Customers cannot place new "
                "orders until you activate at least one service.",
                "warn"
            ),
            unsafe_allow_html=True
        )

    else:
        st.markdown(
            ui.callout(
                "Inactive services stay visible to customers, but they are "
                "blurred and cannot be selected.",
                "info"
            ),
            unsafe_allow_html=True
        )

    columns = st.columns(2, gap="large")

    for index, service in enumerate(services):

        service_id = service[0]
        name = service[1]
        description = service[2]
        service_price = service[3]
        active = service[4]

        with columns[index % 2]:

            with st.container(key=f"kc_service_{service_id}"):

                status_badge = (
                    ui.badge("Active", "#DCF5E6", "#14633B")
                    if active
                    else ui.badge("Inactive", "#FEF3C7", "#92400E")
                )

                st.markdown(
                    '<div class="k-top"><div>'
                    f'<div class="k-ref">{ui.esc(name)}</div>'
                    f'<div class="k-date">'
                    f'{ui.esc(description or "No description")}</div>'
                    '</div><div class="k-side">'
                    f'<div class="k-amount">{ui.peso(service_price)} / kg</div>'
                    f'{status_badge}</div></div>',
                    unsafe_allow_html=True
                )

                with st.expander("Edit Service"):

                    with st.form(f"edit_service_{service_id}"):

                        new_name = st.text_input(
                            "Service Name",
                            value=name
                        )

                        new_description = st.text_area(
                            "Description",
                            value=description or ""
                        )

                        new_price = st.number_input(
                            "Price per Kilogram (₱)",
                            min_value=1.0,
                            value=float(service_price),
                            step=5.0
                        )

                        update_button = st.form_submit_button(
                            "Save Changes"
                        )

                    if update_button:

                        if not new_name.strip():
                            st.error("Service name cannot be empty.")

                        else:
                            try:
                                update_service(
                                    service_id,
                                    new_name.strip(),
                                    new_description.strip(),
                                    new_price
                                )

                                st.session_state["service_flash"] = (
                                    "Service updated!"
                                )
                                st.rerun()

                            except sqlite3.IntegrityError:
                                st.error(
                                    "Another service already uses that name."
                                )

                action_col, remove_col = st.columns([3, 1])

                with action_col:

                    if active:

                        if st.button(
                            "Deactivate Service",
                            key=f"deactivate_{service_id}",
                            use_container_width=True
                        ):

                            deactivate_service(service_id)

                            st.session_state["service_flash"] = (
                                f"{name} was deactivated."
                            )
                            st.rerun()

                    else:

                        if st.button(
                            "Activate Service",
                            key=f"activate_{service_id}",
                            type="primary",
                            use_container_width=True
                        ):

                            activate_service(service_id)

                            st.session_state["service_flash"] = (
                                f"{name} is active again."
                            )
                            st.rerun()

                with remove_col:

                    with st.container(key=f"remove_service_{service_id}"):

                        if st.button(
                            "Remove",
                            key=f"remove_btn_service_{service_id}",
                            use_container_width=True
                        ):

                            def remover(sid=service_id, sname=name):
                                return remove_service(sid, sname)

                            with connect() as conn:
                                busy = conn.execute("""
                                    SELECT COUNT(*) FROM orders
                                    WHERE service_id = ?
                                    AND status NOT IN ('Claimed', 'Cancelled')
                                """, (service_id,)).fetchone()[0]

                            if busy:
                                confirm_remove.show_notice(remover()[1])

                            else:
                                confirm_remove.ask_to_remove(
                                    "Laundry Service", name, remover,
                                    "service_flash"
                                )