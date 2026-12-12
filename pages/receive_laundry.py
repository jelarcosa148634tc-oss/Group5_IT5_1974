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
        """<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700;9..144,800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main .block-container {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: #FAF6F0 !important;
    color: #231712 !important;
}

.main .block-container {
    max-width: 1220px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
}

.ed-masthead {
    background: #FFFDF9;
    border: 1px solid #E6DEC8;
    border-radius: 20px;
    padding: 24px 28px;
    margin-bottom: 18px;
    box-shadow: 0 6px 20px rgba(35, 23, 18, 0.04);
}
.ed-masthead-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    padding-bottom: 18px;
    border-bottom: 1px solid #EDE5D3;
}
.ed-brand-row {
    display: flex;
    align-items: center;
    gap: 18px;
    flex: 1;
    min-width: 0;
}
.ed-text-col {
    flex: 1;
    min-width: 0;
}
.ed-icon-frame {
    width: 64px;
    height: 64px;
    background: #F6EFE2;
    border: 1px solid #E5D8BF;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.ed-icon-img {
    width: 40px;
    height: 40px;
    object-fit: contain;
}
.ed-logo-img {
    width: 68px;
    height: 68px;
    object-fit: contain;
    background: #FFFFFF;
    border: 1px solid #E6DEC8;
    border-radius: 16px;
    padding: 6px;
    flex-shrink: 0;
}
.ed-kicker {
    display: inline-block;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #E85D4A;
    background: #FFF0ED;
    border: 1px solid #FFD6CE;
    padding: 3px 10px;
    border-radius: 999px;
    margin-bottom: 8px;
}
.ed-hero-title {
    margin: 0 !important;
    padding: 0 !important;
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 30px !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em !important;
    color: #231712 !important;
    line-height: 1.15 !important;
    word-break: normal !important;
    overflow-wrap: break-word !important;
}
.ed-hero-sub {
    margin: 6px 0 0 0 !important;
    font-size: 14px !important;
    color: #6B584E !important;
    line-height: 1.45 !important;
}

.ed-ribbon {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    padding-top: 16px;
}
.ed-ribbon-item {
    background: #FAF6F0;
    border: 1px solid #EAE0CC;
    border-radius: 12px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 12.5px;
    font-weight: 600;
    color: #3D2C24;
}
.ed-badge-num {
    width: 24px;
    height: 24px;
    border-radius: 999px;
    background: #231712;
    color: #FFFDF9;
    font-size: 11.5px;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.ed-badge-num.coral {
    background: #E85D4A;
}

.ed-metrics {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
    margin-bottom: 20px;
}
.ed-tile {
    background: #FFFDF9;
    border: 1px solid #E6DEC8;
    border-radius: 16px;
    padding: 18px 20px;
    box-shadow: 0 4px 14px rgba(35, 23, 18, 0.03);
}
.ed-tile-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
}
.ed-tile-lbl {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #7C685E;
}
.ed-pill-dot {
    font-size: 10.5px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    background: #F4ECE0;
    color: #231712;
}
.ed-tile-val {
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 28px;
    font-weight: 800;
    color: #231712;
    line-height: 1.15;
}
.ed-tile-desc {
    font-size: 12px;
    color: #8A766C;
    margin-top: 4px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFDF9 !important;
    border: 1px solid #E6DEC8 !important;
    border-radius: 18px !important;
    padding: 20px 22px !important;
    box-shadow: 0 4px 14px rgba(35, 23, 18, 0.03) !important;
}

.ed-sec-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    border-bottom: 1px solid #EDE5D3;
    padding-bottom: 12px;
    margin-bottom: 14px;
}
.ed-sec-title {
    margin: 0 !important;
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 20px !important;
    font-weight: 700 !important;
    color: #231712 !important;
}
.ed-sec-tag {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #9A5B13;
    background: #FEF3C7;
    padding: 3px 10px;
    border-radius: 999px;
}

.ed-ledger {
    width: 100%;
    border-collapse: collapse;
}
.ed-ledger tr {
    border-bottom: 1px solid #F0E8D8;
}
.ed-ledger tr:last-child {
    border-bottom: none;
}
.ed-ledger td {
    padding: 10px 4px;
    font-size: 13.5px;
}
.ed-ledger td.lbl {
    color: #7C685E;
    font-weight: 600;
    width: 40%;
}
.ed-ledger td.val {
    color: #231712;
    font-weight: 700;
    text-align: right;
}
.ed-ref-chip {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    background: #F5EDE0;
    color: #231712;
    border: 1px solid #E3D4B9;
    padding: 2px 8px;
    border-radius: 6px;
    font-size: 12.5px;
    font-weight: 700;
}

.ed-note-card {
    margin-top: 12px;
    background: #FFF7ED;
    border: 1px solid #FED7AA;
    border-left: 4px solid #E85D4A;
    border-radius: 10px;
    padding: 11px 14px;
    font-size: 13px;
    color: #431407;
}

.ed-ticket {
    background: #FAF6F0;
    border: 1px solid #E4D9C3;
    border-radius: 14px;
    padding: 16px 18px;
    margin: 14px 0 16px 0;
}
.ed-t-row {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    color: #6B584E;
    margin-bottom: 8px;
}
.ed-t-row strong {
    color: #231712;
    font-weight: 700;
}
.ed-t-total {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding-top: 12px;
    margin-top: 8px;
    border-top: 1.5px dashed #D6C7AA;
}
.ed-t-total-lbl {
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #231712;
}
.ed-t-total-amt {
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 30px;
    font-weight: 800;
    color: #E85D4A;
}

.ed-empty {
    background: #FFFDF9;
    border: 1px solid #E6DEC8;
    border-radius: 18px;
    padding: 44px 24px;
    text-align: center;
}

div.stButton > button[kind="primary"] {
    background-color: #E85D4A !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.7rem 1.25rem !important;
    font-weight: 700 !important;
    font-size: 14.5px !important;
}
div.stButton > button[kind="primary"]:hover {
    background-color: #231712 !important;
    color: #FFFFFF !important;
}
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {
    background-color: #F5EFE4 !important;
    border-right: 1px solid #E5DAC3 !important;
}
[data-testid="stSidebar"] * {
    color: #231712 !important;
}
[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
    background-color: #FFFDF9 !important;
    border: 1px solid #DFD2B8 !important;
    border-radius: 10px !important;
    color: #231712 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: transparent !important;
    border-radius: 10px !important;
    padding: 6px 10px !important;
    margin-bottom: 4px !important;
    transition: background-color 0.15s ease !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background-color: #EDE2CE !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background-color: #FFFDF9 !important;
    border: 1px solid #E5DAC3 !important;
    font-weight: 700 !important;
}
[data-testid="stSidebar"] input[type="radio"]:checked + div,
[data-testid="stSidebar"] [aria-checked="true"] {
    accent-color: #E85D4A !important;
}
</style>""",
        unsafe_allow_html=True,
    )


