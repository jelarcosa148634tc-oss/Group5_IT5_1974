import base64
import html
import json
from pathlib import Path

import streamlit as st


THEMES = {
    "staff": {
        "bg": "#E3F3E8",
        "primary": "#176B4A",
        "accent": "#238B57",
        "soft": "#D4E9D9",
        "glow": "35, 139, 87",
    },
    "admin": {
        "bg": "#E4ECF7",
        "primary": "#173F73",
        "accent": "#2563A8",
        "soft": "#D8E6F7",
        "glow": "37, 99, 168",
    },
}


CSS = """<style>
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main {
    background-color: __BG__ !important;
}

.k-sub {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-wrap: wrap;
    margin: -8px 0 20px 0;
    font-size: 17px;
    font-weight: 600;
    color: #10132F;
}
.k-pill {
    background: __PRIMARY__;
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 700;
    padding: 4px 14px;
    border-radius: 20px;
    white-space: nowrap;
}
.k-h {
    display: flex;
    align-items: center;
    gap: 12px;
    color: #10132F;
    font-size: 22px;
    font-weight: 700;
    margin: 12px 0 12px 0;
}

.k-stats {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 16px;
    margin: 6px 0 22px 0;
}
.k-stat {
    display: flex;
    align-items: center;
    gap: 16px;
    min-height: 118px;
    padding: 20px 22px;
    border-radius: 16px;
    color: #FFFFFF;
    box-shadow: 0 4px 10px rgba(16, 19, 47, 0.18);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
    -webkit-font-smoothing: antialiased;
}
.k-stat:hover {
    transform: translateY(-5px);
    box-shadow: 0 14px 24px rgba(16, 19, 47, 0.28);
}
.k-stat .ki {
    width: 56px;
    height: 56px;
    flex: 0 0 56px;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.22);
    display: flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.3s ease;
}
.k-stat:hover .ki {
    transform: rotate(-8deg) scale(1.1);
}
.k-stat .ki img {
    width: 32px;
    height: 32px;
    object-fit: contain;
    filter: brightness(0) invert(1);
}
.k-stat .ktext {
    min-width: 0;
}
.k-stat .kt {
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 600;
}
.k-stat .kv {
    color: #FFFFFF;
    font-size: 32px;
    font-weight: 700;
    line-height: 1.1;
    margin-top: 4px;
    overflow-wrap: anywhere;
}
.k-stat .kn {
    color: #FFFFFF;
    font-size: 13px;
    margin-top: 4px;
}

.k-card,
div[class*="st-key-kc_"] {
    background: #FFFFFF;
    border: 1px solid #D5E5EE;
    border-radius: 18px;
    padding: 22px 24px;
    margin-bottom: 18px;
    box-shadow: 0 4px 14px rgba(16, 19, 47, 0.07);
    transition: box-shadow 0.25s ease, border-color 0.25s ease;
}
.k-card:hover,
div[class*="st-key-kc_"]:hover {
    border-color: __ACCENT__;
    box-shadow: 0 12px 26px rgba(__GLOW__, 0.20);
}
.k-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    flex-wrap: wrap;
    margin-bottom: 12px;
}
.k-ref {
    color: #10132F;
    font-size: 21px;
    font-weight: 700;
    line-height: 1.2;
}
.k-date {
    color: #4B5B70;
    font-size: 14px;
    font-weight: 500;
    margin-top: 2px;
}
.k-amount {
    color: #10132F;
    font-size: 26px;
    font-weight: 700;
}
.k-badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 700;
    white-space: nowrap;
}
.k-tiles {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 12px;
}
.k-tile {
    background: #F5FAF7;
    border: 1px solid #DDEBE2;
    border-radius: 12px;
    padding: 12px 14px;
    min-width: 0;
}
.k-tile.hl {
    background: __PRIMARY__;
    border-color: __PRIMARY__;
}
.k-k {
    color: #4B5B70;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}
.k-v {
    color: #10132F;
    font-size: 16px;
    font-weight: 600;
    margin-top: 4px;
    overflow-wrap: anywhere;
}
.k-tile.hl .k-k {
    color: #D4E9D9;
}
.k-tile.hl .k-v {
    color: #FFFFFF;
    font-size: 20px;
    font-weight: 700;
}
.k-label {
    color: #4B5B70;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin: 16px 0 8px 0;
}
.k-note {
    background: #FFFBEB;
    border: 1px solid #F2E2A8;
    border-radius: 12px;
    padding: 12px 16px;
    color: #10132F;
    font-size: 15px;
}
.k-callout {
    border-radius: 12px;
    padding: 12px 16px;
    margin-top: 16px;
    font-size: 15px;
    font-weight: 600;
    border: 1px solid;
}
.k-callout.ok {
    background: #E8F7EE;
    border-color: #BFE6CE;
    color: #14633B;
}
.k-callout.warn {
    background: #FFF6DD;
    border-color: #F2DCA0;
    color: #7A4B07;
}
.k-callout.info {
    background: #EAF5FC;
    border-color: #BFE0F2;
    color: #0F4C81;
}
.k-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    flex-wrap: wrap;
    background: #FFFFFF;
    border: 1px solid #D5E5EE;
    border-radius: 16px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: 0 2px 8px rgba(16, 19, 47, 0.06);
    transition: transform 0.25s ease, box-shadow 0.25s ease,
                border-color 0.25s ease;
}
.k-row:hover {
    transform: translateY(-2px);
    border-color: __ACCENT__;
    box-shadow: 0 10px 22px rgba(__GLOW__, 0.18);
}
.k-main {
    flex: 1 1 240px;
    min-width: 0;
}
.k-title {
    color: #10132F;
    font-size: 17px;
    font-weight: 700;
    overflow-wrap: anywhere;
}
.k-meta {
    color: #4B5B70;
    font-size: 14px;
    margin-top: 3px;
    overflow-wrap: anywhere;
}
.k-side {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 6px;
}
.k-money {
    background: __PRIMARY__;
    border-radius: 14px;
    padding: 16px 20px;
    margin: 6px 0 12px 0;
}
.k-money .km-k {
    color: #D4E9D9;
    font-size: 14px;
}
.k-money .km-v {
    color: #FFFFFF;
    font-size: 34px;
    font-weight: 700;
    margin: 2px 0;
}
.k-money .km-n {
    color: #FFFFFF;
    font-size: 13px;
}

.k-chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.k-chip {
    background: #EAF5EE;
    border: 1px solid #BFDCC9;
    color: #14633B;
    border-radius: 20px;
    padding: 5px 14px;
    font-size: 14px;
    font-weight: 600;
}
.k-rr {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    padding: 9px 0;
    border-bottom: 1px dashed #CFE0D6;
    font-size: 15px;
    color: #10132F;
}
.k-rr div:last-child {
    font-weight: 700;
    text-align: right;
    white-space: nowrap;
}

.k-bar-row {
    margin-bottom: 16px;
}
.k-bar-top {
    display: flex;
    justify-content: space-between;
    gap: 12px;
    color: #10132F;
    font-size: 15px;
    font-weight: 600;
    margin-bottom: 6px;
}
.k-bar-top div:last-child {
    font-weight: 700;
    white-space: nowrap;
}
.k-bar-track {
    height: 12px;
    background: #DCE6EF;
    border-radius: 20px;
    overflow: hidden;
}
.k-bar-fill {
    height: 100%;
    border-radius: 20px;
    animation: kGrow 0.9s ease-out;
}
@keyframes kGrow {
    from { width: 0; }
}
.k-big {
    color: #10132F;
    font-size: 40px;
    font-weight: 700;
    line-height: 1.1;
    margin-bottom: 10px;
}
.k-todo {
    display: flex;
    gap: 14px;
    align-items: flex-start;
    background: #F5F8FC;
    border: 1px solid #DCE6EF;
    border-radius: 14px;
    padding: 14px 18px;
    margin-bottom: 12px;
}
.k-todo-icon {
    width: 38px;
    height: 38px;
    flex: 0 0 38px;
    border-radius: 50%;
    background: __SOFT__;
    color: __PRIMARY__;
    font-size: 18px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
}
.k-todo-title {
    color: #10132F;
    font-size: 16px;
    font-weight: 700;
}
.k-todo-text {
    color: #4B5B70;
    font-size: 14px;
    margin-top: 2px;
}

[data-testid="stMain"] [data-testid="stExpander"] {
    border: 1px solid #CBD9EA;
    border-radius: 12px;
    background: #F8FBFF;
}
[data-testid="stMain"] [data-testid="stExpander"] summary p {
    color: #10132F;
    font-weight: 700;
}

.tk {
    display: flex;
    padding: 18px 0 14px 0;
    margin: 14px 0 16px 0;
    border-top: 1px solid #E3EEF4;
    border-bottom: 1px solid #E3EEF4;
}
.tk-step {
    flex: 1;
    position: relative;
    text-align: center;
    min-width: 0;
}
.tk-step:not(:first-child)::before {
    content: "";
    position: absolute;
    top: 19px;
    right: 50%;
    width: 100%;
    height: 5px;
    background: #D1D5DB;
    z-index: 0;
}
.tk-step.done:not(:first-child)::before,
.tk-step.current:not(:first-child)::before {
    background: __ACCENT__;
}
.tk-dot {
    position: relative;
    z-index: 1;
    width: 43px;
    height: 43px;
    border-radius: 50%;
    margin: 0 auto 8px auto;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    font-weight: 700;
}
.tk-step.done .tk-dot {
    background: __ACCENT__;
    color: #FFFFFF;
}
.tk-step.current .tk-dot {
    background: #E6AC25;
    color: #10132F;
    animation: tkPulse 1.8s ease-out infinite;
}
.tk-step.todo .tk-dot {
    background: #D1D5DB;
    color: #374151;
}
.tk-label {
    color: #10132F;
    font-size: 13px;
    font-weight: 700;
    line-height: 1.3;
    padding: 0 4px;
    overflow-wrap: anywhere;
}
.tk-step.todo .tk-label {
    color: #4B5B70;
    font-weight: 600;
}
@keyframes tkPulse {
    0%   { box-shadow: 0 0 0 0 rgba(230, 172, 37, 0.55); }
    70%  { box-shadow: 0 0 0 11px rgba(230, 172, 37, 0); }
    100% { box-shadow: 0 0 0 0 rgba(230, 172, 37, 0); }
}

[data-testid="stMain"] button[kind="primary"],
[data-testid="stMain"] button[kind="primaryFormSubmit"] {
    background-color: __ACCENT__ !important;
    border: 1px solid __ACCENT__ !important;
    border-radius: 12px !important;
    min-height: 48px;
    transition: transform 0.2s ease, box-shadow 0.2s ease,
                background-color 0.2s ease;
}
[data-testid="stMain"] button[kind="primary"] p,
[data-testid="stMain"] button[kind="primaryFormSubmit"] p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 16px !important;
}
[data-testid="stMain"] button[kind="primary"]:hover,
[data-testid="stMain"] button[kind="primaryFormSubmit"]:hover {
    background-color: __PRIMARY__ !important;
    border-color: __PRIMARY__ !important;
    transform: translateY(-2px);
    box-shadow: 0 8px 16px rgba(__GLOW__, 0.35);
}
[data-testid="stMain"] button[kind="primary"]:active,
[data-testid="stMain"] button[kind="primaryFormSubmit"]:active {
    transform: translateY(0) scale(0.99);
}
[data-testid="stMain"] button[kind="secondary"],
[data-testid="stMain"] button[kind="secondaryFormSubmit"] {
    background-color: #FFFFFF !important;
    border: 1.5px solid __ACCENT__ !important;
    border-radius: 12px !important;
    min-height: 46px;
    transition: transform 0.2s ease, box-shadow 0.2s ease,
                background-color 0.2s ease;
}
[data-testid="stMain"] button[kind="secondary"] p,
[data-testid="stMain"] button[kind="secondaryFormSubmit"] p {
    color: #10132F !important;
    font-weight: 600 !important;
}
[data-testid="stMain"] button[kind="secondary"]:hover,
[data-testid="stMain"] button[kind="secondaryFormSubmit"]:hover {
    background-color: __SOFT__ !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(16, 19, 47, 0.15);
}

[data-testid="stMain"] [data-testid="stWidgetLabel"] p {
    font-weight: 600;
    font-size: 15px !important;
    color: #10132F;
}
[data-testid="stMain"] [data-baseweb="input"],
[data-testid="stMain"] [data-baseweb="textarea"],
[data-testid="stMain"] [data-baseweb="select"] > div {
    background-color: #F8FBF9 !important;
    border: 1.5px solid #BCD3C5 !important;
    border-radius: 10px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
[data-testid="stMain"] [data-baseweb="base-input"] {
    background-color: transparent !important;
}
[data-testid="stMain"] [data-baseweb="input"]:focus-within,
[data-testid="stMain"] [data-baseweb="textarea"]:focus-within,
[data-testid="stMain"] [data-baseweb="select"] > div:focus-within {
    border-color: __ACCENT__ !important;
    box-shadow: 0 0 0 3px rgba(__GLOW__, 0.20);
}

[data-testid="stColumn"]:has(.st-key-kc_sticky),
[data-testid="column"]:has(.st-key-kc_sticky) {
    position: sticky;
    top: 4.5rem;
    align-self: flex-start;
}

@media (max-width: 800px) {
    [data-testid="stColumn"]:has(.st-key-kc_sticky),
    [data-testid="column"]:has(.st-key-kc_sticky) {
        position: static;
    }
    .tk-dot { width: 34px; height: 34px; font-size: 15px; }
    .tk-step:not(:first-child)::before { top: 15px; }
    .tk-label { font-size: 11px; }
}
</style>"""


