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
        /* Clean, soft light-themed canvas background */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        .main .block-container {
            background: linear-gradient(180deg, #E8F1FC 0%, #EFF7F3 50%, #F8FAFC 100%) !important;
        }

        /* Hero banner */
        .ff-hero {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 16px;
            background: linear-gradient(120deg, #1E40AF 0%, #0F766E 100%);
            border: 1px solid #1E3A8A;
            border-radius: 16px;
            padding: 20px 24px;
            margin-bottom: 18px;
            box-shadow: 0 8px 20px rgba(30, 64, 175, 0.14);
        }
        .ff-hero-left {
            display: flex;
            align-items: center;
            gap: 16px;
        }
        .ff-hero-icon {
            width: 52px;
            height: 52px;
            background: rgba(255, 255, 255, 0.16);
            border: 1px solid rgba(255, 255, 255, 0.28);
            border-radius: 12px;
            padding: 8px;
            object-fit: contain;
        }
        .ff-pill {
            display: inline-block;
            background-color: #DCFCE7;
            color: #14532D;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.06em;
            padding: 3px 10px;
            border-radius: 999px;
            margin-bottom: 6px;
        }
        .ff-hero-title {
            margin: 0;
            font-size: 28px;
            font-weight: 800;
            color: #FFFFFF;
            line-height: 1.2;
        }
        .ff-hero-sub {
            margin: 4px 0 0 0;
            font-size: 14px;
            color: #E2E8F0;
        }

        /* KPI cards */
        .ff-kpi {
            background-color: #FFFFFF;
            border: 1px solid #CBD5E1;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
        }
        .ff-kpi-amber { border-top: 5px solid #D97706; }
        .ff-kpi-blue  { border-top: 5px solid #2563EB; }
        .ff-kpi-teal  { border-top: 5px solid #0D9488; }
        .ff-kpi-green { border-top: 5px solid #16A34A; }

        .ff-kpi-label {
            font-size: 13px;
            font-weight: 700;
            color: #475569;
            margin-bottom: 6px;
        }
        .ff-kpi-val {
            font-size: 30px;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.15;
        }

        /* Section cards */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 16px !important;
            padding: 8px !important;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05) !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] h2,
        [data-testid="stVerticalBlockBorderWrapper"] h3,
        [data-testid="stVerticalBlockBorderWrapper"] label,
        [data-testid="stVerticalBlockBorderWrapper"] p,
        [data-testid="stVerticalBlockBorderWrapper"] span {
            color: #0F172A !important;
        }

        .ff-card-blue {
            background-color: #EFF6FF;
            border-left: 5px solid #2563EB;
            border-radius: 10px;
            padding: 12px 14px;
            margin-bottom: 10px;
        }
        .ff-card-amber {
            background-color: #FFFBEB;
            border-left: 5px solid #D97706;
            border-radius: 10px;
            padding: 12px 14px;
            margin-bottom: 10px;
        }
        .ff-card-green {
            background-color: #F0FDF4;
            border-left: 5px solid #16A34A;
            border-radius: 10px;
            padding: 12px 14px;
            margin-bottom: 10px;
        }
        .ff-title {
            font-weight: 700;
            color: #0F172A;
            margin-bottom: 2px;
        }
        .ff-sub {
            font-size: 13px;
            color: #475569;
            margin: 0;
        }
        .ff-shift-box {
            background-color: #F0FDF4;
            border: 1px solid #BBF7D0;
            border-left: 5px solid #16A34A;
            border-radius: 12px;
            padding: 12px 14px;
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

    brand_path = _resolve_asset(ASSETS_DIR, "logo")
    brand_uri = _img_to_data_uri(brand_path)

    icon_html = f'<img src="{icon_uri}" class="ff-hero-icon" alt="Dashboard Icon" />' if icon_uri else ""
    brand_html = f'<img src="{brand_uri}" class="ff-hero-icon" alt="Brand Logo" />' if brand_uri else ""

    st.markdown(
        f"""
        <div class="ff-hero">
            <div class="ff-hero-left">
                {icon_html}
                <div>
                    <span class="ff-pill">STAFF OPERATIONS</span>
                    <h1 class="ff-hero-title">Staff Dashboard</h1>
                    <p class="ff-hero-sub">Overview of daily laundry operations, order counts, payment summaries, and current workload.</p>
                </div>
            </div>
            {brand_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    data = _fetch_staff_metrics()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="ff-kpi ff-kpi-amber"><div class="ff-kpi-label">Pending Orders</div><div class="ff-kpi-val">{data["pending_orders"]}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="ff-kpi ff-kpi-blue"><div class="ff-kpi-label">Active Workload</div><div class="ff-kpi-val">{data["in_progress"]}</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="ff-kpi ff-kpi-teal"><div class="ff-kpi-label">Ready for Pickup</div><div class="ff-kpi-val">{data["ready_for_pickup"]}</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f'<div class="ff-kpi ff-kpi-green"><div class="ff-kpi-label">Today\'s Payments</div><div class="ff-kpi-val">₱{data["today_payments"]:,.2f}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("")

    left_col, right_col = st.columns([1.35, 1])

    with left_col:
        with st.container(border=True):
            st.subheader("Daily Laundry Operations")
            st.markdown(
                """
                <div class="ff-card-amber">
                    <div class="ff-title">Pending Orders</div>
                    <p class="ff-sub">Customer orders awaiting acceptance or verification at the laundry shop.</p>
                </div>
                <div class="ff-card-blue">
                    <div class="ff-title">Receive Laundry &amp; Weight Confirmation</div>
                    <p class="ff-sub">Verify actual garment weight and finalize total pricing.</p>
                </div>
                <div class="ff-card-green">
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
                    <div class="ff-kpi-label">Awaiting Drop-off / Receive</div>
                    <div class="ff-kpi-val">{data["receive_laundry"]}</div>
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