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


def render():
    ui.load_ui_css("admin")

    st.markdown(
        """<style>
/* Four section tabs aligned to Dark Navy (#10132F) and Sky Blue (#168BD2) */
[class*="st-key-mtab_"] button {
    height: 52px !important;
    border-radius: 12px !important;
    border: 1.5px solid #DCE8EE !important;
    background: #FFFFFF !important;
    box-shadow: 0 2px 6px rgba(16, 19, 47, 0.06) !important;
    transition: all 0.18s ease !important;
}
[class*="st-key-mtab_"] button p {
    color: #10132F !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    white-space: nowrap !important;
}
[class*="st-key-mtab_"] button:hover {
    transform: translateY(-2px) !important;
    border-color: #168BD2 !important;
    box-shadow: 0 6px 14px rgba(22, 139, 210, 0.16) !important;
}
[class*="st-key-mtab_"] button[kind="primary"] {
    background: #10132F !important;
    border-color: #10132F !important;
}
[class*="st-key-mtab_"] button[kind="primary"] p {
    color: #FFFFFF !important;
}

/* Primary action buttons in Sky Blue (#168BD2) */
div.stButton > button[kind="primary"],
div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
    background-color: #168BD2 !important;
    border-color: #168BD2 !important;
    color: #FFFFFF !important;
}
div.stButton > button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
    background-color: #1274B0 !important;
    border-color: #1274B0 !important;
}

/* Deactivate button styling */
[class*="st-key-deactivate_"] button {
    border-color: #FCA5A5 !important;
    background: #FFFBFB !important;
}
[class*="st-key-deactivate_"] button p {
    color: #B42318 !important;
    font-weight: 600 !important;
}
[class*="st-key-deactivate_"] button:hover {
    background-color: #FEE2E2 !important;
    border-color: #D92D20 !important;
}

@media (max-width: 900px) {
    [class*="st-key-mtab_"] button p {
        font-size: 13px !important;
        white-space: normal !important;
    }
}
</style>""",
        unsafe_allow_html=True
    )

    services = get_all_services()
    active_services = sum(1 for s in services if s[4])

    ui.page_header(
        "Manage Laundry Services",
        "Configure laundry services, per-kilogram rates, washing preferences, add-ons, and payment options.",
        pill=f"{active_services} Active Services"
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
        render_services(services)
    elif section == "wash":
        render_options(store.DETERGENT)
    elif section == "addons":
        render_options(store.ADDON)
    else:
        render_options(store.PAYMENT)


def render_services(services):
    flash = st.session_state.pop("service_flash", None)
    if flash:
        st.success(flash)

    total_count = len(services)
    active_count = sum(1 for s in services if s[4])
    inactive_count = total_count - active_count

    ui.stat_cards([
        {
            "title": "Total Services",
            "value": total_count,
            "note": "All configured laundry services",
            "icon": "dashboard.png",
            "start": "#10132F",
            "end": "#1B2A5E",
        },
        {
            "title": "Active Services",
            "value": active_count,
            "note": "Available for customer orders",
            "icon": "green_clean_clothes.png",
            "start": "#187A41",
            "end": "#2A9D5C",
        },
        {
            "title": "Inactive Services",
            "value": inactive_count,
            "note": "Hidden / disabled from selection",
            "icon": "red_clipboard.png",
            "start": "#B94F06",
            "end": "#D9690F",
        },
    ])

    with st.expander("Add New Laundry Service", expanded=False):
        with st.form("add_service_form", clear_on_submit=True):
            c1, c2 = st.columns([2, 1])
            with c1:
                service_name = st.text_input(
                    "Service Name *",
                    placeholder="e.g., Wash, Dry & Fold"
                )
            with c2:
                price = st.number_input(
                    "Price per Kilogram (₱) *",
                    min_value=1.0,
                    value=55.0,
                    step=5.0
                )

            description = st.text_area(
                "Service Description",
                placeholder="Briefly describe what is included in this service...",
                height=80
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
                            f"New laundry service '{service_name.strip()}' added!"
                        )
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("A service with this name already exists.")

    ui.section_title("Existing Services", total_count)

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

    f1, f2 = st.columns([2, 1])
    with f1:
        search_q = st.text_input(
            "Search services",
            placeholder="Search service name or description...",
            label_visibility="collapsed"
        )
    with f2:
        status_filter = st.selectbox(
            "Filter services",
            ["All Services", "Active Only", "Inactive Only"],
            label_visibility="collapsed"
        )

    filtered_services = []
    for s in services:
        if status_filter == "Active Only" and not s[4]:
            continue
        if status_filter == "Inactive Only" and s[4]:
            continue
        if search_q.strip():
            haystack = f"{s[1]} {s[2] or ''}".lower()
            if search_q.strip().lower() not in haystack:
                continue
        filtered_services.append(s)

    if not filtered_services:
        st.info("No matching services found.")
        return

    columns = st.columns(2, gap="large")

    for index, service in enumerate(filtered_services):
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
                    f'{ui.esc(description or "No description provided")}</div>'
                    '</div><div class="k-side">'
                    f'<div class="k-amount">{ui.peso(service_price)} / kg</div>'
                    f'{status_badge}</div></div>',
                    unsafe_allow_html=True
                )

                with st.expander("Edit Service"):
                    with st.form(f"edit_service_{service_id}"):
                        ec1, ec2 = st.columns([2, 1])
                        with ec1:
                            new_name = st.text_input(
                                "Service Name",
                                value=name
                            )
                        with ec2:
                            new_price = st.number_input(
                                "Price per kg (₱)",
                                min_value=1.0,
                                value=float(service_price),
                                step=5.0
                            )

                        new_description = st.text_area(
                            "Description",
                            value=description or "",
                            height=80
                        )

                        update_button = st.form_submit_button(
                            "Save Changes",
                            type="primary",
                            use_container_width=True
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
                                    f"'{new_name.strip()}' updated!"
                                )
                                st.rerun()
                            except sqlite3.IntegrityError:
                                st.error(
                                    "Another service already uses that name."
                                )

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