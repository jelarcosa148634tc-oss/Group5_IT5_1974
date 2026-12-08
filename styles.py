
import streamlit as st


def load_styles():

    st.markdown("""
        <style>

        @import url(
            'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap'
        );


        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .stApp {
            background-color: #BFEAF5 !important;
        }

        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        .main {
            background-color: #BFEAF5 !important;
        }

        .main .block-container {
            padding: 28px 35px 40px 35px;
            max-width: 100%;
        }

        h1, h2, h3 {
            color: #10132F;
            font-family: 'DM Sans', sans-serif;
            font-weight: 600;
        }


        [data-testid="stSidebar"] {
            background-color: #10132F;
            min-width: 260px;
            max-width: 260px;
        }

        [data-testid="stSidebar"] * {
            color: #FFFFFF;
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2 {
            color: #FFFFFF;
        }

        [data-testid="stSidebarNav"] {
            display: none;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 12px;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label {
            padding: 12px;
            border-radius: 9px;
            background: transparent;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background-color: #20294F;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
            background-color: #BFEAF5;
            color: #10132F;
            font-weight: 600;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) * {
            color: #10132F;
        }

        .st-key-new_laundry_card {
        background-color: #6baed6 !important;
        border: 1px solid #5799C2 !important;
        border-radius: 16px !important;
        padding: 25px !important;
        }

        .st-key-new_laundry_card h1,
        .st-key-new_laundry_card h2,
        .st-key-new_laundry_card h3,
        .st-key-new_laundry_card p,
        .st-key-new_laundry_card label,
        .st-key-new_laundry_card span {
            color: #10132F;
        }

        .st-key-new_laundry_card hr {
        border-color: #FFFFFF !important;
        opacity: 1 !important;
        }

        .st-key-new_laundry_card input,
        .st-key-new_laundry_card textarea,
        .st-key-new_laundry_card [data-baseweb="select"] {
            background-color: #FFFFFF;
            border-radius: 7px;
        }

        .dashboard-panel {
            background-color: #BFEAF5;
            border-radius: 24px;
            padding: 32px;
            min-height: 330px;
            color: #10132F;
        }

        .dashboard-panel h2 {
            color: #10132F;
            margin-bottom: 10px;
        }

        .dashboard-panel p {
            color: #34445B;
        }

        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E0EAF0;
            padding: 18px;
            border-radius: 14px;
        }

        hr {
            border-color: #D4E6ED;
        }

        .st-key-new_laundry_card {
            font-size: 16px !important;
        }

        .st-key-new_laundry_card h2 {
            font-size: 23px !important;
        }

        .st-key-new_laundry_card h3 {
            font-size: 20px !important;
        }

        .st-key-new_laundry_card p,
        .st-key-new_laundry_card label,
        .st-key-new_laundry_card input,
        .st-key-new_laundry_card textarea {
            font-size: 16px !important;
        }

        .st-key-new_laundry_card [data-testid="stCaptionContainer"] {
            font-size: 15px !important;
        }

        .st-key-new_laundry_card button {
            font-size: 16px !important;
        }

        .st-key-new_laundry_card,
        .st-key-new_laundry_card p,
        .st-key-new_laundry_card label,
        .st-key-new_laundry_card span,
        .st-key-new_laundry_card h1,
        .st-key-new_laundry_card h2,
        .st-key-new_laundry_card h3 {
            color: #10132F;
        }

        .st-key-new_laundry_card div[style*="background-color: #10132F"] {
            color: #FFFFFF !important;
        }

        .st-key-new_laundry_card div[style*="background-color: #10132F"] div {
            color: #FFFFFF !important;
        }

        .st-key-new_laundry_card input,
        .st-key-new_laundry_card textarea {
            color: #10132F !important;
        }

        .st-key-new_laundry_card input::placeholder,
        .st-key-new_laundry_card textarea::placeholder {
            color: #64748B !important;
            opacity: 1 !important;
        }

        .st-key-new_laundry_card .estimated-total-box {
            background-color: #10132F !important;
            border-radius: 12px;
            padding: 20px;
        }

        .st-key-new_laundry_card .estimated-total-title {
            color: #FFFFFF !important;
            font-size: 16px !important;
        }

        .st-key-new_laundry_card .estimated-total-amount {
            color: #FFFFFF !important;
            font-size: 32px !important;
            font-weight: 700 !important;
            margin: 5px 0;
        }

        .st-key-new_laundry_card .estimated-total-note {
            color: #FFFFFF !important;
            font-size: 14px !important;
        }

        .st-key-new_laundry_card [class*="st-key-choose_service_"] button[kind="primary"] {
            background-color: #168BD2 !important;
            color: #FFFFFF !important;
            border: 1px solid #168BD2 !important;
        }

        .st-key-new_laundry_card [class*="st-key-choose_service_"] button[kind="primary"]:hover {
            background-color: #10132F !important;
            color: #FFFFFF !important;
        }

        .st-key-new_laundry_card [class*="st-key-choose_service_"] button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: #10132F !important;
            border: 1px solid #168BD2 !important;
        }

        .st-key-new_laundry_card [class*="st-key-choose_service_"] button[kind="secondary"]:hover {
            background-color: #BFEAF5 !important;
            color: #10132F !important;
        }

        .st-key-new_laundry_card .st-key-confirm_laundry_order button {
            background-color: #238B57 !important;
            color: #FFFFFF !important;
            border: 1px solid #238B57 !important;
        }

        .st-key-new_laundry_card .st-key-confirm_laundry_order button:hover {
            background-color: #176B43 !important;
            color: #FFFFFF !important;
            border-color: #176B43 !important;
        }

        </style>
    """, unsafe_allow_html=True)