STATUS_STYLES = {
    "Online Order Submitted": ("#E3F0FB", "#0F4C81"),
    "Laundry Received": ("#E0F5F2", "#0F5F59"),
    "Processing": ("#FEF3C7", "#92400E"),
    "Folding / Pressing": ("#FFE8D1", "#9A3F08"),
    "Ready for Pickup": ("#DCF5E6", "#14633B"),
    "Claimed": ("#DCF5E6", "#14633B"),
    "Cancelled": ("#FDE8E7", "#991B1B"),
}


def load_ui_css(theme="staff"):
    refresh_walkin_labels()
    colors = THEMES[theme]

    css = CSS
    css = css.replace("__BG__", colors["bg"])
    css = css.replace("__PRIMARY__", colors["primary"])
    css = css.replace("__ACCENT__", colors["accent"])
    css = css.replace("__SOFT__", colors["soft"])
    css = css.replace("__GLOW__", colors["glow"])

    st.markdown(css, unsafe_allow_html=True)


def esc(value):
    return html.escape(str(value))


_WALKIN_LABELS = {}


def refresh_walkin_labels():
    """Read the walk-in numbers once per page run (called by load_ui_css)."""
    global _WALKIN_LABELS

    try:
        import walkin_store
        _WALKIN_LABELS = walkin_store.labels()
    except Exception:
        _WALKIN_LABELS = {}


