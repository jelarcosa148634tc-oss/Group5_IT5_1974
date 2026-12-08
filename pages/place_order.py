
import streamlit as st

from database import get_services, create_order


def render():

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

    with st.container(key="new_laundry_card", border=True):

        st.subheader("1. Customer Information")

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

        st.divider()

        st.subheader("2. Select Laundry Service")

        service_columns = st.columns(2)

        for index, service in enumerate(services):

            service_id = service[0]
            service_name = service[1]
            description = service[2] or "Laundry service"
            price = float(service[3])

            with service_columns[index % 2]:

                st.markdown(
                    f"""
                    <div style="
                        background-color: #FFFFFF;
                        border: 1px solid #DCE8EE;
                        border-radius: 10px;
                        padding: 15px;
                        margin-bottom: 8px;
                        min-height: 115px;
                    ">
                        <div style="
                            color: #10132F;
                            font-size: 17px;
                            font-weight: 700;
                        ">
                            {service_name}
                        </div>
                        <div style="
                            color: #64748B;
                            font-size: 15px;
                            margin-top: 6px;
                        ">
                            {description}
                        </div>
                        <div style="
                            color: #168BD2;
                            font-size: 17px;
                            font-weight: 700;
                            margin-top: 8px;
                        ">
                            ₱{price:,.2f} / kg
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                is_selected = (
                    st.session_state.selected_laundry_service == service_id
                )

                if st.button(
                    "Selected" if is_selected else "Choose Service",
                    key=f"choose_service_{service_id}",
                    use_container_width=True,
                    type="primary" if is_selected else "secondary"
                ):
                    st.session_state.selected_laundry_service = service_id
                    st.rerun()

        selected_service = next(
            service for service in services
            if service[0] == st.session_state.selected_laundry_service
        )

        st.divider()

        st.subheader("3. Laundry Details")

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

        st.divider()

        st.subheader("4. Washing Preferences")

        detergent_preference = st.selectbox(
            "Detergent Preference",
            ["Standard", "Hypoallergenic", "Own Detergent"]
        )

        st.divider()

        st.subheader("5. Additional Services")
        st.caption("Select the additional services you want.")

        st.markdown("**Detergent & Fabric Conditioner Upgrades**")

        fabcon = st.checkbox("Extra Fabcon / Scent Booster (+₱20)")
        bleach = st.checkbox("Zonrox / Color-Safe Bleach (+₱20)")
        baby_detergent = st.checkbox("Hypoallergenic / Baby Detergent (+₱35)")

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

        st.divider()

        st.markdown("**Stain & Special Garment Care**")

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

        st.divider()

        st.markdown("**Drying & Folding Preferences**")

        air_dry = st.checkbox("Air-Dry / Hang Dry Only (+₱30)")
        eco_bag = st.checkbox("Eco-Bag / Reusable Laundry Bag (+₱50)")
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

        st.divider()

        st.subheader("6. Payment Preference")

        payment_preference = st.radio(
            "Preferred Payment Method",
            ["Cash", "GCash", "Maya"],
            horizontal=True
        )

        st.markdown(
            """
            <p style="color: #000000; font-size: 16px;">
                Payment will be completed at the shop after staff confirms
                the actual laundry weight and final price.
            </p>
            """,
            unsafe_allow_html=True
        )
        st.divider()

        st.subheader("7. Order Summary")

        service_price = float(selected_service[3])
        service_total = estimated_weight * service_price

        add_ons_total = sum(
            item["price"] * item["quantity"]
            for item in selected_addons
        )

        estimated_total = service_total + add_ons_total

        st.write(f"**Service:** {selected_service[1]}")
        st.write(f"**Estimated Weight:** {estimated_weight:.1f} kg")
        st.write(f"**Service Amount:** ₱{service_total:,.2f}")

        st.markdown("**Selected Add-ons:**")

        if selected_addons:

            for item in selected_addons:

                item_total = item["price"] * item["quantity"]

                st.write(
                    f"- {item['name']} — ₱{item_total:,.2f}"
                )

        else:
            st.caption("No add-ons selected.")

        st.write(f"**Add-ons Total:** ₱{add_ons_total:,.2f}")

        st.divider()

        st.html(
            f"""
            <div style="
                background-color: #10132F;
                border-radius: 12px;
                padding: 20px;
                color: #FFFFFF;
            ">
                <div style="
                    color: #FFFFFF;
                    font-size: 16px;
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
                        "Your payment is still unpaid. Staff will confirm "
                        "the final price after weighing your laundry."
                    )

                except Exception as error:
                    st.error(f"Unable to submit your order: {error}")
