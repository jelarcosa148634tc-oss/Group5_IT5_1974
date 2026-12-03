import streamlit as st


def load_styles():

    st.markdown("""
        <style>

        @import url(
            'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap'
        );

        /* GENERAL */

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .stApp {
            background-color: #E6F1FA !important;
        }

        h1, h2, h3 {
            font-family: 'Manrope', sans-serif;
            color: #092342 !important;
            letter-spacing: -0.02em;
        }

        /* HIDE AUTOMATIC STREAMLIT NAVIGATION */

        [data-testid="stSidebarNav"] {
            display: none;
        }

        /* SIDEBAR */

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #D5E6F5 0%, #EBF3FA 100%) !important;
            border-right: 1px solid #BDD6EC;
        }

        [data-testid="stSidebar"] * {
            color: #0F294A;
        }

        /* SIDEBAR NAVIGATION */

        [data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 8px;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label {
            background-color: rgba(255, 255, 255, 0.45);
            padding: 10px 14px;
            border-radius: 12px;
            border: 1px solid transparent;
            transition: 0.2s ease;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background-color: #FFFFFF;
            border-color: #7DD3FC;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
            background: linear-gradient(90deg, #BCEAF3 0%, #DFF6FA 100%) !important;
            border: 1.5px solid #22B8CF !important;
            box-shadow: 0 4px 12px rgba(0, 150, 199, 0.16);
            color: #092342 !important;
            font-weight: 700;
        }

        /* HERO SECTION */

        .hero {
            background: linear-gradient(135deg, #092342 0%, #113866 65%, #1D5BA3 100%);
            padding: 36px 42px;
            border-radius: 18px;
            color: white;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 12px 28px rgba(9, 35, 66, 0.18);
        }

        .hero h1 {
            color: #FFFFFF !important;
            font-size: 2.2rem;
            margin-bottom: 6px;
        }

        .hero p {
            color: #D0E2F5;
            margin: 0;
        }

        /* METRIC CARDS */

        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1.5px solid #BDD6EC;
            border-top: 4px solid #168BD2;
            padding: 20px;
            border-radius: 16px;
            box-shadow: 0 6px 16px rgba(15, 40, 70, 0.06);
        }

        div[data-testid="stMetricLabel"] {
            color: #475569;
            font-weight: 600;
        }

        div[data-testid="stMetricValue"] {
            color: #092342;
        }

        /* CONTENT CARDS */

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border-radius: 16px;
            border: 1px solid #BDD6EC;
            box-shadow: 0 4px 14px rgba(15, 40, 70, 0.05);
        }

        /* BUTTONS */

        div.stButton > button {
            background-color: #168BD2;
            color: white;
            border: none;
            border-radius: 10px;
            padding: 10px 18px;
            font-weight: 600;
        }

        div.stButton > button:hover {
            background-color: #106EAB;
            color: white;
        }

        /* INPUTS */

        input, textarea {
            border-radius: 9px !important;
        }

        /* DIVIDERS */

        hr {
            border-color: #DCE7F2;
        }

        </style>
    """, unsafe_allow_html=True)