def is_walkin_id(order_id):
    try:
        return int(order_id) in _WALKIN_LABELS
    except (TypeError, ValueError):
        return False


def ref(order_id):
    label = _WALKIN_LABELS.get(int(order_id))
    return label or f"IWYWH-{int(order_id):04d}"


def order_type_badge(order_id):
    if is_walkin_id(order_id):
        return badge("Walk-In", "#EDE7FF", "#4C3FA3")

    return badge("Online", "#E3F0FB", "#0F4C81")


def peso(amount):
    return f"₱{float(amount):,.2f}"


def get_image_data(filename):
    path = Path("assets") / filename

    if not filename or not path.exists():
        return ""

    data = base64.b64encode(path.read_bytes()).decode()

    return f"data:image/png;base64,{data}"


def page_header(title, subtitle, pill=None):
    st.title(title)

    pill_html = f'<div class="k-pill">{esc(pill)}</div>' if pill else ""

    st.markdown(
        f'<div class="k-sub"><div>{esc(subtitle)}</div>{pill_html}</div>',
        unsafe_allow_html=True
    )


def section_title(text, count=None):
    pill_html = f'<div class="k-pill">{esc(count)}</div>' if count is not None else ""

    st.markdown(
        f'<div class="k-h"><div>{esc(text)}</div>{pill_html}</div>',
        unsafe_allow_html=True
    )


