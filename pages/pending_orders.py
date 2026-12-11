import base64
from pathlib import Path
from PIL import Image, UnidentifiedImageError
import streamlit as st
from database import get_orders
from styles import load_styles

ASSETS_DIR = Path("assets")
ICON_DIR = ASSETS_DIR / "icons"
PENDING_STATUS = "Online Order Submitted"
LOGO_CANDIDATES = ("logo", "freshfold_logo", "brand_logo", "freshfold")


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


def _resolve_logo(directory: Path) -> Path | None:
    for stem in LOGO_CANDIDATES:
        found = _resolve_asset(directory, stem)
        if found:
            return found

    if directory.exists() and directory.is_dir():
        for file_path in sorted(directory.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                if "logo" in file_path.stem.lower() or "freshfold" in file_path.stem.lower():
                    if _is_valid_image(file_path):
                        return file_path
    return None


def _img_to_data_uri(path: Path | None) -> str:
    if not path or not _is_valid_image(path):
        return ""
    ext = path.suffix.lower()
    if ext in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    elif ext == ".webp":
        mime = "image/webp"
    else:
        mime = "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def _inject_styles():
    st.markdown(
        """
        <style>
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        .main .block-container {
            background: linear-gradient(180deg, #E8F1FC 0%, #EFF7F3 50%, #F8FAFC 100%) !important;
        }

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
            flex-shrink: 0;
        }
        .ff-hero-logo {
            width: 66px;
            height: 66px;
            background: #FFFFFF;
            border: 2px solid rgba(255, 255, 255, 0.85);
            border-radius: 14px;
            padding: 6px;
            object-fit: contain;
            flex-shrink: 0;
        }
        .ff-pill {
            display: inline-block;
            background-color: #FEF3C7;
            color: #92400E;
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

        .ff-kpi {
            background-color: #FFFFFF;
            border: 1px solid #CBD5E1;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
        }
        .ff-kpi-amber { border-top: 5px solid #D97706; }
        .ff-kpi-blue  { border-top: 5px solid #2563EB; }
        .ff-kpi-green { border-top: 5px solid #16A34A; }

        .ff-kpi-label {
            font-size: 13px;
            font-weight: 700;
            color: #475569;
            margin-bottom: 6px;
        }
        .ff-kpi-val {
            font-size: 28px;
            font-weight: 800;
            color: #0F172A;
            line-height: 1.15;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 16px !important;
            padding: 12px 16px !important;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05) !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] h2,
        [data-testid="stVerticalBlockBorderWrapper"] h3,
        [data-testid="stVerticalBlockBorderWrapper"] label,
        [data-testid="stVerticalBlockBorderWrapper"] p,
        [data-testid="stVerticalBlockBorderWrapper"] span {
            color: #0F172A !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render():
    load_styles()
    _inject_styles()

    icon_path = _resolve_asset(ICON_DIR, "preorder") or _resolve_asset(ICON_DIR, "data")
    icon_uri = _img_to_data_uri(icon_path)

    brand_path = _resolve_logo(ASSETS_DIR)
    brand_uri = _img_to_data_uri(brand_path)

    icon_html = f'<img src="{icon_uri}" class="ff-hero-icon" alt="Pending Orders Icon" />' if icon_uri else ""
    brand_html = f'<img src="{brand_uri}" class="ff-hero-logo" alt="FreshFold Logo" />' if brand_uri else ""

    st.markdown(
        f"""
        <div class="ff-hero">
            <div class="ff-hero-left">
                {icon_html}
                <div>
                    <span class="ff-pill">STAFF OPERATIONS</span>
                    <h1 class="ff-hero-title">Pending Laundry Orders</h1>
                    <p class="ff-hero-sub">View customer orders that have been submitted online and are waiting for laundry drop-off.</p>
                </div>
            </div>
            {brand_html}
        </div>
        """,
        unsafe_allow_html=True,
    )

    orders = get_orders() or []
    pending_orders = [
        order for order in orders
        if len(order) > 10 and order[10] == PENDING_STATUS
    ]

    total_est_kg = sum(float(order[5] or 0) for order in pending_orders if len(order) > 5)
    total_est_amount = sum(float(order[7] or 0) for order in pending_orders if len(order) > 7)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f'<div class="ff-kpi ff-kpi-amber"><div class="ff-kpi-label">Pending Orders</div><div class="ff-kpi-val">{len(pending_orders)}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="ff-kpi ff-kpi-blue"><div class="ff-kpi-label">Estimated Weight</div><div class="ff-kpi-val">{total_est_kg:.1f} kg</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="ff-kpi ff-kpi-green"><div class="ff-kpi-label">Estimated Amount</div><div class="ff-kpi-val">₱{total_est_amount:,.2f}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("")

    if not pending_orders:
        st.success("There are no pending orders right now.")
        return

    search_query = st.text_input(
        "Search pending orders",
        placeholder="Filter by Order ID (e.g., FF-0001), customer name, contact, or service...",
        key="pending_orders_search",
    ).strip().lower()

    if search_query:
        filtered_orders = []
        for order in pending_orders:
            order_code = f"ff-{int(order[0]):04d}".lower()
            haystack = " ".join([
                order_code,
                str(order[0] or ""),
                str(order[1] or ""),
                str(order[2] or ""),
                str(order[4] or ""),
                str(order[8] or ""),
            ]).lower()
            if search_query in haystack:
                filtered_orders.append(order)
    else:
        filtered_orders = pending_orders

    if not filtered_orders:
        st.info("No matching pending orders found.")
        return

    for order in filtered_orders:
        order_id = order[0]
        customer_name = order[1]
        contact = order[2]
        service_name = order[4]
        estimated_kg = float(order[5] or 0)
        notes = order[8]
        created_at = order[9]

        with st.container(border=True):
            st.subheader(f"FF-{int(order_id):04d}")
            st.caption(f"Submitted: {created_at}")

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Customer Name**")
                st.write(customer_name or "Not provided")

                st.write("**Contact Information**")
                st.write(contact or "Not provided")

            with col2:
                st.write("**Laundry Service**")
                st.write(service_name or "Not provided")

                st.write("**Estimated Weight**")
                st.write(f"{estimated_kg:.1f} kg")

            if notes:
                st.write("**Special Instructions**")
                st.info(notes)

            st.warning("Waiting for customer to bring laundry to the shop.")