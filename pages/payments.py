import base64
import html
from pathlib import Path
from PIL import Image, UnidentifiedImageError
import streamlit as st
import database as db
from styles import load_styles

ASSETS_DIR = Path("assets")
ICON_DIR = ASSETS_DIR / "icons"
LOGO_CANDIDATES = ("logo", "freshfold_logo", "brand_logo", "freshfold")
ICON_CANDIDATES = ("credit-card", "credit_card", "payment", "payments", "wallet", "cash", "money", "receipt", "invoice", "shopping")

SPROUT_HAMSTER_SVG = (
    '<svg viewBox="0 0 120 120" width="54" height="54" xmlns="http://www.w3.org/2000/svg" aria-label="Sprout Hamster">'
    '<path d="M60 32 C60 20, 52 14, 44 16 C48 23, 54 26, 60 32 Z" fill="#6E8B5C" stroke="#536B44" stroke-width="2.5" stroke-linejoin="round"/>'
    '<path d="M60 32 C64 20, 74 16, 80 21 C75 27, 68 30, 60 32 Z" fill="#7D9B6A" stroke="#536B44" stroke-width="2.5" stroke-linejoin="round"/>'
    '<path d="M60 31 L60 38" stroke="#536B44" stroke-width="3" stroke-linecap="round"/>'
    '<path d="M28 45 C24 32, 37 28, 44 37 C52 34, 68 34, 76 37 C83 28, 96 32, 92 45 C98 58, 97 86, 84 95 C72 103, 48 103, 36 95 C23 86, 22 58, 28 45 Z" fill="#FBF6E6" stroke="#C5B99E" stroke-width="3.5" stroke-linejoin="round"/>'
    '<path d="M31 44 C29 36, 37 33, 41 39 Z" fill="#8BA57A"/>'
    '<path d="M89 44 C91 36, 83 33, 79 39 Z" fill="#8BA57A"/>'
    '<circle cx="48" cy="58" r="4.5" fill="#253222"/>'
    '<circle cx="72" cy="58" r="4.5" fill="#253222"/>'
    '<path d="M55 66 Q60 72 65 66" fill="none" stroke="#253222" stroke-width="3.2" stroke-linecap="round"/>'
    '<line x1="33" y1="58" x2="40" y2="59" stroke="#7E966E" stroke-width="2.6" stroke-linecap="round"/>'
    '<line x1="33" y1="64" x2="40" y2="63" stroke="#7E966E" stroke-width="2.6" stroke-linecap="round"/>'
    '<line x1="87" y1="58" x2="80" y2="59" stroke="#7E966E" stroke-width="2.6" stroke-linecap="round"/>'
    '<line x1="87" y1="64" x2="80" y2="63" stroke="#7E966E" stroke-width="2.6" stroke-linecap="round"/>'
    '</svg>'
)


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
    for folder in (directory, ASSETS_DIR):
        for stem in ICON_CANDIDATES:
            found = _resolve_asset(folder, stem)
            if found:
                return found
    fallback = _resolve_asset(ASSETS_DIR, "shopping")
    if fallback:
        return fallback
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


def _fetch_orders() -> list:
    for fn_name in ("get_orders", "fetch_orders", "list_orders", "get_all_orders"):
        fn = getattr(db, fn_name, None)
        if callable(fn):
            try:
                res = fn()
                if isinstance(res, list):
                    return res
                if res is not None:
                    return list(res)
            except Exception:
                pass
    return []