def stat_cards(cards):
    """cards: list of dicts with title, value, note, icon, start, end."""

    items = ""

    for card in cards:

        icon = get_image_data(card.get("icon", ""))

        icon_html = (
            f'<div class="ki"><img src="{icon}" alt="" /></div>'
            if icon else ""
        )

        items += (
            f'<div class="k-stat" style="background: linear-gradient('
            f'135deg, {card["start"]}, {card["end"]});">'
            f'{icon_html}'
            f'<div class="ktext">'
            f'<div class="kt">{esc(card["title"])}</div>'
            f'<div class="kv">{esc(card["value"])}</div>'
            f'<div class="kn">{esc(card.get("note", ""))}</div>'
            f'</div></div>'
        )

    st.markdown(
        f'<div class="k-stats">{items}</div>',
        unsafe_allow_html=True
    )


def badge(text, background, color):
    return (
        f'<div class="k-badge" '
        f'style="background:{background};color:{color};">'
        f'{esc(text)}</div>'
    )


def status_badge(status):
    background, color = STATUS_STYLES.get(status, ("#E5E7EB", "#374151"))
    return badge(status, background, color)


def payment_badge(payment_status):
    if payment_status == "Paid":
        return badge("Paid", "#DCF5E6", "#14633B")

    return badge("Unpaid", "#FEF3C7", "#92400E")


