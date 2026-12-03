
import sqlite3
import html
import streamlit as st

from database import (
    get_all_services,
    add_service,
    update_service,
    deactivate_service
)


def render():

    st.markdown("""
    <style>

    .stApp {
        background-color: #F8F7FC;
    }

    .main .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    section[data-testid="stSidebar"] {
        background-color: #45216B;
    }

    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: #FFFFFF !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label {
        color: #FFFFFF !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        color: #45216B !important;
        background-color: #FFFFFF !important;
        border-radius: 12px;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p,
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) span {
        color: #45216B !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        border-radius: 9px;
    }

    section[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] * {
        color: #352442 !important;
    }

    .page-header {
        background: linear-gradient(110deg, #45216B, #8057AD);
        padding: 32px;
        border-radius: 18px;
        margin-bottom: 25px;
        box-shadow: 0 5px 15px rgba(69, 33, 107, 0.12);
    }

    .page-header h1 {
        color: #FFFFFF !important;
        font-size: 30px;
        font-weight: 800;
        margin: 0;
    }

    .page-header p {
        color: #FFFFFF !important;
        font-size: 15px;
        margin-top: 10px;
        margin-bottom: 0;
    }

    .section-title {
        color: #45216B !important;
        font-size: 22px;
        font-weight: 800;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    .service-name {
        color: #45216B !important;
        font-size: 21px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .service-description {
        color: #51445F !important;
        font-size: 14px;
        line-height: 1.6;
        margin-bottom: 12px;
    }

    .service-price {
        color: #6D28A8 !important;
        font-size: 23px;
        font-weight: 800;
    }

    .service-unit {
        color: #62566F !important;
        font-size: 12px;
    }

    .status-active {
        display: inline-block;
        background: #EDE4FA;
        color: #542080 !important;
        padding: 7px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 750;
    }

    .status-inactive {
        display: inline-block;
        background: #EDE9F1;
        color: #51445F !important;
        padding: 7px 14px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 750;
    }

    .stApp,
    .stApp p,
    .stApp label,
    .stMarkdown p {
        color: #352442;
    }

    h1, h2, h3 {
        color: #45216B !important;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DDF5;
        border-radius: 16px;
    }

    div[data-testid="stForm"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DDF5;
        border-radius: 15px;
        padding: 22px;
    }

    .stTextInput label,
    .stTextArea label,
    .stNumberInput label {
        color: #45216B !important;
        font-weight: 700 !important;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input {
        color: #352442 !important;
        background-color: #FFFFFF !important;
        border: 1px solid #DCC9F0;
        border-radius: 9px;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        background-color: #6D28A8;
        color: #FFFFFF !important;
        border: 1px solid #6D28A8;
        border-radius: 10px;
        font-weight: 700;
    }

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background-color: #45216B;
        color: #FFFFFF !important;
        border-color: #45216B;
    }

    div[data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DDF5;
        border-radius: 12px;
    }

    div[data-testid="stExpander"] summary {
        color: #45216B !important;
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DDF5;
        border-radius: 14px;
        padding: 17px;
    }

    div[data-testid="stMetricLabel"] {
        color: #51445F !important;
    }

    div[data-testid="stMetricValue"] {
        color: #45216B !important;
        font-weight: 800;
    }

    hr {
        border-color: #E8DDF5;
    }

    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-header">
        <h1>🧼 Manage Laundry Services</h1>
        <p>
            Add, edit, and manage the laundry services
            offered by FreshFold.
        </p>
    </div>
    """, unsafe_allow_html=True)

    services = get_all_services() or []

    active_services = [
        service for service in services if service[4]
    ]

    inactive_services = [
        service for service in services if not service[4]
    ]

    st.markdown(
        '<div class="section-title">📊 Service Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Services", len(services))

    with col2:
        st.metric("Active Services", len(active_services))

    with col3:
        st.metric("Inactive Services", len(inactive_services))

    st.divider()

    st.markdown(
        '<div class="section-title">➕ Add New Service</div>',
        unsafe_allow_html=True
    )

    with st.form("add_service_form", clear_on_submit=True):

        service_name = st.text_input(
            "Service Name",
            placeholder="Enter service name"
        )

        description = st.text_area(
            "Service Description",
            placeholder="Enter service description..."
        )

        price = st.number_input(
            "Price per Kilogram (₱)",
            min_value=1.0,
            value=55.0,
            step=5.0
        )

        submitted = st.form_submit_button(
            "＋ Add Service",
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

                st.success("New laundry service added successfully!")
                st.rerun()

            except sqlite3.IntegrityError:
                st.error("A service with this name already exists.")

            except Exception as e:
                st.error(f"Unable to add service: {e}")

    st.divider()

    st.markdown(
        '<div class="section-title">📋 Existing Services</div>',
        unsafe_allow_html=True
    )

    if not services:
        st.info("No laundry services have been added yet.")

    else:

        search = st.text_input(
            "🔍 Search Services",
            placeholder="Search by service name..."
        )

        filtered_services = [
            service for service in services
            if search.lower() in str(service[1]).lower()
        ]

        if not filtered_services:
            st.warning("No matching services found.")

        for service in filtered_services:

            service_id = service[0]
            name = service[1]
            description = service[2]
            service_price = service[3]
            active = service[4]

            safe_name = html.escape(str(name))
            safe_description = html.escape(
                str(description or "No description available.")
            )

            with st.container(border=True):

                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(
                        f"""
                        <div class="service-name">
                            🧺 {safe_name}
                        </div>
                        <div class="service-description">
                            {safe_description}
                        </div>
                        <div class="service-price">
                            ₱{float(service_price):,.2f}
                        </div>
                        <div class="service-unit">
                            Price per kilogram
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                with col2:

                    if active:
                        st.markdown(
                            '<span class="status-active">● ACTIVE</span>',
                            unsafe_allow_html=True
                        )
                    else:
                        st.markdown(
                            '<span class="status-inactive">● INACTIVE</span>',
                            unsafe_allow_html=True
                        )

                with st.expander("✏️ Edit Service"):

                    with st.form(f"edit_service_{service_id}"):

                        new_name = st.text_input(
                            "Service Name",
                            value=name
                        )

                        new_description = st.text_area(
                            "Service Description",
                            value=description or ""
                        )

                        new_price = st.number_input(
                            "Price per Kilogram (₱)",
                            min_value=1.0,
                            value=float(service_price),
                            step=5.0
                        )

                        update_button = st.form_submit_button(
                            "💾 Save Changes",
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

                                st.success("Service updated successfully!")
                                st.rerun()

                            except sqlite3.IntegrityError:
                                st.error(
                                    "Another service already uses that name."
                                )

                            except Exception as e:
                                st.error(f"Unable to update service: {e}")

                if active:

                    if st.button(
                        "Deactivate Service",
                        key=f"deactivate_{service_id}",
                        use_container_width=True
                    ):
                        try:
                            deactivate_service(service_id)
                            st.success("Service deactivated successfully!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Unable to deactivate service: {e}")

    st.divider()

    st.markdown("""
    <div style="
        text-align:center;
        color:#62566F;
        font-size:13px;
        padding:15px;
    ">
        🧺 FreshFold Laundry Management System
        <br>
        Manage your laundry services with ease.
    </div>
    """, unsafe_allow_html=True)
