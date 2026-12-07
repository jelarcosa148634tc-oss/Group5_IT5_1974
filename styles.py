
import streamlit as st


def load_styles():

    st.markdown("""
        <style>

        @import url(
            'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap'
        );

        /* GENERAL */

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .stApp {
            background-color: #10132F;
        }

        [data-testid="stAppViewContainer"] {
            background-color: #BFEAF5;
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

        /* SIDEBAR */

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

        /* HIDE AUTOMATIC NAVIGATION */

        [data-testid="stSidebarNav"] {
            display: none;
        }

        /* NAVIGATION */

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

        /* DASHBOARD PANEL */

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

        /* METRIC CARDS */

        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E0EAF0;
            padding: 18px;
            border-radius: 14px;
        }

        /* BUTTONS */

        div.stButton > button {
            background-color: #10132F;
            color: #FFFFFF;
            border-radius: 9px;
            border: none;
            font-weight: 600;
            padding: 10px 18px;
        }

        div.stButton > button:hover {
            background-color: #168BD2;
            color: #FFFFFF;
        }

        /* DIVIDERS */

        hr {
            border-color: #D4E6ED;
        }

        </style>
    """, unsafe_allow_html=True)
