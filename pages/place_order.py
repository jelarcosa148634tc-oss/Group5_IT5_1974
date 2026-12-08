
import streamlit as st

from database import get_services, create_order
from utils.helpers import format_currency


def render():

    st.title("New Laundry")

    st.caption(
        "Place your laundry order online before bringing "
        "your laundry to our shop."
    )

    st.info(
        "Final laundry weight and price will be confirmed "
        "by our staff when you bring your laundry to the shop."
    )

    services = get_services()

    if not services:
        st.warning("No available services.")
        return

    st.subheader("Customer Information")

    customer_name = st.text_input(
        "Full Name *",
        placeholder="Enter your full name"
    )

    contact = st.text_input(
        "Contact Number or Email",
        placeholder="Enter your contact information"
    )

    st.divider()

    st.subheader("Service Type")

    service = st.selectbox(
        "Choose your laundry service",
        services,
        format_func=lambda s: (
            f"{s[1]} - {format_currency(s[3])}/kg"
        )
    )

    estimated_weight = st.number_input(
        "Estimated Laundry Weight (kg)",
        min_value=0.5,
        max_value=100.0,
        value=3.0,
        step=0.5
    )

    estimated_price = service[3] * estimated_weight

    st.divider()

    st.subheader("Washing Preferences")

    separate_clothes = st.checkbox(
        "Separate Whites and Colored Clothes"
    )

    detergent = st.selectbox(
        "Detergent Preference",
        [
            "Standard",
            "Hypoallergenic",
            "Own Detergent"
        ]
    )

    special_notes = st.text_area(
        "Special Care Notes",
        placeholder=(
            "Enter special washing instructions "
            "or fabric care requests."
        )
    )

    st.divider()

    st.subheader("Order Summary")

    summary_col1, summary_col2 = st.columns(2)

    with summary_col1:
        st.metric(
            "Estimated Weight",
            f"{estimated_weight:.1f} kg"
        )

    with summary_col2:
        st.metric(
            "Estimated Price",
            format_currency(estimated_price)
        )

    st.caption(
        "This is only an estimated amount. "
        "The final price will be updated after "
        "staff weighs your laundry at the shop."
    )

    st.divider()

    st.subheader("Payment Preference")

    payment_method = st.radio(
        "Preferred Payment Method",
        ["Cash", "GCash", "Maya"],
        horizontal=True
    )

    st.caption(
        "Payment will be made at the shop when "
        "you bring your laundry. Selecting a method "
        "does not complete a payment."
    )

    st.divider()

    submitted = st.button(
        "Confirm Laundry Order",
        use_container_width=True,
        type="primary"
    )

    if submitted:

        if not customer_name.strip():

            st.error("Please enter your full name.")

        else:

            preferences = [
                f"Separate Whites and Colors: "
                f"{'Yes' if separate_clothes else 'No'}",
                f"Detergent Preference: {detergent}",
                f"Payment Preference: {payment_method}"
            ]

            if special_notes.strip():
                preferences.append(
                    f"Special Care Notes: {special_notes.strip()}"
                )

            order_notes = "\n".join(preferences)

            order_id = create_order(
                customer_name=customer_name.strip(),
                contact=contact.strip(),
                service_id=service[0],
                service_name=service[1],
                estimated_kg=estimated_weight,
                notes=order_notes
            )

            st.success(
                "Your laundry order has been submitted!"
            )

            st.markdown(
                f"""
                ### Order Reference

                **IWYWH-{order_id:04d}**

                Please bring your laundry to our shop
                and present this reference number to our staff.
                """
            )
