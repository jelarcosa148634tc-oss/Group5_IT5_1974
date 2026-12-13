import base64
import html
import json
from pathlib import Path
import streamlit as st

ASSETS_DIR = Path(__file__).parent / "assets"

STATUS_BAR_COLORS = {
    "Online Order Submitted": "#1E6FB8",
    "Laundry Received": "#0F766E",
    "Processing": "#B94F06",
    "Ready for Pickup": "#187A41",
    "Claimed": "#4C3FA3",
    "Cancelled": "#DC2626",
}


def esc(val):
    return html.escape(str(val)) if val is not None else ""


def ref(order_id):
    try:
        return f"IWYWH-{int(order_id):04d}"
    except (ValueError, TypeError):
        return f"IWYWH-{order_id}"


def peso(amount):
    try:
        return f"₱{float(amount):,.2f}"
    except (ValueError, TypeError):
        return "₱0.00"


def _icon_img(icon_name, size=22):
    if not icon_name:
        return ""
    path = ASSETS_DIR / icon_name
    if not path.exists():
        return ""
    b64 = base64.b64encode(path.read_bytes()).decode("utf-8")
    return (
        f'<img src="data:image/png;base64,{b64}" '
        f'style="width:{size}px;height:{size}px;object-fit:contain;" />'
    )


def load_ui_css(role="staff"):
    accent = "#168BD2" if role == "admin" else "#0F766E"
    st.markdown(
        f"""<style>
        .k-header {{
            background: linear-gradient(135deg, #10132F, #1B2A5E);
            border-radius: 16px;
            padding: 20px 24px;
            margin-bottom: 18px;
            color: #FFFFFF;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .k-header h2 {{ margin: 0; font-size: 24px; color: #FFFFFF !important; }}
        .k-header p {{ margin: 4px 0 0 0; font-size: 14px; color: #CBD5E1 !important; }}
        .k-pill {{
            background: {accent};
            color: #FFFFFF;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 700;
        }}
        .k-sec-title {{
            font-size: 18px;
            font-weight: 700;
            color: #10132F;
            margin: 18px 0 10px 0;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .k-sec-count {{
            background: #E2E8F0;
            color: #10132F;
            font-size: 12px;
            padding: 2px 9px;
            border-radius: 12px;
        }}
        .k-row {{
            background: #FFFFFF;
            border: 1px solid #DCE8EE;
            border-radius: 12px;
            padding: 14px 18px;
            margin-bottom: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
        }}
        .k-ref {{ font-weight: 700; font-size: 16px; color: #10132F; }}
        .k-date {{ font-size: 13px; color: #64748B; margin-top: 2px; }}
        .k-amount {{ font-weight: 700; font-size: 16px; color: #0F6FB0; text-align: right; }}
        .k-tiles {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
            gap: 10px;
            margin: 10px 0;
        }}
        .k-tile {{
            background: #F8FBFD;
            border: 1px solid #DCE8EE;
            border-radius: 10px;
            padding: 10px 12px;
        }}
        .k-tile-lbl {{ font-size: 11px; color: #64748B; text-transform: uppercase; font-weight: 700; }}
        .k-tile-val {{ font-size: 14px; color: #10132F; font-weight: 600; margin-top: 2px; }}
        .k-badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 700;
            margin-left: 6px;
        }}
        .k-chip {{
            display: inline-block;
            background: #EEF8FD;
            border: 1px solid #BFEAF5;
            color: #0F6FB0;
            border-radius: 16px;
            padding: 3px 10px;
            font-size: 12px;
            font-weight: 600;
            margin: 4px 6px 4px 0;
        }}
        .k-note {{
            background: #FFFBEB;
            border-left: 4px solid #F59E0B;
            padding: 10px 14px;
            border-radius: 8px;
            margin-top: 8px;
            font-size: 13px;
            color: #78350F;
        }}
        .k-callout {{
            background: #EEF8FD;
            border: 1px solid #BFEAF5;
            border-radius: 10px;
            padding: 12px 16px;
            margin: 10px 0;
            font-size: 14px;
            color: #10132F;
        }}
        .k-todo-title {{ font-weight: 700; font-size: 16px; color: #10132F; }}
        .k-todo-text {{ font-size: 14px; color: #475569; margin-top: 4px; }}
        .dd-ref {{ font-weight: 700; color: #10132F; font-size: 14px; }}
        .dd-cust {{ color: #64748B; font-size: 12px; }}
        .rv-value {{ font-size: 28px; font-weight: 700; color: #10132F; }}
        </style>""",
        unsafe_allow_html=True,
    )


def page_header(title, subtitle="", pill=None, **_kwargs):
    pill_html = f'<div class="k-pill">{esc(pill)}</div>' if pill else ""
    sub_html = f"<p>{esc(subtitle)}</p>" if subtitle else ""
    st.markdown(
        f'<div class="k-header"><div><h2>{esc(title)}</h2>{sub_html}</div>{pill_html}</div>',
        unsafe_allow_html=True,
    )


def section_title(title, count=None):
    badge = f'<span class="k-sec-count">{esc(count)}</span>' if count is not None else ""
    st.markdown(
        f'<div class="k-sec-title">{esc(title)}{badge}</div>',
        unsafe_allow_html=True,
    )