def tile(label, value_html, highlight=False):
    extra = " hl" if highlight else ""

    return (
        f'<div class="k-tile{extra}">'
        f'<div class="k-k">{esc(label)}</div>'
        f'<div class="k-v">{value_html}</div>'
        f'</div>'
    )


def tiles(items):
    """items: list of (label, value_html) or (label, value_html, highlight).
    value_html must already be escaped."""

    inner = ""

    for item in items:
        inner += tile(*item)

    return f'<div class="k-tiles">{inner}</div>'


def note_block(label, text):
    return (
        f'<div class="k-label">{esc(label)}</div>'
        f'<div class="k-note">{esc(text)}</div>'
    )


def callout(text, kind="info"):
    return f'<div class="k-callout {kind}">{esc(text)}</div>'


def row(title, meta_lines, side_html=""):
    meta = "".join(
        f'<div class="k-meta">{line}</div>' for line in meta_lines
    )

    return (
        '<div class="k-row"><div class="k-main">'
        f'<div class="k-title">{title}</div>{meta}'
        f'</div><div class="k-side">{side_html}</div></div>'
    )


def money_box(label, amount_text, note=""):
    note_html = f'<div class="km-n">{esc(note)}</div>' if note else ""

    return (
        '<div class="k-money">'
        f'<div class="km-k">{esc(label)}</div>'
        f'<div class="km-v">{esc(amount_text)}</div>'
        f'{note_html}</div>'
    )


def get_addons(order):
    """Add-ons the customer picked (stored as JSON in column 16)."""

    try:
        if len(order) > 16 and order[16]:
            data = json.loads(order[16])

            if isinstance(data, list):
                return data

    except (json.JSONDecodeError, TypeError, ValueError):
        pass

    return []


def addons_total(order):
    """Total price of the add-ons, quantity included."""

    addons = get_addons(order)
    total = 0.0

    for addon in addons:
        try:
            total += float(addon.get("price", 0)) * int(addon.get("quantity", 1))
        except (TypeError, ValueError, AttributeError):
            pass

    if not addons and len(order) > 17 and order[17]:
        try:
            total = float(order[17])
        except (TypeError, ValueError):
            pass

    return total