def _extract_order_fields(order) -> dict:
    if isinstance(order, dict):
        oid = order.get("id") or order.get("order_id") or 0
        customer = order.get("customer_name") or order.get("customer") or order.get("name") or "Not provided"
        contact = order.get("contact") or order.get("phone") or order.get("contact_number") or "Not provided"
        service = order.get("service_name") or order.get("service") or "Laundry Service"
        weight = float(order.get("actual_weight") or order.get("weight_kg") or order.get("estimated_weight") or 0.0)
        amount = float(
            order.get("final_amount")
            or order.get("total_amount")
            or order.get("amount")
            or order.get("price")
            or 0.0
        )
        status = str(order.get("status") or order.get("order_status") or "")
        payment_status = str(order.get("payment_status") or order.get("paid_status") or "")
        return {
            "raw": order,
            "id": oid,
            "customer": str(customer),
            "contact": str(contact),
            "service": str(service),
            "weight": weight,
            "amount": amount,
            "status": status,
            "payment_status": payment_status,
        }

    seq = list(order) if isinstance(order, (tuple, list)) else [order]
    oid = seq[0] if len(seq) > 0 else 0
    customer = seq[1] if len(seq) > 1 and seq[1] else "Not provided"
    contact = seq[2] if len(seq) > 2 and seq[2] else "Not provided"
    service = seq[4] if len(seq) > 4 and seq[4] else (seq[3] if len(seq) > 3 and seq[3] else "Laundry Service")

    weight = 0.0
    for idx in (6, 5):
        if len(seq) > idx and seq[idx] is not None:
            try:
                val = float(seq[idx])
                if val > 0:
                    weight = val
                    break
            except (ValueError, TypeError):
                pass

    amount = 0.0
    for idx in (7, 6, 5):
        if len(seq) > idx and seq[idx] is not None:
            try:
                val = float(seq[idx])
                if val > 0:
                    amount = val
                    break
            except (ValueError, TypeError):
                pass

    status = ""
    payment_status = ""
    for item in seq:
        if isinstance(item, str):
            low = item.lower()
            if "paid" in low or "unpaid" in low or "payment" in low:
                payment_status = item
            elif any(k in low for k in ("received", "submitted", "washing", "drying", "folding", "ready", "completed", "pending")):
                status = item
    if not status and len(seq) > 10 and seq[10]:
        status = str(seq[10])

    return {
        "raw": order,
        "id": oid,
        "customer": str(customer),
        "contact": str(contact),
        "service": str(service),
        "weight": weight,
        "amount": amount,
        "status": status,
        "payment_status": payment_status,
    }


def _is_unpaid_order(info: dict) -> bool:
    p_low = info["payment_status"].lower()
    s_low = info["status"].lower()
    if "paid" in p_low and "unpaid" not in p_low:
        return False
    if "paid" in s_low and "unpaid" not in s_low:
        return False
    if "unpaid" in p_low or "pending payment" in p_low:
        return True
    return s_low in (
        "laundry received",
        "received",
        "washing",
        "drying",
        "folding",
        "ready for pickup",
        "completed",
        "online order submitted",
    )


def _save_payment(order_id, amount_due: float, amount_tendered: float, change_due: float, method: str) -> tuple[bool, str]:
    candidates = [
        ("record_payment", (order_id, method, amount_tendered, change_due)),
        ("record_payment", (order_id, amount_tendered, method, change_due)),
        ("record_payment", (order_id, amount_due, method)),
        ("record_payment", (order_id, method)),
        ("process_payment", (order_id, method, amount_tendered, change_due)),
        ("process_payment", (order_id, amount_due, method)),
        ("mark_order_paid", (order_id, method)),
        ("mark_paid", (order_id, method)),
        ("pay_order", (order_id, method, amount_tendered)),
        ("pay_order", (order_id, method)),
        ("update_payment_status", (order_id, "Paid", method)),
    ]
    for fn_name, args in candidates:
        fn = getattr(db, fn_name, None)
        if callable(fn):
            try:
                fn(*args)
                return True, f"Recorded via `{fn_name}`."
            except TypeError:
                continue
            except Exception as exc:
                return False, str(exc)

    update_status_fn = getattr(db, "update_order_status", None)
    if callable(update_status_fn):
        try:
            update_status_fn(order_id, "Paid")
            return True, "Updated order status to Paid."
        except Exception as exc:
            return False, str(exc)

    return False, "No payment function found in `database.py` (e.g., `record_payment`)."


