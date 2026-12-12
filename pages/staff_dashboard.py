import base64
from pathlib import Path
import sqlite3
from PIL import Image, UnidentifiedImageError
import streamlit as st
from styles import load_styles

DB_PATH = "laundry.db"
ASSETS_DIR = Path("assets")
ICON_DIR = ASSETS_DIR / "icons"


def _is_valid_image(path: Path) -> bool:
    if not path.exists() or not path.is_file():
        return False
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except (UnidentifiedImageError, OSError, Exception):
        return False


def _resolve_asset(directory: Path, stem: str) -> Path | None:
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        candidate = directory / f"{stem}{ext}"
        if _is_valid_image(candidate):
            return candidate
    exact = directory / stem
    if _is_valid_image(exact):
        return exact
    return None


def _img_to_data_uri(path: Path | None) -> str:
    if not path or not _is_valid_image(path):
        return ""
    mime = "image/png" if path.suffix.lower() != ".jpg" else "image/jpeg"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def _sprout_badge_uri() -> str:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120">'
        '<rect x="6" y="6" width="108" height="108" rx="26" fill="#A3B899" stroke="#7E9674" stroke-width="3"/>'
        '<path d="M60 24 C60 14, 48 12, 46 20 C52 22, 56 23, 60 24 Z" fill="#7FA36E" stroke="#4D6643" stroke-width="2"/>'
        '<path d="M60 24 C62 13, 75 13, 75 21 C69 23, 64 23, 60 24 Z" fill="#8FB37D" stroke="#4D6643" stroke-width="2"/>'
        '<path d="M36 46 L28 30 L45 39 Z" fill="#FBF7EE" stroke="#8C7F6A" stroke-width="2.4" stroke-linejoin="round"/>'
        '<path d="M84 46 L92 30 L75 39 Z" fill="#FBF7EE" stroke="#8C7F6A" stroke-width="2.4" stroke-linejoin="round"/>'
        '<path d="M32 63 C32 39, 45 31, 60 31 C75 31, 88 39, 88 63 C88 84, 80 95, 60 95 C40 95, 32 84, 32 63 Z" fill="#FBF7EE" stroke="#8C7F6A" stroke-width="2.6"/>'
        '<circle cx="50" cy="61" r="3.2" fill="#2E3A2A"/>'
        '<circle cx="70" cy="61" r="3.2" fill="#2E3A2A"/>'
        '<path d="M55 67 Q60 72 65 67" fill="none" stroke="#2E3A2A" stroke-width="2.5" stroke-linecap="round"/>'
        '<line x1="38" y1="62" x2="44" y2="63" stroke="#7FA36E" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="39" y1="68" x2="44" y2="67" stroke="#7FA36E" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="76" y1="63" x2="82" y2="62" stroke="#7FA36E" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="76" y1="67" x2="81" y2="68" stroke="#7FA36E" stroke-width="2.2" stroke-linecap="round"/>'
        '</svg>'
    )
    return "data:image/svg+xml;utf8," + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E").replace('"', "%22").replace(" ", "%20")


def _fetch_staff_metrics(db_path: str = DB_PATH) -> dict:
    metrics = {
        "pending_orders": 0,
        "receive_laundry": 0,
        "in_progress": 0,
        "ready_for_pickup": 0,
        "today_payments": 0.0,
    }
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = {row[0] for row in cursor.fetchall()}

            if "orders" in tables:
                cursor.execute(
                    "SELECT COUNT(*) FROM orders WHERE LOWER(status) LIKE '%pending%'"
                )
                metrics["pending_orders"] = cursor.fetchone()[0] or 0

                cursor.execute(
                    "SELECT COUNT(*) FROM orders WHERE LOWER(status) LIKE '%receive%'"
                )
                metrics["receive_laundry"] = cursor.fetchone()[0] or 0

                cursor.execute(
                    "SELECT COUNT(*) FROM orders WHERE LOWER(status) IN ('washing', 'drying', 'folding', 'in progress')"
                )
                metrics["in_progress"] = cursor.fetchone()[0] or 0

                cursor.execute(
                    "SELECT COUNT(*) FROM orders WHERE LOWER(status) LIKE '%ready%'"
                )
                metrics["ready_for_pickup"] = cursor.fetchone()[0] or 0

            if "payments" in tables:
                cursor.execute(
                    "SELECT COALESCE(SUM(amount), 0) FROM payments WHERE DATE(created_at) = DATE('now', 'localtime')"
                )
                metrics["today_payments"] = float(cursor.fetchone()[0] or 0.0)
    except sqlite3.Error:
        pass

    return metrics


