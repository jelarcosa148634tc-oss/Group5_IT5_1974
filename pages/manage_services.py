import html
import sqlite3
import streamlit as st

from database import (
    add_service,
    deactivate_service,
    get_all_services,
    update_service,
)


def render():
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #F8F7FC;
            color: #2D1548;
        }

        [data-testid="stSidebar"] {
            background-color: #45216B;
        }

        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] small,
        [data-testid="stSidebar"] div {
            opacity: 1 !important;
        }

        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] span {
            color: #FFFFFF !important;
        }

        [data-testid="stSidebar"] small,
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
            color: #C4B2D8 !important;
            font-size: 13px !important;
            letter-spacing: 0.4px !important;
            font-weight: 500 !important;
        }

        [data-testid="stSidebar"] div[data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            border-radius: 8px !important;
            border: 1px solid #D8C7EE !important;
        }

        [data-testid="stSidebar"] div[data-baseweb="select"] span,
        [data-testid="stSidebar"] div[data-baseweb="select"] div {
            color: #2D1548 !important;
            font-weight: 600 !important;
            font-size: 14px !important;
        }

        ul[role="listbox"] li,
        ul[role="listbox"] li span {
            color: #2D1548 !important;
            background-color: #FFFFFF !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label {
            background-color: transparent !important;
            padding: 8px 12px !important;
            border-radius: 8px !important;
            margin-bottom: 4px !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label p {
            color: #FFFFFF !important;
            font-size: 15px !important;
            font-weight: 500 !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
            background-color: #FFFFFF !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
            color: #45216B !important;
            font-weight: 700 !important;
        }

        div.service-header {
            background: linear-gradient(135deg, #45216B, #7B52AB);
            padding: 30px;
            border-radius: 15px;
            color: #FFFFFF !important;
            margin-bottom: 25px;
        }

        div.service-header h1 {
            color: #FFFFFF !important;
            font-size: 2rem !important;
            font-weight: 700 !important;
            margin: 0 0 8px 0 !important;
        }

        div.service-header p {
            color: #C4B2D8 !important;
            font-size: 1rem !important;
            font-weight: 500 !important;
            opacity: 1 !important;
            margin: 0 !important;
        }

        h2, h3 {
            color: #2D1548 !important;
            font-weight: 700 !important;
        }

        label, .stMarkdown p {
            color: #2D1548 !important;
            font-size: 15px !important;
        }

        .service-name {
            color: #45216B;
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .service-description {
            color: #555555;
            font-size: 14px;
            margin-bottom: 8px;
        }

        .service-price {
            color: #6D28A8;
            font-size: 17px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        div.stButton > button,
        div[data-testid="stFormSubmitButton"] > button {
            background-color: #6D28A8 !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            font-size: 15px !important;
        }

        div.stButton > button:hover,
        div[data-testid="stFormSubmitButton"] > button:hover {
            background-color: #45216B !important;
            color: #FFFFFF !important;
        }

        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E8DDF5;
            padding: 18px;
            border-radius: 12px;
        }

        div[data-testid="stMetric"] label {
            color: #555555 !important;
            font-size: 14px !important;
        }

        div[data-testid="stMetricValue"] {
            color: #45216B !important;
            font-size: 28px !important;
            font-weight: 700 !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"],
        div[data-testid="stExpander"] {
            background-color: #FFFFFF;
            border: 1px solid #E8DDF5;
            border-radius: 12px;
        }

        input, textarea {
            color: #2D1548 !important;
            background-color: #FFFFFF !important;
            font-size: 15px !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="service-header">
            <h1>🧼 Manage Laundry Services</h1>
            <p>Add, edit, and manage the laundry services offered by FreshFold.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        services = get_all_services() or []
    except sqlite3.Error as error:
        st.error(f"Unable to load services: {error}")
        return

    active_services = [service for service in services if service[4]]
    inactive_services = [service for service in services if not service[4]]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Services", len(services))
    col2.metric("Active Services", len(active_services))
    col3.metric("Inactive Services", len(inactive_services))

    st.divider()

    st.subheader("➕ Add New Service")

    with st.form("add_service_form", clear_on_submit=True):
        service_name = st.text_input(
            "Service Name",
            placeholder="Enter service name",
        )

        description = st.text_area(
            "Description",
            placeholder="Enter service description",
        )

        price = st.number_input(
            "Price per KG (₱)",
            min_value=0.0,
            value=55.0,
            step=5.0,
        )

        submitted = st.form_submit_button(
            "Add Service",
            use_container_width=True,
        )

        if submitted:
            if not service_name.strip():
                st.warning("Please enter a service name.")
            else:
                try:
                    add_service(
                        service_name.strip(),
                        description.strip(),
                        price,
                    )
                    st.success("Service added successfully!")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("This service may already exist.")
                except sqlite3.Error as error:
                    st.error(f"Database error: {error}")

    st.divider()

    st.subheader("📋 Laundry Services")

    search = st.text_input(
        "🔍 Search Service",
        placeholder="Search by service name...",
    )

    filtered_services = [
        service
        for service in services
        if search.lower() in str(service[1]).lower()
    ]

    if not filtered_services:
        st.info("No services found.")
        return

    for service in filtered_services:
        service_id = service[0]
        name = service[1]
        description = service[2]
        price = service[3]
        is_active = service[4]

        status = "🟢 Active" if is_active else "🔴 Inactive"

        with st.container(border=True):
            st.markdown(
                f"""
                <div class="service-name">{html.escape(str(name))}</div>
                <div class="service-description">{html.escape(str(description or "No description"))}</div>
                <div class="service-price">₱{float(price):,.2f} / kg</div>
                <div style="font-size: 14px; font-weight: 600; color: #2D1548;">{status}</div>
                """,
                unsafe_allow_html=True,
            )

            with st.expander("✏️ Edit Service"):
                with st.form(f"edit_service_{service_id}"):
                    new_name = st.text_input(
                        "Service Name",
                        value=str(name),
                    )

                    new_description = st.text_area(
                        "Description",
                        value=str(description or ""),
                    )

                    new_price = st.number_input(
                        "Price per KG (₱)",
                        min_value=0.0,
                        value=float(price),
                        step=5.0,
                        key=f"price_{service_id}",
                    )

                    save_changes = st.form_submit_button(
                        "Save Changes",
                        use_container_width=True,
                    )

                    if save_changes:
                        if not new_name.strip():
                            st.warning("Service name cannot be empty.")
                        else:
                            try:
                                update_service(
                                    service_id,
                                    new_name.strip(),
                                    new_description.strip(),
                                    new_price,
                                )
                                st.success("Service updated successfully!")
                                st.rerun()
                            except sqlite3.Error as error:
                                st.error(f"Unable to update service: {error}")

            if is_active:
                if st.button(
                    "Deactivate Service",
                    key=f"deactivate_{service_id}",
                    use_container_width=True,
                ):
                    try:
                        deactivate_service(service_id)
                        st.success("Service deactivated successfully!")
                        st.rerun()
                    except sqlite3.Error as error:
                        st.error(f"Unable to deactivate service: {error}")

    st.divider()
    st.caption("© FreshFold Laundry Management System")