def render():
    load_styles()
    _inject_styles()

    icon_path = _resolve_icon(ICON_DIR)
    icon_uri = _img_to_data_uri(icon_path)

    brand_path = _resolve_logo(ASSETS_DIR)
    brand_uri = _img_to_data_uri(brand_path)

    icon_html = (
        f'<div class="ed-icon-frame"><img src="{icon_uri}" class="ed-icon-img" alt="Receive Laundry" /></div>'
        if icon_uri
        else ""
    )
    brand_html = (
        f'<img src="{brand_uri}" class="ed-logo-img" alt="FreshFold Logo" />'
        if brand_uri
        else ""
    )

    masthead_html = (
        '<div class="ed-masthead">'
        '<div class="ed-masthead-top">'
        '<div class="ed-brand-row">'
        f'{icon_html}'
        '<div class="ed-text-col">'
        '<span class="ed-kicker">FreshFold Counter &bull; Drop-Off Desk</span>'
        '<h1 class="ed-hero-title">Receive Customer Laundry</h1>'
        '<p class="ed-hero-sub">Crafted intake flow to verify online orders, weigh actual garments, and compute final billing.</p>'
        '</div>'
        '</div>'
        f'{brand_html}'
        '</div>'
        '<div class="ed-ribbon">'
        '<div class="ed-ribbon-item"><span class="ed-badge-num">1</span><span>Select &amp; verify order</span></div>'
        '<div class="ed-ribbon-item"><span class="ed-badge-num coral">2</span><span>Weigh &amp; calculate total</span></div>'
        '<div class="ed-ribbon-item"><span class="ed-badge-num">3</span><span>Confirm for payment</span></div>'
        '</div>'
        '</div>'
    )
    st.markdown(masthead_html, unsafe_allow_html=True)

    orders = get_orders() or []
    pending_orders = [
        order for order in orders
        if len(order) > 10 and order[10] == PENDING_STATUS
    ]

    total_est_kg = sum(float(order[5] or 0) for order in pending_orders if len(order) > 5)

    metrics_html = (
        '<div class="ed-metrics">'
        '<div class="ed-tile">'
        '<div class="ed-tile-top"><span class="ed-tile-lbl">Awaiting Drop-Off</span><span class="ed-pill-dot">Queue</span></div>'
        f'<div class="ed-tile-val">{len(pending_orders)}</div>'
        '<div class="ed-tile-desc">Submitted online orders</div>'
        '</div>'
        '<div class="ed-tile">'
        '<div class="ed-tile-top"><span class="ed-tile-lbl">Estimated Weight</span><span class="ed-pill-dot">Scale Est.</span></div>'
        f'<div class="ed-tile-val">{total_est_kg:.1f} kg</div>'
        '<div class="ed-tile-desc">Total expected laundry load</div>'
        '</div>'
        '<div class="ed-tile">'
        '<div class="ed-tile-top"><span class="ed-tile-lbl">Billing Basis</span><span class="ed-pill-dot">Per Kg</span></div>'
        '<div class="ed-tile-val">Actual kg</div>'
        '<div class="ed-tile-desc">Finalized upon weighing</div>'
        '</div>'
        '</div>'
    )
    st.markdown(metrics_html, unsafe_allow_html=True)

    if not pending_orders:
        empty_html = (
            '<div class="ed-empty">'
            '<div style="font-family:\'Fraunces\',Georgia,serif;font-size:22px;font-weight:800;color:#231712;margin-bottom:6px;">No Orders Awaiting Drop-Off</div>'
            '<div style="font-size:13.5px;color:#6B584E;">There are no online orders waiting for laundry drop-off right now.</div>'
            '</div>'
        )
        st.markdown(empty_html, unsafe_allow_html=True)
        return

    left_col, right_col = st.columns([1.22, 1.0], gap="large")

    with left_col:
        with st.container(border=True):
            st.markdown(
                '<div class="ed-sec-head"><h3 class="ed-sec-title">Order Selection</h3><span class="ed-sec-tag">Step 01</span></div>',
                unsafe_allow_html=True,
            )

            search_query = st.text_input(
                "Filter orders",
                placeholder="Search by Order ID (e.g., FF-0001), customer name, contact, or service...",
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
                "Choose customer order",
                filtered_orders,
                format_func=lambda order: (
                    f"FF-{int(order[0]):04d}  •  {order[1]}  •  "
                    f"{order[4]} ({float(order[5] or 0):.1f} kg est.)"
                ),
            )

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                '<div class="ed-sec-head"><h3 class="ed-sec-title">Order Information</h3><span class="ed-sec-tag">Summary</span></div>',
                unsafe_allow_html=True,
            )

            ref_code = f"FF-{int(selected_order[0]):04d}"
            cust_name = html.escape(str(selected_order[1] or "Not provided"))
            cust_contact = html.escape(str(selected_order[2] or "Not provided"))
            service_label = html.escape(str(selected_order[4] or "Not provided"))
            est_weight = float(selected_order[5] or 0)
            submitted_at = html.escape(str(selected_order[9] or "—"))

            ledger_html = (
                '<table class="ed-ledger">'
                f'<tr><td class="lbl">Order Reference</td><td class="val"><span class="ed-ref-chip">{ref_code}</span></td></tr>'
                f'<tr><td class="lbl">Customer Name</td><td class="val">{cust_name}</td></tr>'
                f'<tr><td class="lbl">Contact</td><td class="val">{cust_contact}</td></tr>'
                f'<tr><td class="lbl">Laundry Service</td><td class="val">{service_label}</td></tr>'
                f'<tr><td class="lbl">Estimated Weight</td><td class="val">{est_weight:.1f} kg</td></tr>'
                f'<tr><td class="lbl">Submitted</td><td class="val">{submitted_at}</td></tr>'
                '</table>'
            )
            st.markdown(ledger_html, unsafe_allow_html=True)

            if selected_order[8]:
                safe_notes = html.escape(str(selected_order[8]))
                st.markdown(
                    f'<div class="ed-note-card"><strong>Special Instructions:</strong> {safe_notes}</div>',
                    unsafe_allow_html=True,
                )

    with right_col:
        with st.container(border=True):
            st.markdown(
                '<div class="ed-sec-head"><h3 class="ed-sec-title">Weigh &amp; Confirm</h3><span class="ed-sec-tag">Step 02</span></div>',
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
            diff_text = f" ({weight_diff:+.1f} kg)" if abs(weight_diff) >= 0.05 else " (exact)"

            ticket_html = (
                '<div class="ed-ticket">'
                f'<div class="ed-t-row"><span>Estimated Weight</span><strong>{est_weight:.1f} kg</strong></div>'
                f'<div class="ed-t-row"><span>Actual Weight</span><strong>{actual_weight:.1f} kg{diff_text}</strong></div>'
                f'<div class="ed-t-row"><span>Service Rate</span><strong>₱{service_price:,.2f} / kg</strong></div>'
                '<div class="ed-t-total">'
                '<span class="ed-t-total-lbl">Final Laundry Charge</span>'
                f'<span class="ed-t-total-amt">₱{final_amount:,.2f}</span>'
                '</div>'
                '</div>'
            )
            st.markdown(ticket_html, unsafe_allow_html=True)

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

