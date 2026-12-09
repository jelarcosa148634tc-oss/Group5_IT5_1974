import streamlit as st
import base64
from pathlib import Path


def get_image_data(filename):
    image_path = Path("assets") / filename

    if not image_path.exists():
        return ""

    image_data = base64.b64encode(
        image_path.read_bytes()
    ).decode()

    return f"data:image/png;base64,{image_data}"


def render():

    st.title("Dashboard")

    cards = [
        ("New Laundry", "add.png", "#6baed6", "New Laundry"),
        ("Active Orders", "clean-clothes.png", "#74c476", "Active Orders"),
        ("Payment", "hand.png", "#fdae6b", "Payment"),
        ("Today's Order", "clipboard.png", "#ef3b2c", "Today's Order")
    ]

    css = """
    <style>
    """

    for index, card in enumerate(cards):

        image_data = get_image_data(card[1])

        css += f"""
        .st-key-card_{index} button,
        .st-key-card_{index} button:hover,
        .st-key-card_{index} button:focus,
        .st-key-card_{index} button:active {{
            background: {card[2]} !important;
            background-color: {card[2]} !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            min-height: 125px;
            width: 100%;
            font-size: 21px;
            font-weight: 700;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 12px;
            box-shadow: none !important;
        }}

        .st-key-card_{index} button p {{
            color: white !important;
            font-size: 21px;
            font-weight: 700;
        }}

        .st-key-card_{index} button:hover {{
            opacity: 0.90;
        }}
        """

        
        if image_data:
            css += f"""
            .st-key-card_{index} button::after {{
                content: "";
                display: inline-block;
                width: 65px;
                height: 65px;
                flex-shrink: 0;
                background-image: url("{image_data}");
                background-size: contain;
                background-position: center;
                background-repeat: no-repeat;
                margin-left: 8px;
                margin-right: 15px;
            }}
            """


    css += """
    </style>
    """

    st.markdown(css, unsafe_allow_html=True)

    columns = st.columns(4)

    for index, card in enumerate(cards):

        with columns[index]:

            if st.button(
                card[0],
                key=f"card_{index}",
                use_container_width=True
            ):
                st.session_state.customer_navigation = card[3]
                st.rerun()
