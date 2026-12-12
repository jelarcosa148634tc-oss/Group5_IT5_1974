import base64
import html
from pathlib import Path
from PIL import Image, UnidentifiedImageError
import streamlit as st
from database import get_orders, get_services, receive_laundry
from styles import load_styles

ASSETS_DIR = Path("assets")
ICON_DIR = ASSETS_DIR / "icons"
PENDING_STATUS = "Online Order Submitted"
LOGO_CANDIDATES = ("logo", "freshfold_logo", "brand_logo", "freshfold")
ICON_CANDIDATES = ("shopping", "receive", "received", "scale", "weigh", "box", "preorder", "data")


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


def _resolve_icon(directory: Path) -> Path | None:
    for stem in ICON_CANDIDATES:
        found = _resolve_asset(directory, stem)
        if found:
            return found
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
        @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700;9..144,800;9..144,900&family=Oswald:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        .main .block-container {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
            background-color: #FAF6F0 !important;
            color: #231815 !important;
        }

        .main .block-container {
            max-width: 1220px !important;
            padding-top: 1.4rem !important;
            padding-bottom: 3rem !important;
        }

        .ed-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 10px 0 16px 0;
            border-bottom: 1.5px solid #231815;
            margin-bottom: 22px;
        }
        .ed-brand-wrap {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .ed-brand-name {
            font-family: 'Oswald', sans-serif;
            font-size: 20px;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: #231815;
        }
        .ed-pill-tag {
            background: #E85D4A;
            color: #FFFFFF;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            padding: 5px 12px;
            border-radius: 999px;
        }

        .ed-hero {
            display: grid;
            grid-template-columns: 1.35fr 0.85fr;
            gap: 20px;
            align-items: stretch;
            margin-bottom: 22px;
        }
        .ed-hero-left {
            background: #F4ECE1;
            border: 1.5px solid #E5D9C7;
            border-radius: 20px;
            padding: 26px 28px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }
        .ed-kicker {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #9A3412;
            background: #FDE8E2;
            padding: 5px 12px;
            border-radius: 999px;
            width: fit-content;
            margin-bottom: 12px;
        }
        .ed-display-title {
            font-family: 'Fraunces', Georgia, serif;
            font-size: 38px;
            font-weight: 900;
            line-height: 1.03;
            letter-spacing: -0.03em;
            color: #231815;
            text-transform: uppercase;
            margin: 0 0 12px 0;
        }
        .ed-display-title span.coral {
            color: #E85D4A;
        }
        .ed-hero-copy {
            font-size: 14px;
            line-height: 1.5;
            color: #574943;
            margin: 0 0 18px 0;
        }
        .ed-stat-row {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 10px;
            padding-top: 14px;
            border-top: 1px solid #DFD2C0;
        }
        .ed-mini-stat {
            background: #FAF6F0;
            border: 1px solid #E5D9C7;
            border-radius: 12px;
            padding: 10px 12px;
        }
        .ed-mini-lbl {
            font-size: 10px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #7C6A62;
        }
        .ed-mini-val {
            font-family: 'Oswald', sans-serif;
            font-size: 22px;
            font-weight: 700;
            color: #231815;
            margin-top: 2px;
        }

        .ed-hero-right {
            background: #FCEAE4;
            border: 1.5px solid #F2CFC4;
            border-radius: 20px;
            padding: 22px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            align-items: center;
            text-align: center;
        }
        .ed-visual-stage {
            width: 100%;
            background: #FFFFFF;
            border: 1.5px solid #EAD8CE;
            border-radius: 16px;
            padding: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 18px;
            min-height: 145px;
        }
        .ed-showcase-icon {
            width: 84px;
            height: 84px;
            object-fit: contain;
        }
        .ed-showcase-logo {
            width: 84px;
            height: 84px;
            object-fit: contain;
            border-radius: 14px;
            background: #FAF6F0;
            padding: 6px;
            border: 1px solid #E5D9C7;
        }
        .ed-caption-badge {
            margin-top: 12px;
            background: #E85D4A;
            color: #FFFFFF;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            padding: 6px 14px;
            border-radius: 999px;
        }
        .ed-caption-sub {
            margin-top: 8px;
            font-size: 12.5px;
            font-weight: 600;
            color: #4A352F;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF !important;
            border: 1.5px solid #E5D9C7 !important;
            border-radius: 18px !important;
            padding: 20px 22px !important;
            box-shadow: 0 8px 24px rgba(35, 24, 21, 0.04) !important;
        }

        .ed-sec-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 12px;
            margin-bottom: 14px;
            border-bottom: 1.5px solid #F2EAE0;
        }
        .ed-sec-heading {
            font-family: 'Fraunces', Georgia, serif;
            font-size: 20px;
            font-weight: 800;
            color: #231815;
            margin: 0;
        }
        .ed-sec-badge {
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            background: #F4ECE1;
            color: #231815;
            padding: 4px 10px;
            border-radius: 999px;
        }

        .ed-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
        }
        .ed-cell {
            background: #FAF6F0;
            border: 1px solid #ECE2D5;
            border-radius: 12px;
            padding: 11px 13px;
        }
        .ed-cell-k {
            font-size: 10px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #7C6A62;
            margin-bottom: 3px;
        }
        .ed-cell-v {
            font-size: 14px;
            font-weight: 700;
            color: #231815;
            word-break: break-word;
        }

        .ed-note {
            margin-top: 12px;
            background: #FFF7ED;
            border: 1px solid #FED7AA;
            border-left: 4px solid #E85D4A;
            border-radius: 10px;
            padding: 11px 14px;
            font-size: 13px;
            color: #7C2D12;
        }

        .ed-bill-card {
            background: #FAF6F0;
            border: 1.5px solid #E5D9C7;
            border-radius: 16px;
            padding: 16px 18px;
            margin: 14px 0 16px 0;
        }
        .ed-bill-row {
            display: flex;
            justify-content: space-between;
            font-size: 13.5px;
            color: #574943;
            padding: 6px 0;
        }
        .ed-bill-row strong {
            color: #231815;
            font-weight: 700;
        }
        .ed-bill-divider {
            border-top: 1.5px dashed #D6C7B2;
            margin: 10px 0;
        }
        .ed-bill-total {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
        }
        .ed-bill-total-lbl {
            font-family: 'Oswald', sans-serif;
            font-size: 15px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #231815;
        }
        .ed-bill-total-val {
            font-family: 'Fraunces', Georgia, serif;
            font-size: 32px;
            font-weight: 900;
            color: #E85D4A;
            letter-spacing: -0.02em;
        }

        .ed-empty {
            background: #FFFFFF;
            border: 1.5px solid #E5D9C7;
            border-radius: 20px;
            padding: 42px 24px;
            text-align: center;
        }

        div.stButton > button[kind="primary"] {
            background-color: #E85D4A !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 999px !important;
            padding: 0.72rem 1.5rem !important;
            font-weight: 800 !important;
            font-size: 14px !important;
            letter-spacing: 0.03em !important;
            text-transform: uppercase !important;
            box-shadow: 0 8px 20px rgba(232, 93, 74, 0.28) !important;
        }
        div.stButton > button[kind="primary"]:hover {
            background-color: #D14937 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render():
    load_styles()
    _inject_styles()

    icon_path = _resolve_icon(ICON_DIR)
    icon_uri = _img_to_data_uri(icon_path)

    brand_path = _resolve_logo(ASSETS_DIR)
    brand_uri = _img_to_data_uri(brand_path)

    orders = get_orders() or []
    pending_orders = [
        order for order in orders
        if len(order) > 10 and order[10] == PENDING_STATUS
    ]
    total_est_kg = sum(float(order[5] or 0) for order in pending_orders if len(order) > 5)

    top_logo_html = (
        f'<img src="{brand_uri}" style="height:34px;width:auto;object-fit:contain;" alt="FreshFold" />'
        if brand_uri
        else ""
    )

    st.markdown(
        f"""
        <div class="ed-nav">
            <div class="ed-brand-wrap">
                {top_logo_html}
                <span class="ed-brand-name">FreshFold Studio</span>
            </div>
            <span class="ed-pill-tag">Counter Intake &bull; Weigh &amp; Bill</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    visual_items = []
    if icon_uri:
        visual_items.append(f'<img src="{icon_uri}" class="ed-showcase-icon" alt="Receive Laundry Icon" />')
    if brand_uri:
        visual_items.append(f'<img src="{brand_uri}" class="ed-showcase-logo" alt="FreshFold Brand Logo" />')
    if not visual_items:
        visual_items.append('<div style="font-family:Oswald,sans-serif;font-size:22px;color:#231815;">FRESHFOLD</div>')

    st.markdown(
        f"""
        <div class="ed-hero">
            <div class="ed-hero-left">
                <div>
                    <div class="ed-kicker">Fresh Fold In Every Load</div>
                    <h1 class="ed-display-title">Receive Laundry, <span class="coral">Crafted Care</span></h1>
                    <p class="ed-hero-copy">Verify customer drop-offs, weigh garments accurately on the counter scale, and calculate the final service total with clarity.</p>
                </div>
                <div class="ed-stat-row">
                    <div class="ed-mini-stat">
                        <div class="ed-mini-lbl">Waiting Queue</div>
                        <div class="ed-mini-val">{len(pending_orders)} Orders</div>
                    </div>
                    <div class="ed-mini-stat">
                        <div class="ed-mini-lbl">Est. Weight</div>
                        <div class="ed-mini-val">{total_est_kg:.1f} kg</div>
                    </div>
                    <div class="ed-mini-stat">
                        <div class="ed-mini-lbl">Counter Step</div>
                        <div class="ed-mini-val">Weigh &amp; Bill</div>
                    </div>
                </div>
            </div>
            <div class="ed-hero-right">
                <div class="ed-visual-stage">
                    {"".join(visual_items)}
                </div>
                <div class="ed-caption-badge">Drop-Off Verification</div>
                <div class="ed-caption-sub">Inspect items &bull; Confirm actual kg &bull; Finalize charge</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not pending_orders:
        st.markdown(
            """
            <div class="ed-empty">
                <div style="font-family:'Fraunces',serif;font-size:22px;font-weight:800;color:#231815;margin-bottom:6px;">
                    No Orders Waiting for Drop-Off
                </div>
                <div style="font-size:13.5px;color:#6E5D56;">
                    There are currently no submitted online orders pending physical intake at the shop.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    left_col, right_col = st.columns([1.15, 1.0], gap="large")

    with left_col:
        with st.container(border=True):
            st.markdown(
                """
                <div class="ed-sec-top">
                    <h3 class="ed-sec-heading">Customer Queue</h3>
                    <span class="ed-sec-badge">01 &bull; Select</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            search_query = st.text_input(
                "Find order",
                placeholder="Search by FF-0001, customer name, contact, or service...",
                key="receive_laundry_search",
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
                st.info("No matching orders waiting for drop-off.")
                return

            selected_order = st.selectbox(
                "Orders awaiting drop-off",
                filtered_orders,
                format_func=lambda order: (
                    f"FF-{int(order[0]):04d}  |  {order[1]}  |  "
                    f"{order[4]}  |  Est: {float(order[5] or 0):.1f} kg"
                ),
            )

        st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                """
                <div class="ed-sec-top">
                    <h3 class="ed-sec-heading">Order Ledger</h3>
                    <span class="ed-sec-badge">Details</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            ref_code = f"FF-{int(selected_order[0]):04d}"
            cust_name = html.escape(str(selected_order[1] or "Not provided"))
            cust_contact = html.escape(str(selected_order[2] or "Not provided"))
            service_label = html.escape(str(selected_order[4] or "Not provided"))
            est_weight = float(selected_order[5] or 0)
            submitted_at = html.escape(str(selected_order[9] or "—"))

            st.markdown(
                f"""
                <div class="ed-grid">
                    <div class="ed-cell">
                        <div class="ed-cell-k">Order Code</div>
                        <div class="ed-cell-v">{ref_code}</div>
                    </div>
                    <div class="ed-cell">
                        <div class="ed-cell-k">Submitted</div>
                        <div class="ed-cell-v">{submitted_at}</div>
                    </div>
                    <div class="ed-cell">
                        <div class="ed-cell-k">Customer Name</div>
                        <div class="ed-cell-v">{cust_name}</div>
                    </div>
                    <div class="ed-cell">
                        <div class="ed-cell-k">Contact Info</div>
                        <div class="ed-cell-v">{cust_contact}</div>
                    </div>
                    <div class="ed-cell">
                        <div class="ed-cell-k">Service Type</div>
                        <div class="ed-cell-v">{service_label}</div>
                    </div>
                    <div class="ed-cell">
                        <div class="ed-cell-k">Estimated Weight</div>
                        <div class="ed-cell-v">{est_weight:.1f} kg</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if selected_order[8]:
                safe_notes = html.escape(str(selected_order[8]))
                st.markdown(
                    f'<div class="ed-note"><strong>Special Instructions:</strong> {safe_notes}</div>',
                    unsafe_allow_html=True,
                )

    with right_col:
        with st.container(border=True):
            st.markdown(
                """
                <div class="ed-sec-top">
                    <h3 class="ed-sec-heading">Scale &amp; Final Charge</h3>
                    <span class="ed-sec-badge">02 &bull; Confirm</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            default_weight = max(0.1, float(selected_order[5] or 0.1))
            actual_weight = st.number_input(
                "Actual Laundry Weight (kg)",
                min_value=0.1,
                max_value=100.0,
                value=default_weight,
                step=0.1,
            )

            services = get_services() or []
            service_price = next(
                (
                    float(service[3])
                    for service in services
                    if len(service) > 3 and service[0] == selected_order[3]
                ),
                None,
            )

            if service_price is None:
                st.error("The original service is no longer available.")
                return

            final_amount = actual_weight * service_price
            weight_diff = actual_weight - est_weight
            diff_note = f" ({weight_diff:+.1f} kg)" if abs(weight_diff) >= 0.05 else " (on target)"

            st.markdown(
                f"""
                <div class="ed-bill-card">
                    <div class="ed-bill-row"><span>Estimated Weight</span><strong>{est_weight:.1f} kg</strong></div>
                    <div class="ed-bill-row"><span>Actual Scale Weight</span><strong>{actual_weight:.1f} kg{diff_note}</strong></div>
                    <div class="ed-bill-row"><span>Rate per Kilogram</span><strong>₱{service_price:,.2f}</strong></div>
                    <div class="ed-bill-divider"></div>
                    <div class="ed-bill-total">
                        <span class="ed-bill-total-lbl">Final Laundry Charge</span>
                        <span class="ed-bill-total-val">₱{final_amount:,.2f}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            if st.button(
                "Confirm Laundry Received",
                type="primary",
                use_container_width=True,
            ):
                receive_laundry(
                    selected_order[0],
                    actual_weight,
                    final_amount,
                )

                st.success(
                    f"Order FF-{int(selected_order[0]):04d} "
                    "has been marked as Laundry Received!"
                )
                st.info(
                    "The customer can now proceed with payment at the shop."
                )