from datetime import date, datetime, timedelta

import streamlit as st

PERIODS = [
    "All Time", "Today", "This Week", "This Month", "This Year",
    "Custom Date"
]

CSS = """<style>
[class*="st-key-pb_refresh"] button {
    height: 46px !important; border-radius: 12px !important;
    background: #2563A8 !important; border: none !important;
}
[class*="st-key-pb_refresh"] button p {
    color: #FFFFFF !important; font-weight: 800 !important;
    font-size: 16px !important;
}
[class*="st-key-pb_refresh"] button:hover {
    background: #173F73 !important; transform: translateY(-2px);
}
@media print {
    [data-testid="stSidebar"], [data-testid="stHeader"],
    [data-testid="stToolbar"], [data-testid="stSidebarCollapsedControl"],
    [data-testid="stSidebarCollapseButton"], .st-key-kc_period {
        display: none !important;
    }
    html, body, .stApp, [data-testid="stApp"],
    [data-testid="stAppViewContainer"], [data-testid="stMain"],
    [data-testid="stMainBlockContainer"], .main, section.main {
        height: auto !important; min-height: 0 !important;
        max-height: none !important; overflow: visible !important;
        position: static !important;
    }
    [data-testid="stMain"], [data-testid="stMainBlockContainer"] {
        margin-left: 0 !important; width: 100% !important;
        max-width: 100% !important; padding: 8px 16px !important;
    }
    * {
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
    }
}
</style>"""


def order_date(order):
    """The day the order was submitted, or None if it cannot be read."""

    text = str(order[9])

    for fmt, size in (("%Y-%m-%d %I:%M %p", None), ("%Y-%m-%d", 10)):
        try:
            value = text if size is None else text[:size]
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue

    return None


def filter_by_period(orders, period, today=None, custom_range=None):

    today = today or date.today()

    if period == "All Time":
        return list(orders)

    if period == "Custom Date":
        if not custom_range:
            return list(orders)
        start, end = custom_range
    elif period == "Today":
        start, end = today, today
    elif period == "This Week":
        start, end = today - timedelta(days=today.weekday()), today
    elif period == "This Month":
        start, end = today.replace(day=1), today
    elif period == "This Year":
        start, end = today.replace(month=1, day=1), today
    else:
        return list(orders)

    return [
        o for o in orders
        if order_date(o) is not None and start <= order_date(o) <= end
    ]


def render_print_button():
    button = (
        '<style>body{margin:0;font-family:"Source Sans Pro",Arial,sans-serif}'
        'button{width:100%;height:46px;border:none;border-radius:12px;'
        'background:#16A34A;color:#fff;font-size:16px;font-weight:800;'
        'cursor:pointer;transition:all .18s ease}'
        'button:hover{background:#0F7A37;transform:translateY(-2px);'
        'box-shadow:0 6px 14px rgba(22,163,74,.35)}</style>'
        '<button onclick="window.parent.print()">Print Report</button>'
    )

    try:
        st.components.v1.html(button, height=50)
    except Exception:
        st.markdown("Use your browser's Print (Ctrl + P) to print this page.")


def render(key="pb", show_print=True):
    """Draws the bar. Returns (period, custom_range, period_label)."""

    st.markdown(CSS, unsafe_allow_html=True)

    custom_range = None

    with st.container(key="kc_period"):

        if show_print:
            select_col, refresh_col, print_col = st.columns([2.6, 0.7, 0.7])
        else:
            select_col, refresh_col = st.columns([3.3, 0.7])
            print_col = None

        with select_col:
            period = st.selectbox(
                "Report Period (by date the order was submitted)",
                PERIODS,
                key=f"{key}_period"
            )

            if period == "Custom Date":

                today = date.today()
                from_col, to_col = st.columns(2)

                with from_col:
                    start_date = st.date_input(
                        "From (start date)", value=today.replace(day=1),
                        max_value=today, key=f"{key}_start"
                    )

                with to_col:
                    end_date = st.date_input(
                        "To (end date)", value=today,
                        max_value=today, key=f"{key}_end"
                    )

                if start_date > end_date:
                    start_date, end_date = end_date, start_date

                custom_range = (start_date, end_date)

        with refresh_col:
            st.markdown('<div style="height:28px"></div>',
                        unsafe_allow_html=True)
            with st.container(key=f"{key}_refresh_box"):
                with st.container(key="pb_refresh"):
                    if st.button("Refresh", key=f"{key}_refresh_btn",
                                 use_container_width=True):
                        st.rerun()

        if print_col is not None:
            with print_col:
                st.markdown('<div style="height:28px"></div>',
                            unsafe_allow_html=True)
                render_print_button()

    if period == "Custom Date" and custom_range:
        start, end = custom_range
        label = (
            f"Custom Date ({start:%b} {start.day}, {start.year} – "
            f"{end:%b} {end.day}, {end.year})"
        )
    else:
        label = period

    return period, custom_range, label