def _inject_colors():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700;9..144,800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        /* Clean solid sage-green canvas without repeating pattern */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        .main .block-container {
            background-color: #A3B899 !important;
            background-image: none !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }

        /* Clean sage-cream sidebar without border lines */
        section[data-testid="stSidebar"],
        [data-testid="stSidebar"],
        [data-testid="stSidebar"] > div,
        [data-testid="stSidebar"] > div:first-child,
        [data-testid="stSidebarContent"],
        [data-testid="stSidebarUserContent"] {
            background-color: #E5EFE0 !important;
            background-image: none !important;
            border: none !important;
            border-right: none !important;
            box-shadow: none !important;
        }
        [data-testid="stSidebar"] * {
            color: #243321 !important;
        }

        /* Hero card matching payments aesthetic */
        .ff-hero {
            background-color: #FBF7EE;
            border: 1.5px solid #C8D4C0;
            border-radius: 22px;
            padding: 24px 28px;
            margin-bottom: 18px;
            box-shadow: 0 8px 20px rgba(45, 64, 41, 0.12);
        }
        .ff-hero-top {
            display: flex;
            align-items: flex-start;
            justify-content: space-between;
            gap: 18px;
        }
        .ff-hero-left {
            display: flex;
            align-items: flex-start;
            gap: 18px;
        }
        .ff-hero-icon-box {
            width: 68px;
            height: 68px;
            min-width: 68px;
            background-color: #EEF5EA;
            border: 1.5px solid #B5C7AC;
            border-radius: 18px;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .ff-hero-icon {
            width: 38px;
            height: 38px;
            object-fit: contain;
        }
        .ff-sprout-tile {
            width: 66px;
            height: 66px;
            min-width: 66px;
            border-radius: 18px;
            overflow: hidden;
            box-shadow: 0 4px 10px rgba(45, 64, 41, 0.14);
        }
        .ff-sprout-tile img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }
        .ff-pill {
            display: inline-block;
            background-color: #DCEAD4;
            color: #354F30;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.06em;
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .ff-hero-title {
            margin: 0;
            font-family: 'Fraunces', serif !important;
            font-size: 32px;
            font-weight: 800;
            color: #1F2B1D;
            line-height: 1.15;
        }
        .ff-hero-sub {
            margin: 6px 0 0 0;
            font-size: 14px;
            color: #556452;
        }
        .ff-divider {
            border: none;
            border-top: 1.5px dashed #C7D3BF;
            margin: 18px 0;
        }
        .ff-steps-row {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 14px;
        }
        .ff-step-pill {
            display: flex;
            align-items: center;
            gap: 12px;
            background-color: #F4EFE4;
            border: 1px solid #D3DEC9;
            border-radius: 999px;
            padding: 10px 16px;
            font-size: 13px;
            font-weight: 700;
            color: #243321;
        }
        .ff-step-num {
            width: 26px;
            height: 26px;
            min-width: 26px;
            border-radius: 999px;
            background-color: #5D7A56;
            color: #FFFFFF;
            font-size: 12px;
            font-weight: 800;
            display: flex;
            align-items: center;
            justify-content: center;
        }

        /* Metric cards matching payments aesthetic */
        .ff-kpi {
            background-color: #FBF7EE;
            border: 1.5px solid #C8D4C0;
            border-radius: 20px;
            padding: 20px 22px;
            box-shadow: 0 6px 16px rgba(45, 64, 41, 0.10);
        }
        .ff-kpi-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            margin-bottom: 12px;
        }
        .ff-kpi-label {
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #556452;
        }
        .ff-kpi-tag {
            background-color: #DCEAD4;
            color: #354F30;
            font-size: 11px;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 999px;
        }
        .ff-kpi-val {
            font-family: 'Fraunces', serif !important;
            font-size: 30px;
            font-weight: 800;
            color: #1F2B1D;
            line-height: 1.15;
            margin-bottom: 6px;
        }
        .ff-kpi-sub {
            font-size: 12.5px;
            color: #5E6E5B;
            margin: 0;
        }

        /* Section cards */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FBF7EE !important;
            border: 1.5px solid #C8D4C0 !important;
            border-radius: 20px !important;
            padding: 12px !important;
            box-shadow: 0 6px 16px rgba(45, 64, 41, 0.10) !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] h2,
        [data-testid="stVerticalBlockBorderWrapper"] h3,
        [data-testid="stVerticalBlockBorderWrapper"] label,
        [data-testid="stVerticalBlockBorderWrapper"] p,
        [data-testid="stVerticalBlockBorderWrapper"] span {
            color: #1F2B1D !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] h2,
        [data-testid="stVerticalBlockBorderWrapper"] h3 {
            font-family: 'Fraunces', serif !important;
        }

        .ff-op-item {
            background-color: #F4EFE4;
            border: 1px solid #D3DEC9;
            border-left: 5px solid #5D7A56;
            border-radius: 14px;
            padding: 12px 15px;
            margin-bottom: 10px;
        }
        .ff-title {
            font-weight: 700;
            color: #1F2B1D;
            margin-bottom: 2px;
        }
        .ff-sub {
            font-size: 13px;
            color: #556452;
            margin: 0;
        }
        .ff-shift-box {
            background-color: #EEF5EA;
            border: 1px solid #C5D6BC;
            border-radius: 16px;
            padding: 16px 18px;
            margin-bottom: 14px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_staff_dashboard():
    load_styles()
    _inject_colors()

    icon_path = ICON_DIR / "data.png"
    if not _is_valid_image(icon_path):
        icon_path = _resolve_asset(ICON_DIR, "data")
    icon_uri = _img_to_data_uri(icon_path)
    sprout_uri = _sprout_badge_uri()

    icon_html = (
        f'<div class="ff-hero-icon-box"><img src="{icon_uri}" class="ff-hero-icon" alt="Dashboard Icon" /></div>'
        if icon_uri
        else ""
    )
    sprout_html = f'<div class="ff-sprout-tile"><img src="{sprout_uri}" alt="Sprout Mascot" /></div>'

    st.markdown(
        f"""
        <div class="ff-hero">
            <div class="ff-hero-top">
                <div class="ff-hero-left">
                    {icon_html}
                    <div>
                        <span class="ff-pill">FRESHFLD OPERATIONS &bull; SPROUT OVERVIEW</span>
                        <h1 class="ff-hero-title">Staff Dashboard</h1>
                        <p class="ff-hero-sub">Overview of daily laundry operations, order counts, payment summaries, and current workload.</p>
                    </div>
                </div>
                {sprout_html}
            </div>
            <hr class="ff-divider" />
            <div class="ff-steps-row">
                <div class="ff-step-pill"><span class="ff-step-num">1</span><span>Review pending &amp; drop-offs</span></div>
                <div class="ff-step-pill"><span class="ff-step-num">2</span><span>Track active &amp; pickup orders</span></div>
                <div class="ff-step-pill"><span class="ff-step-num">3</span><span>Check payments &amp; shift tasks</span></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    data = _fetch_staff_metrics()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f"""
            <div class="ff-kpi">
                <div class="ff-kpi-top"><span class="ff-kpi-label">Pending Orders</span><span class="ff-kpi-tag">Queue</span></div>
                <div class="ff-kpi-val">{data["pending_orders"]}</div>
                <p class="ff-kpi-sub">Orders awaiting shop verification</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""
            <div class="ff-kpi">
                <div class="ff-kpi-top"><span class="ff-kpi-label">Active Workload</span><span class="ff-kpi-tag">In Wash</span></div>
                <div class="ff-kpi-val">{data["in_progress"]}</div>
                <p class="ff-kpi-sub">Batches currently being processed</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""
            <div class="ff-kpi">
                <div class="ff-kpi-top"><span class="ff-kpi-label">Ready for Pickup</span><span class="ff-kpi-tag">Pickup</span></div>
                <div class="ff-kpi-val">{data["ready_for_pickup"]}</div>
                <p class="ff-kpi-sub">Waiting for customer claim</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f"""
            <div class="ff-kpi">
                <div class="ff-kpi-top"><span class="ff-kpi-label">Today's Payments</span><span class="ff-kpi-tag">Today</span></div>
                <div class="ff-kpi-val">\u20b1{data["today_payments"]:,.2f}</div>
                <p class="ff-kpi-sub">Recorded payments for today</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("")

    left_col, right_col = st.columns([1.35, 1])

    with left_col:
        with st.container(border=True):
            st.subheader("Daily Laundry Operations")
            st.markdown(
                """
                <div class="ff-op-item">
                    <div class="ff-title">Pending Orders</div>
                    <p class="ff-sub">Customer orders awaiting acceptance or verification at the laundry shop.</p>
                </div>
                <div class="ff-op-item">
                    <div class="ff-title">Receive Laundry &amp; Weight Confirmation</div>
                    <p class="ff-sub">Verify actual garment weight and finalize total pricing.</p>
                </div>
                <div class="ff-op-item">
                    <div class="ff-title">Payments &amp; Order Progress</div>
                    <p class="ff-sub">Record payments, payment method, and change; update order status through Ready for Pickup and Completed.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with right_col:
        with st.container(border=True):
            st.subheader("Workload & Shift Summary")
            st.markdown(
                f"""
                <div class="ff-shift-box">
                    <div class="ff-kpi-top"><span class="ff-kpi-label">Awaiting Drop-off / Receive</span><span class="ff-kpi-tag">Drop-off</span></div>
                    <div class="ff-kpi-val">{data["receive_laundry"]}</div>
                    <p class="ff-kpi-sub">Laundry batches ready for weighing</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("**Current Shift Tasks**")
            st.checkbox("Review incoming pending orders", key="staff_task_pending")
            st.checkbox("Verify actual weights and final totals", key="staff_task_weight")
            st.checkbox("Record customer payments and change", key="staff_task_payment")
            st.checkbox("Update orders ready for pickup or completed", key="staff_task_status")


def render():
    render_staff_dashboard()


if __name__ == "__main__":
    st.set_page_config(page_title="Staff Dashboard", layout="wide")
    render()