def stat_cards(cards):
    if not cards:
        return
    cols = st.columns(min(len(cards), 3))
    for i, c in enumerate(cards):
        start = c.get("start", "#1E6FB8")
        end = c.get("end", "#2F80D0")
        icon_html = _icon_img(c.get("icon"), size=26)
        with cols[i % len(cols)]:
            st.markdown(
                f"""
                <div style="
                    background: linear-gradient(135deg, {start}, {end});
                    border-radius: 14px;
                    padding: 16px 18px;
                    margin-bottom: 12px;
                    color: #FFFFFF;
                    box-shadow: 0 4px 12px rgba(16,19,47,0.12);
                ">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <span style="font-size:13px;font-weight:600;opacity:0.9;">{esc(c.get('title',''))}</span>
                        {icon_html}
                    </div>
                    <div style="font-size:28px;font-weight:700;margin:6px 0 2px 0;">{esc(c.get('value',0))}</div>
                    <div style="font-size:12px;opacity:0.85;">{esc(c.get('note',''))}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def badge(text, bg="#E2E8F0", fg="#10132F"):
    return f'<span class="k-badge" style="background:{bg};color:{fg};">{esc(text)}</span>'


def status_badge(status):
    palette = {
        "Online Order Submitted": ("#DBEAFE", "#1E40AF"),
        "Laundry Received": ("#CCFBF1", "#115E59"),
        "Processing": ("#FFEDD5", "#9A3412"),
        "Ready for Pickup": ("#DCFCE7", "#166534"),
        "Claimed": ("#EDE9FE", "#5B21B6"),
        "Cancelled": ("#FEE2E2", "#991B1B"),
    }
    bg, fg = palette.get(status, ("#E2E8F0", "#10132F"))
    return badge(status or "Unknown", bg, fg)


def payment_badge(payment_status):
    if str(payment_status).lower() == "paid":
        return badge("Paid", "#DCFCE7", "#166534")
    return badge(payment_status or "Unpaid", "#FEF3C7", "#92400E")


def row(title_html, sub_lines=None, right_html=""):
    subs = "".join(f'<div class="k-date">{line}</div>' for line in (sub_lines or []))
    return (
        f'<div class="k-row"><div><div class="k-ref">{title_html}</div>{subs}</div>'
        f'<div style="text-align:right;">{right_html}</div></div>'
    )


def tiles(items):
    cells = "".join(
        f'<div class="k-tile"><div class="k-tile-lbl">{esc(k)}</div>'
        f'<div class="k-tile-val">{v}</div></div>'
        for k, v in items
    )
    return f'<div class="k-tiles">{cells}</div>'


def get_addons(order):
    if not order or len(order) <= 15 or not order[15]:
        return []
    raw = order[15]
    if isinstance(raw, list):
        return raw
    try:
        data = json.loads(raw)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def addons_total(order):
    total = 0.0
    for item in get_addons(order):
        try:
            total += float(item.get("price", 0)) * int(item.get("quantity", 1))
        except (ValueError, TypeError):
            pass
    return total


def addon_chips(order):
    addons = get_addons(order)
    if not addons:
        return ""
    chips = []
    for a in addons:
        name = esc(a.get("name", "Add-on"))
        qty = int(a.get("quantity", 1))
        label = f"{name} × {qty}" if qty > 1 else name
        chips.append(f'<span class="k-chip">{label}</span>')
    return f'<div style="margin-top:6px;">{"".join(chips)}</div>'


def note_block(title, text):
    if not text or not str(text).strip():
        return ""
    return f'<div class="k-note"><strong>{esc(title)}:</strong> {esc(text)}</div>'


def callout(text, *_args, **_kwargs):
    return f'<div class="k-callout">{esc(text)}</div>'


def search_text(order):
    parts = [ref(order[0])] + [str(x) for x in order if x is not None]
    return " ".join(parts).lower()


def receipt(lines):
    rows_html = "".join(
        f'<div style="display:flex;justify-content:space-between;padding:6px 0;'
        f'border-bottom:1px dashed #CBD5E1;font-size:14px;">'
        f'<span>{esc(lbl)}</span><strong>{val}</strong></div>'
        for lbl, val in lines
    )
    return f'<div style="background:#FFFFFF;border:1px solid #DCE8EE;border-radius:10px;padding:12px 14px;margin-bottom:10px;">{rows_html}</div>'


def money_box(amount_html, label="Final Amount"):
    return (
        f'<div style="background:#10132F;color:#FFFFFF;border-radius:12px;padding:14px 18px;margin-top:8px;">'
        f'<div style="font-size:12px;opacity:0.85;">{esc(label)}</div>'
        f'<div style="font-size:26px;font-weight:700;">{amount_html}</div></div>'
    )


def bar_list(bars):
    if not bars:
        return ""
    html_parts = []
    for item in bars:
        label, val_text, ratio = item[0], item[1], item[2]
        color = item[3] if len(item) > 3 else "#2563A8"
        pct = max(0, min(100, float(ratio) * 100))
        html_parts.append(
            f'<div style="margin-bottom:10px;">'
            f'<div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:3px;">'
            f'<strong>{esc(label)}</strong><span>{esc(val_text)}</span></div>'
            f'<div style="background:#E2E8F0;border-radius:8px;height:8px;overflow:hidden;">'
            f'<div style="background:{color};width:{pct:.1f}%;height:100%;"></div></div></div>'
        )
    return "".join(html_parts)


def stepper(stages, current_index):
    items = []
    for idx, stage in enumerate(stages):
        done = idx <= current_index
        bg = "#168BD2" if done else "#E2E8F0"
        fg = "#FFFFFF" if done else "#64748B"
        items.append(
            f'<div style="flex:1;text-align:center;">'
            f'<div style="background:{bg};color:{fg};padding:6px 8px;border-radius:8px;'
            f'font-size:12px;font-weight:700;">{esc(stage)}</div></div>'
        )
    return f'<div style="display:flex;gap:6px;margin:10px 0 14px 0;">{"".join(items)}</div>'