def _inject_styles():
    st.markdown(
        """<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700;9..144,800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main .block-container {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: #A3B899 !important;
    color: #253222 !important;
}

.main .block-container {
    max-width: 1220px !important;
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
}

.sp-masthead {
    background: #FBF7EE;
    border: 2px solid #89A17E;
    border-radius: 24px;
    padding: 24px 28px;
    margin-bottom: 18px;
    box-shadow: 0 8px 22px rgba(37, 50, 34, 0.12);
}
.sp-masthead-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    padding-bottom: 18px;
    border-bottom: 1.5px dashed #C7D4BE;
}
.sp-brand-row {
    display: flex;
    align-items: center;
    gap: 16px;
    flex: 1;
    min-width: 0;
}
.sp-text-col {
    flex: 1;
    min-width: 0;
}
.sp-icon-frame {
    width: 64px;
    height: 64px;
    background: #EDF3E8;
    border: 2px solid #9EB394;
    border-radius: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.sp-icon-img {
    width: 38px;
    height: 38px;
    object-fit: contain;
}
.sp-right-cluster {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
}
.sp-hamster-badge {
    width: 66px;
    height: 66px;
    background: #A3B899;
    border: 2px solid #7E966E;
    border-radius: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(37, 50, 34, 0.12);
}
.sp-hamster-strip {
    display: flex;
    align-items: center;
    gap: 12px;
    background: #EDF3E8;
    border: 1.5px solid #B6C8AD;
    border-radius: 16px;
    padding: 10px 14px;
    margin-bottom: 14px;
}
.sp-hamster-caption {
    font-size: 12.5px;
    font-weight: 700;
    color: #354B2C;
}
.sp-logo-img {
    width: 66px;
    height: 66px;
    object-fit: contain;
    background: #FBF7EE;
    border: 2px solid #9EB394;
    border-radius: 20px;
    padding: 6px;
    flex-shrink: 0;
}
.sp-kicker {
    display: inline-block;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #3E5933;
    background: #E5EFE0;
    border: 1px solid #B5C8AC;
    padding: 4px 12px;
    border-radius: 999px;
    margin-bottom: 8px;
}
.sp-hero-title {
    margin: 0 !important;
    padding: 0 !important;
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 30px !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em !important;
    color: #253222 !important;
    line-height: 1.15 !important;
}
.sp-hero-sub {
    margin: 6px 0 0 0 !important;
    font-size: 14px !important;
    color: #52644D !important;
    line-height: 1.45 !important;
}

.sp-ribbon {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    padding-top: 16px;
}
.sp-ribbon-item {
    background: #F2EFE4;
    border: 1.5px solid #C8D5C0;
    border-radius: 16px;
    padding: 10px 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 12.5px;
    font-weight: 700;
    color: #253222;
}
.sp-badge-num {
    width: 24px;
    height: 24px;
    border-radius: 999px;
    background: #253222;
    color: #FBF7EE;
    font-size: 11.5px;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.sp-badge-num.sprout {
    background: #6E8B5C;
}

.sp-metrics {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 16px;
    margin-bottom: 20px;
}
.sp-tile {
    background: #FBF7EE;
    border: 2px solid #89A17E;
    border-radius: 20px;
    padding: 18px 20px;
    box-shadow: 0 6px 16px rgba(37, 50, 34, 0.08);
}
.sp-tile-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
}
.sp-tile-lbl {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #5A6D55;
}
.sp-pill-dot {
    font-size: 10.5px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
    background: #E4EFE0;
    color: #36502C;
    border: 1px solid #B7C9AE;
}
.sp-tile-val {
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 28px;
    font-weight: 800;
    color: #253222;
    line-height: 1.15;
}
.sp-tile-desc {
    font-size: 12px;
    color: #6B7D66;
    margin-top: 4px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FBF7EE !important;
    border: 2px solid #89A17E !important;
    border-radius: 22px !important;
    padding: 20px 22px !important;
    box-shadow: 0 6px 16px rgba(37, 50, 34, 0.08) !important;
}

.sp-sec-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    border-bottom: 1.5px dashed #C7D4BE;
    padding-bottom: 12px;
    margin-bottom: 14px;
}
.sp-sec-title {
    margin: 0 !important;
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 20px !important;
    font-weight: 700 !important;
    color: #253222 !important;
}
.sp-sec-tag {
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #3E5933;
    background: #E4EFE0;
    border: 1px solid #B6C8AD;
    padding: 3px 10px;
    border-radius: 999px;
}

.sp-ledger {
    width: 100%;
    border-collapse: collapse;
}
.sp-ledger tr {
    border-bottom: 1px solid #E2E8DC;
}
.sp-ledger tr:last-child {
    border-bottom: none;
}
.sp-ledger td {
    padding: 10px 4px;
    font-size: 13.5px;
}
.sp-ledger td.lbl {
    color: #5B6E56;
    font-weight: 600;
    width: 40%;
}
.sp-ledger td.val {
    color: #253222;
    font-weight: 700;
    text-align: right;
}
.sp-ref-chip {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    background: #E8F0E4;
    color: #253222;
    border: 1px solid #B6C8AD;
    padding: 2px 8px;
    border-radius: 8px;
    font-size: 12.5px;
    font-weight: 700;
}

.sp-ticket {
    background: #EEF4EA;
    border: 1.5px solid #B7C9AE;
    border-radius: 18px;
    padding: 16px 18px;
    margin: 14px 0 16px 0;
}
.sp-t-row {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    color: #52644D;
    margin-bottom: 8px;
}
.sp-t-row strong {
    color: #253222;
    font-weight: 700;
}
.sp-t-total {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    padding-top: 12px;
    margin-top: 8px;
    border-top: 1.5px dashed #9BB091;
}
.sp-t-total-lbl {
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #253222;
}
.sp-t-change {
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 28px;
    font-weight: 800;
    color: #4D6C3B;
}

.sp-empty {
    background: #FBF7EE;
    border: 2px solid #89A17E;
    border-radius: 22px;
    padding: 44px 24px;
    text-align: center;
}

div.stButton > button[kind="primary"] {
    background-color: #6E8B5C !important;
    color: #FBF7EE !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.72rem 1.25rem !important;
    font-weight: 700 !important;
    font-size: 14.5px !important;
}
div.stButton > button[kind="primary"]:hover {
    background-color: #253222 !important;
    color: #FBF7EE !important;
}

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
    color: #253222 !important;
}
[data-testid="stSidebar"] hr {
    border-color: #B7C9AE !important;
}
[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div {
    background-color: #FBF7EE !important;
    border: 1.5px solid #89A17E !important;
    border-radius: 14px !important;
    color: #253222 !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: transparent !important;
    border: 1.5px solid transparent !important;
    border-radius: 14px !important;
    padding: 8px 12px !important;
    margin-bottom: 6px !important;
    transition: all 0.15s ease !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background-color: #D6E4CF !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background-color: #FBF7EE !important;
    border: 1.5px solid #89A17E !important;
    box-shadow: 0 3px 10px rgba(37, 50, 34, 0.08) !important;
    font-weight: 700 !important;
}
[data-testid="stSidebar"] input[type="radio"] {
    accent-color: #6E8B5C !important;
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
        f'<div class="sp-icon-frame"><img src="{icon_uri}" class="sp-icon-img" alt="Payments" /></div>'
        if icon_uri
        else ""
    )
    brand_html = (
        f'<img src="{brand_uri}" class="sp-logo-img" alt="FreshFold Logo" />'
        if brand_uri
        else ""
    )

    masthead_html = (
        '<div class="sp-masthead">'
        '<div class="sp-masthead-top">'
        '<div class="sp-brand-row">'
        f'{icon_html}'
        '<div class="sp-text-col">'
        '<span class="sp-kicker">FreshFold Counter &bull; Sprout Settlement</span>'
        '<h1 class="sp-hero-title">Customer Payments &amp; Change</h1>'
        '<p class="sp-hero-sub">Settle weighed laundry bills, choose payment method, and compute exact customer change.</p>'
        '</div>'
        '</div>'
        '<div class="sp-right-cluster">'
        f'<div class="sp-hamster-badge">{SPROUT_HAMSTER_SVG}</div>'
        f'{brand_html}'
        '</div>'
        '</div>'
        '<div class="sp-ribbon">'
        '<div class="sp-ribbon-item"><span class="sp-badge-num">1</span><span>Select unpaid order</span></div>'
        '<div class="sp-ribbon-item"><span class="sp-badge-num sprout">2</span><span>Enter payment &amp; method</span></div>'
        '<div class="sp-ribbon-item"><span class="sp-badge-num">3</span><span>Issue change &amp; record</span></div>'
        '</div>'
        '</div>'
    )
    st.markdown(masthead_html, unsafe_allow_html=True)

    orders = _fetch_orders()
    parsed_orders = [_extract_order_fields(o) for o in orders]
    unpaid_orders = [item for item in parsed_orders if _is_unpaid_order(item)]
    total_receivable = sum(item["amount"] for item in unpaid_orders)

    metrics_html = (
        '<div class="sp-metrics">'
        '<div class="sp-tile">'
        '<div class="sp-tile-top"><span class="sp-tile-lbl">Unpaid Orders</span><span class="sp-pill-dot">Open Bills</span></div>'
        f'<div class="sp-tile-val">{len(unpaid_orders)}</div>'
        '<div class="sp-tile-desc">Orders awaiting payment</div>'
        '</div>'
        '<div class="sp-tile">'
        '<div class="sp-tile-top"><span class="sp-tile-lbl">Total Collectible</span><span class="sp-pill-dot">Balance</span></div>'
        f'<div class="sp-tile-val">₱{total_receivable:,.2f}</div>'
        '<div class="sp-tile-desc">Combined unpaid laundry charges</div>'
        '</div>'
        '<div class="sp-tile">'
        '<div class="sp-tile-top"><span class="sp-tile-lbl">Settlement</span><span class="sp-pill-dot">POS</span></div>'
        '<div class="sp-tile-val">Cash / Digital</div>'
        '<div class="sp-tile-desc">Automatic change computation</div>'
        '</div>'
        '</div>'
    )
    st.markdown(metrics_html, unsafe_allow_html=True)

    if not unpaid_orders:
        empty_html = (
            '<div class="sp-empty">'
            f'<div style="display:flex;justify-content:center;margin-bottom:10px;">{SPROUT_HAMSTER_SVG}</div>'
            '<div style="font-family:\'Fraunces\',Georgia,serif;font-size:22px;font-weight:800;color:#253222;margin-bottom:6px;">No Pending Payments</div>'
            '<div style="font-size:13.5px;color:#52644D;">All weighed or active laundry orders have already been settled.</div>'
            '</div>'
        )
        st.markdown(empty_html, unsafe_allow_html=True)
        return

    left_col, right_col = st.columns([1.2, 1.0], gap="large")

    with left_col:
        with st.container(border=True):
            st.markdown(
                '<div class="sp-sec-head"><h3 class="sp-sec-title">Order Lookup</h3><span class="sp-sec-tag">Step 01</span></div>',
                unsafe_allow_html=True,
            )

            search_query = st.text_input(
                "Search order to settle",
                placeholder="Search by Order ID (e.g., FF-0001), customer name, contact, or service...",
                key="payments_order_search",
            ).strip().lower()

            if search_query:
                filtered = []
                for item in unpaid_orders:
                    code_str = f"ff-{int(item['id']):04d}".lower() if str(item["id"]).isdigit() else str(item["id"]).lower()
                    haystack = " ".join([
                        code_str,
                        str(item["id"]),
                        item["customer"],
                        item["contact"],
                        item["service"],
                        item["status"],
                    ]).lower()
                    if search_query in haystack:
                        filtered.append(item)
            else:
                filtered = unpaid_orders

            if not filtered:
                st.info("No matching unpaid orders found.")
                return

            def _fmt_order(item: dict) -> str:
                ref = f"FF-{int(item['id']):04d}" if str(item["id"]).isdigit() else str(item["id"])
                return f"{ref}  •  {item['customer']}  •  ₱{item['amount']:,.2f}"

            selected_item = st.selectbox(
                "Select unpaid customer order",
                filtered,
                format_func=_fmt_order,
            )

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(
                '<div class="sp-sec-head"><h3 class="sp-sec-title">Bill Breakdown</h3><span class="sp-sec-tag">Account</span></div>',
                unsafe_allow_html=True,
            )

            ref_code = f"FF-{int(selected_item['id']):04d}" if str(selected_item["id"]).isdigit() else html.escape(str(selected_item["id"]))
            cust_name = html.escape(selected_item["customer"])
            cust_contact = html.escape(selected_item["contact"])
            service_label = html.escape(selected_item["service"])
            status_label = html.escape(selected_item["status"] or "Laundry Received")
            weight_val = selected_item["weight"]
            amount_due = max(0.0, selected_item["amount"])

            ledger_html = (
                '<table class="sp-ledger">'
                f'<tr><td class="lbl">Order Reference</td><td class="val"><span class="sp-ref-chip">{ref_code}</span></td></tr>'
                f'<tr><td class="lbl">Customer Name</td><td class="val">{cust_name}</td></tr>'
                f'<tr><td class="lbl">Contact</td><td class="val">{cust_contact}</td></tr>'
                f'<tr><td class="lbl">Service</td><td class="val">{service_label}</td></tr>'
                f'<tr><td class="lbl">Weight</td><td class="val">{weight_val:.1f} kg</td></tr>'
                f'<tr><td class="lbl">Current Status</td><td class="val">{status_label}</td></tr>'
                '</table>'
            )
            st.markdown(ledger_html, unsafe_allow_html=True)

    with right_col:
        with st.container(border=True):
            st.markdown(
                '<div class="sp-sec-head"><h3 class="sp-sec-title">Settle Payment</h3><span class="sp-sec-tag">Step 02</span></div>',
                unsafe_allow_html=True,
            )

            hamster_strip_html = (
                '<div class="sp-hamster-strip">'
                f'{SPROUT_HAMSTER_SVG}'
                '<div class="sp-hamster-caption">Sprout helper ready to compute your exact change!</div>'
                '</div>'
            )
            st.markdown(hamster_strip_html, unsafe_allow_html=True)

            payment_method = st.selectbox(
                "Payment Method",
                ["Cash", "GCash", "Maya", "Bank Transfer / Card"],
                key="payment_method_select",
            )

            amount_tendered = st.number_input(
                "Amount Tendered (₱)",
                min_value=0.0,
                max_value=1000000.0,
                value=float(amount_due),
                step=10.0,
                format="%.2f",
                key="payment_amount_tendered",
            )

            shortfall = max(0.0, amount_due - amount_tendered)
            change_due = max(0.0, amount_tendered - amount_due)

            ticket_html = (
                '<div class="sp-ticket">'
                f'<div class="sp-t-row"><span>Payment Method</span><strong>{html.escape(payment_method)}</strong></div>'
                f'<div class="sp-t-row"><span>Amount Due</span><strong>₱{amount_due:,.2f}</strong></div>'
                f'<div class="sp-t-row"><span>Amount Tendered</span><strong>₱{amount_tendered:,.2f}</strong></div>'
                '<div class="sp-t-total">'
                '<span class="sp-t-total-lbl">Change Due</span>'
                f'<span class="sp-t-change">₱{change_due:,.2f}</span>'
                '</div>'
                '</div>'
            )
            st.markdown(ticket_html, unsafe_allow_html=True)

            if shortfall > 0.004:
                st.warning(f"Insufficient payment: still short by ₱{shortfall:,.2f}.")

            if st.button(
                "Confirm & Record Payment",
                type="primary",
                use_container_width=True,
                disabled=(shortfall > 0.004),
            ):
                ok, detail = _save_payment(
                    selected_item["id"],
                    amount_due,
                    amount_tendered,
                    change_due,
                    payment_method,
                )
                if ok:
                    st.success(
                        f"Payment of ₱{amount_due:,.2f} via {payment_method} recorded for {ref_code}! Change: ₱{change_due:,.2f}."
                    )
                else:
                    st.error(f"Could not save payment: {detail}")