def addon_chips(order, label="Selected Add-ons"):
    addons = get_addons(order)

    if not addons:
        return ""

    chips = ""

    for addon in addons:

        try:
            quantity = int(addon.get("quantity", 1))
            amount = float(addon.get("price", 0)) * quantity
            name = esc(addon.get("name", "Add-on"))
        except (TypeError, ValueError, AttributeError):
            continue

        if quantity > 1:
            name += f" × {quantity}"

        chips += f'<div class="k-chip">{name} · {peso(amount)}</div>'

    return (
        f'<div class="k-label">{esc(label)}</div>'
        f'<div class="k-chips">{chips}</div>'
    )


def receipt(rows):
    """rows: list of (label, value) plain-text pairs."""

    return "".join(
        f'<div class="k-rr"><div>{esc(label)}</div><div>{esc(value)}</div></div>'
        for label, value in rows
    )


STATUS_BAR_COLORS = {
    "Online Order Submitted": "#1E6FB8",
    "Laundry Received": "#0F766E",
    "Processing": "#D9690F",
    "Folding / Pressing": "#B94F06",
    "Ready for Pickup": "#2A9D5C",
    "Claimed": "#4C3FA3",
    "Cancelled": "#B42318",
}


def bar_list(items):
    """items: list of (label, value_text, fraction 0..1, color)."""

    rows = ""

    for label, value_text, fraction, color in items:

        percent = max(0.0, min(1.0, float(fraction))) * 100

        rows += (
            '<div class="k-bar-row">'
            '<div class="k-bar-top">'
            f'<div>{esc(label)}</div><div>{esc(value_text)}</div></div>'
            '<div class="k-bar-track">'
            f'<div class="k-bar-fill" style="width:{percent:.1f}%;'
            f'background:{color};"></div></div></div>'
        )

    return rows


def search_text(order):
    """Everything an admin might type to find an order (lower-case)."""

    def col(index, default=""):
        return order[index] if len(order) > index and order[index] is not None else default

    order_id = int(order[0])

    parts = [
        ref(order_id), f"IWYWH-{order_id:04d}", f"{order_id:04d}", str(order_id),
        "walk-in walkin" if is_walkin_id(order_id) else "online order",
        col(1), col(2), col(4), col(5), col(6), col(7), col(8), col(9),
        col(10), col(11), col(13), col(14), col(15), col(18),
    ]

    try:
        parts.append(f"{float(order[5]):.1f} kg")
    except (TypeError, ValueError):
        pass

    for addon in get_addons(order):
        try:
            parts.append(addon.get("name", ""))
        except AttributeError:
            pass

    return " ".join(str(part) for part in parts).lower()


def stepper(stages, current_index, completed=False):
    steps = ""

    for index, stage in enumerate(stages):

        if completed or index < current_index:
            state, symbol = "done", "✓"

        elif index == current_index:
            state, symbol = "current", str(index + 1)

        else:
            state, symbol = "todo", str(index + 1)

        steps += (
            f'<div class="tk-step {state}">'
            f'<div class="tk-dot">{symbol}</div>'
            f'<div class="tk-label">{esc(stage)}</div>'
            f'</div>'
        )

    return f'<div class="tk">{steps}</div>'



def cancelled_value(orders):
    """Estimated value of cancelled orders.  A cancelled order was never
    weighed, so it has no final price: estimated kg x service price +
    add-ons is used.  Returns (count, total)."""

    from database import get_all_services

    prices = {s[0]: float(s[3] or 0) for s in get_all_services()}

    count, total = 0, 0.0

    for order in orders:

        if order[10] != "Cancelled":
            continue

        count += 1
        amount = float(order[7] or 0)

        if not amount:
            amount = (
                float(order[5] or 0) * prices.get(order[3], 0)
                + float(order[17] or 0)
            )

        total += amount

    return count, total