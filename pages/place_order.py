import html

import streamlit as st

from database import get_services, create_order


def load_new_laundry_css():
    st.markdown(
        """<style>
div.st-key-new_laundry_card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

[class*="st-key-nl_section_"],
.st-key-nl_summary {
    background: #FFFFFF;
    border: 1px solid #D5E5EE;
    border-radius: 18px;
    padding: 24px 26px;
    box-shadow: 0 4px 14px rgba(16, 19, 47, 0.07);
}
.st-key-nl_summary {
    position: sticky;
    top: 4.5rem;
    border-top: 5px solid #168BD2;
}

.nl-head {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 6px;
}
.nl-step {
    width: 36px;
    height: 36px;
    flex: 0 0 36px;
    border-radius: 50%;
    background: linear-gradient(135deg, #1E6FB8, #3A8DDE);
    color: #FFFFFF !important;
    font-weight: 700;
    font-size: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.nl-title {
    color: #10132F;
    font-size: 20px;
    font-weight: 700;
    line-height: 1.2;
}
.nl-sub {
    color: #4B5B70;
    font-size: 14px;
    margin-top: 2px;
}
.nl-group {
    color: #10132F;
    font-size: 15px;
    font-weight: 700;
    margin: 4px 0 6px 0;
}
.nl-note {
    color: #34445B;
    font-size: 14px;
    margin: 6px 0 0 0;
}

.st-key-new_laundry_card [data-testid="stWidgetLabel"] p {
    font-weight: 600;
    font-size: 15px !important;
    color: #10132F;
}
.st-key-new_laundry_card [data-baseweb="input"],
.st-key-new_laundry_card [data-baseweb="textarea"],
.st-key-new_laundry_card [data-baseweb="select"] > div {
    background-color: #F8FBFD !important;
    border: 1.5px solid #BFD3E0 !important;
    border-radius: 10px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.st-key-new_laundry_card [data-baseweb="base-input"] {
    background-color: transparent !important;
}
.st-key-new_laundry_card [data-baseweb="input"]:focus-within,
.st-key-new_laundry_card [data-baseweb="textarea"]:focus-within,
.st-key-new_laundry_card [data-baseweb="select"] > div:focus-within {
    border-color: #168BD2 !important;
    box-shadow: 0 0 0 3px rgba(22, 139, 210, 0.18);
}
.st-key-new_laundry_card [data-testid="stCheckbox"] {
    padding: 6px 8px;
    border-radius: 8px;
    transition: background-color 0.2s ease;
}
.st-key-new_laundry_card [data-testid="stCheckbox"]:hover {
    background-color: #EAF5FC;
}

.svc-card {
    position: relative;
    background: #FFFFFF;
    border: 2px solid #DCE8EE;
    border-radius: 14px;
    padding: 16px 18px;
    min-height: 124px;
    transition: transform 0.2s ease, box-shadow 0.2s ease,
                border-color 0.2s ease;
}
[class*="st-key-service_card_"]:hover .svc-card {
    transform: translateY(-3px);
    border-color: #168BD2;
    box-shadow: 0 10px 20px rgba(22, 139, 210, 0.18);
}
.svc-card.selected {
    background: #EEF8FD;
    border-color: #168BD2;
    box-shadow: 0 0 0 3px rgba(22, 139, 210, 0.15);
}
.svc-badge {
    position: absolute;
    top: 12px;
    right: 12px;
    background: #168BD2;
    color: #FFFFFF !important;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 11px;
    border-radius: 20px;
}
.svc-name {
    color: #10132F;
    font-size: 17px;
    font-weight: 700;
    padding-right: 84px;
}
.svc-desc {
    color: #4B5B70;
    font-size: 14px;
    margin-top: 6px;
}
.svc-price {
    color: #0F6FB0;
    font-size: 17px;
    font-weight: 700;
    margin-top: 10px;
}
[class*="st-key-choose_service_"] button {
    min-height: 44px;
    border-radius: 10px !important;
    font-weight: 600;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
[class*="st-key-choose_service_"] button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(16, 19, 47, 0.15);
}

.nl-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    padding: 9px 0;
    border-bottom: 1px dashed #D5E3EC;
    font-size: 15px;
    color: #10132F;
}
.nl-row div:last-child {
    font-weight: 700;
    text-align: right;
}
.nl-row.muted {
    color: #4B5B70;
}
.nl-row.muted div:last-child {
    font-weight: 500;
}
.nl-label {
    color: #4B5B70;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin: 14px 0 0 0;
}
.st-key-confirm_laundry_order button {
    min-height: 52px;
    font-size: 17px !important;
    font-weight: 700;
    border-radius: 12px !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.st-key-confirm_laundry_order button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 16px rgba(35, 139, 87, 0.35);
}
.st-key-confirm_laundry_order button:active {
    transform: translateY(0) scale(0.99);
}

@media (max-width: 1000px) {
    .st-key-nl_summary { position: static; }
}
</style>""",
        unsafe_allow_html=True,
    )


def section_header(step, title, subtitle=""):
    sub = f'<div class="nl-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f'<div class="nl-head"><div class="nl-step">{step}</div>'
        f'<div><div class="nl-title">{title}</div>{sub}</div></div>',
        unsafe_allow_html=True,
    )


def render():

    load_new_laundry_css()

    st.title("New Laundry Order")

    services = get_services()

    if not services:
        st.warning("No available laundry services at the moment.")
        return

    service_ids = [service[0] for service in services]

    if st.session_state.get("selected_laundry_service") not in service_ids:
        st.session_state.selected_laundry_service = services[0][0]

    addon_prices = {
        "Extra Fabcon / Scent Booster": 20.00,
        "Zonrox / Color-Safe Bleach": 20.00,
        "Hypoallergenic / Baby Detergent": 35.00,
        "Heavy Stain Pre-Treatment": 30.00,
        "Mesh Laundry Bag Rental/Use": 25.00,
        "Air-Dry / Hang Dry Only": 30.00,
        "Eco-Bag / Reusable Laundry Bag": 50.00,
        "Vacuum-Seal Packaging": 40.00
    }

    selected_addons = []

    with st.container(key="new_laundry_card"):

        form_col, summary_col = st.columns([2.2, 1], gap="large")

        with form_col:

            with st.container(key="nl_section_1"):

                section_header(
                    1, "Customer Information",
                    "Tell us who the laundry belongs to."
                )

                name_col1, name_col2 = st.columns(2)

                with name_col1:
                    first_name = st.text_input(
                        "First Name *",
                        placeholder="Enter first name",
                        key="new_laundry_first_name"
                    )

                with name_col2:
                    last_name = st.text_input(
                        "Last Name *",
                        placeholder="Enter last name",
                        key="new_laundry_last_name"
                    )

                customer_name = f"{last_name.strip()}, {first_name.strip()}"

                contact = st.text_input(
                    "Contact Number *",
                    placeholder="Enter your mobile number",
                    key="new_laundry_contact"
                )

                customer_location = st.text_input(
                    "Customer Location *",
                    placeholder="House No., Street, Barangay, Municipality",
                    key="new_laundry_location"
                )

            with st.container(key="nl_section_2"):

                section_header(
                    2, "Select Laundry Service",
                    "Prices are charged per kilogram."
                )

                service_columns = st.columns(2)

                for index, service in enumerate(services):

                    service_id = service[0]
                    service_name = html.escape(str(service[1]))
                    description = html.escape(
                        str(service[2] or "Laundry service")
                    )
                    price = float(service[3])

                    is_selected = (
                        st.session_state.selected_laundry_service
                        == service_id
                    )

                    with service_columns[index % 2]:

                        with st.container(key=f"service_card_{service_id}"):

                            badge = (
                                '<div class="svc-badge">Selected</div>'
                                if is_selected else ""
                            )
                            selected_class = " selected" if is_selected else ""

                            st.markdown(
                                f'<div class="svc-card{selected_class}">'
                                f'{badge}'
                                f'<div class="svc-name">{service_name}</div>'
                                f'<div class="svc-desc">{description}</div>'
                                f'<div class="svc-price">'
                                f'₱{price:,.2f} / kg</div>'
                                f'</div>',
                                unsafe_allow_html=True
                            )

                            if st.button(
                                "Selected" if is_selected else "Choose Service",
                                key=f"choose_service_{service_id}",
                                use_container_width=True,
                                type="primary" if is_selected else "secondary"
                            ):
                                st.session_state.selected_laundry_service = (
                                    service_id
                                )
                                st.rerun()

                selected_service = next(
                    service for service in services
                    if service[0] == st.session_state.selected_laundry_service
                )

            with st.container(key="nl_section_3"):

                section_header(
                    3, "Laundry Details",
                    "How much laundry, and anything we should know?"
                )

                estimated_weight = st.number_input(
                    "Estimated Laundry Weight (kg)",
                    min_value=0.5,
                    max_value=100.0,
                    value=3.0,
                    step=0.5
                )

                separate_whites_coloreds = st.checkbox(
                    "Separate white and colored clothes"
                )

                notes = st.text_area(
                    "Special Care Notes",
                    placeholder="Enter special instructions...",
                    height=85
                )

            with st.container(key="nl_section_4"):

                section_header(4, "Washing Preferences")

                detergent_preference = st.selectbox(
                    "Detergent Preference",
                    ["Standard", "Hypoallergenic", "Own Detergent"]
                )

            with st.container(key="nl_section_5"):

                section_header(
                    5, "Additional Services",
                    "Select the additional services you want."
                )

                addon_col1, addon_col2, addon_col3 = st.columns(3)

                with addon_col1:

                    st.markdown(
                        '<div class="nl-group">'
                        'Detergent &amp; Fabric Conditioner Upgrades</div>',
                        unsafe_allow_html=True
                    )

                    fabcon = st.checkbox(
                        "Extra Fabcon / Scent Booster (+₱20)"
                    )
                    bleach = st.checkbox(
                        "Zonrox / Color-Safe Bleach (+₱20)"
                    )
                    baby_detergent = st.checkbox(
                        "Hypoallergenic / Baby Detergent (+₱35)"
                    )

                    if fabcon:
                        selected_addons.append({
                            "name": "Extra Fabcon / Scent Booster",
                            "price": 20.00,
                            "quantity": 1
                        })

                    if bleach:
                        selected_addons.append({
                            "name": "Zonrox / Color-Safe Bleach",
                            "price": 20.00,
                            "quantity": 1
                        })

                    if baby_detergent:
                        selected_addons.append({
                            "name": "Hypoallergenic / Baby Detergent",
                            "price": 35.00,
                            "quantity": 1
                        })

                with addon_col2:

                    st.markdown(
                        '<div class="nl-group">'
                        'Stain &amp; Special Garment Care</div>',
                        unsafe_allow_html=True
                    )

                    stain = st.checkbox("Heavy Stain Pre-Treatment (+₱30)")
                    mesh = st.checkbox("Mesh Laundry Bag Rental/Use (+₱25)")
                    hanger = st.checkbox("Hanger Service")

                    if stain:
                        selected_addons.append({
                            "name": "Heavy Stain Pre-Treatment",
                            "price": 30.00,
                            "quantity": 1
                        })

                    if mesh:
                        selected_addons.append({
                            "name": "Mesh Laundry Bag Rental/Use",
                            "price": 25.00,
                            "quantity": 1
                        })

                    if hanger:

                        hanger_option = st.radio(
                            "Hanger Service Option",
                            ["Per Piece (+₱5 each)", "Per Load (+₱30)"]
                        )

                        if hanger_option == "Per Piece (+₱5 each)":

                            hanger_quantity = st.number_input(
                                "Number of Clothes",
                                min_value=1,
                                max_value=100,
                                value=1,
                                step=1
                            )

                            selected_addons.append({
                                "name": "Hanger Service",
                                "price": 5.00,
                                "quantity": int(hanger_quantity)
                            })

                        else:

                            selected_addons.append({
                                "name": "Hanger Service",
                                "price": 30.00,
                                "quantity": 1
                            })

                with addon_col3:

                    st.markdown(
                        '<div class="nl-group">'
                        'Drying &amp; Folding Preferences</div>',
                        unsafe_allow_html=True
                    )

                    air_dry = st.checkbox("Air-Dry / Hang Dry Only (+₱30)")
                    eco_bag = st.checkbox(
                        "Eco-Bag / Reusable Laundry Bag (+₱50)"
                    )
                    vacuum = st.checkbox("Vacuum-Seal Packaging (+₱40)")

                    if air_dry:
                        selected_addons.append({
                            "name": "Air-Dry / Hang Dry Only",
                            "price": 30.00,
                            "quantity": 1
                        })

                    if eco_bag:
                        selected_addons.append({
                            "name": "Eco-Bag / Reusable Laundry Bag",
                            "price": 50.00,
                            "quantity": 1
                        })

                    if vacuum:
                        selected_addons.append({
                            "name": "Vacuum-Seal Packaging",
                            "price": 40.00,
                            "quantity": 1
                        })

            with st.container(key="nl_section_6"):

                section_header(6, "Payment Preference")

                payment_preference = st.radio(
                    "Preferred Payment Method",
                    ["Cash", "GCash", "Maya"],
                    horizontal=True
                )

                st.markdown(
                    '<p class="nl-note">Payment will be completed at the '
                    'shop after staff confirms the actual laundry weight '
                    'and final price.</p>',
                    unsafe_allow_html=True
                )
                
        with summary_col:

            with st.container(key="nl_summary"):

                section_header(7, "Order Summary")

                service_price = float(selected_service[3])
                service_total = estimated_weight * service_price

                add_ons_total = sum(
                    item["price"] * item["quantity"]
                    for item in selected_addons
                )

                estimated_total = service_total + add_ons_total

                receipt = (
                    '<div class="nl-row"><div>Service</div>'
                    f'<div>{html.escape(str(selected_service[1]))}</div></div>'
                    '<div class="nl-row"><div>Estimated Weight</div>'
                    f'<div>{estimated_weight:.1f} kg</div></div>'
                    '<div class="nl-row"><div>Service Amount</div>'
                    f'<div>₱{service_total:,.2f}</div></div>'
                    '<div class="nl-label">Selected Add-ons</div>'
                )

                if selected_addons:

                    for item in selected_addons:

                        item_total = item["price"] * item["quantity"]
                        item_name = html.escape(str(item["name"]))

                        if item["quantity"] > 1:
                            item_name += f" × {item['quantity']}"

                        receipt += (
                            f'<div class="nl-row"><div>{item_name}</div>'
                            f'<div>₱{item_total:,.2f}</div></div>'
                        )

                else:
                    receipt += (
                        '<div class="nl-row muted">'
                        '<div>No add-ons selected.</div><div></div></div>'
                    )

                receipt += (
                    '<div class="nl-row"><div>Add-ons Total</div>'
                    f'<div>₱{add_ons_total:,.2f}</div></div>'
                )

                st.markdown(receipt, unsafe_allow_html=True)

                st.html(
                    f"""
                    <div style="
                        background-color: #10132F;
                        background-image: linear-gradient(135deg, #10132F, #1B2A5E);
                        border-radius: 14px;
                        padding: 20px;
                        margin-top: 16px;
                        color: #FFFFFF;
                    ">
                        <div style="
                            color: #FFFFFF;
                            font-size: 15px;
                        ">
                            Estimated Total
                        </div>

                        <div style="
                            color: #FFFFFF;
                            font-size: 32px;
                            font-weight: 700;
                            margin: 5px 0;
                        ">
                            ₱{estimated_total:,.2f}
                        </div>

                        <div style="
                            color: #FFFFFF;
                            font-size: 14px;
                        ">
                            Final amount will be confirmed by staff.
                        </div>
                    </div>
                    """
                )

                st.info(
                    "After submitting your online order, bring your laundry "
                    "to the shop and present your order reference."
                )

                submitted = st.button(
                    "Confirm Laundry Order",
                    type="primary",
                    use_container_width=True,
                    key="confirm_laundry_order"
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

                        try:

                            order_id = create_order(
                                customer_name=customer_name.strip(),
                                contact=contact.strip(),
                                service_id=selected_service[0],
                                service_name=selected_service[1],
                                estimated_kg=estimated_weight,
                                notes=notes.strip(),
                                separate_whites_coloreds=separate_whites_coloreds,
                                detergent_preference=detergent_preference,
                                payment_preference=payment_preference,
                                customer_location=customer_location.strip(),
                                add_ons=selected_addons
                            )

                            st.success("Your laundry order has been submitted!")

                            st.markdown(
                                f"""
                                <div style="
                                    background-color: #FFFFFF;
                                    border: 1px solid #BFEAF5;
                                    border-radius: 12px;
                                    padding: 20px;
                                    text-align: center;
                                ">
                                    <div style="color: #64748B;">
                                        Your Order Reference
                                    </div>
                                    <div style="
                                        color: #168BD2;
                                        font-size: 30px;
                                        font-weight: 700;
                                        margin: 8px 0;
                                    ">
                                        IWYWH-{order_id:04d}
                                    </div>
                                    <div style="color: #64748B; font-size: 15px;">
                                        Present this reference to our staff.
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                            st.info(
                                "Your payment is still unpaid. Staff will "
                                "confirm the final price after weighing your "
                                "laundry."
                            )

                        except Exception as error:
                            st.error(f"Unable to submit your order: {error}")
