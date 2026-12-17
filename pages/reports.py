import calendar
import html as _html
import math
from datetime import date, datetime, timedelta

import streamlit as st

from database import get_orders, get_all_services
import ui_kit as ui
import options_store as store


PERIODS = [
    "All Time", "Today", "This Week", "This Month", "This Year",
    "Custom Date"
]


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

        return [
            order for order in orders
            if order_date(order) is not None
            and start <= order_date(order) <= end
        ]

    if period == "Today":
        start = today

    elif period == "This Week":
        start = today - timedelta(days=today.weekday())

    elif period == "This Month":
        start = today.replace(day=1)

    elif period == "This Year":
        start = today.replace(month=1, day=1)

    else:
        return list(orders)

    result = []

    for order in orders:
        day = order_date(order)

        if day is not None and start <= day <= today:
            result.append(order)

    return result



PALETTE = [
    "#2563A8", "#F97316", "#16A34A", "#7C3AED", "#DB2777",
    "#0891B2", "#CA8A04", "#DC2626", "#475569", "#65A30D",
]

BAR_COLOR = "#FB9F61"
CANCEL_COLOR = "#DC2626"

REPORT_CSS = """<style>
.rp-card {
    background: #FFFFFF; border-radius: 18px; padding: 20px 24px;
    box-shadow: 0 6px 18px rgba(23, 63, 115, 0.10);
    margin-bottom: 18px; break-inside: avoid; page-break-inside: avoid;
}
.rp-title {
    display: flex; align-items: center; gap: 10px;
    color: #1B2430; font-size: 19px; font-weight: 800;
}
.rp-title::before {
    content: ""; width: 5px; height: 22px; border-radius: 3px;
    background: #F97316;
}
.rp-sub { color: #5B6573; font-size: 15px; margin: 6px 0 10px 0; }
.rp-chart svg { width: 100%; height: auto; display: block; }
.rp-legend { display: grid; gap: 10px; margin-top: 14px; padding-top: 14px; border-top: 1px solid #E5EAF1; }
.rp-key { display: flex; gap: 12px; align-items: flex-start; color: #1F2937; font-size: 16px; line-height: 1.45; }
.rp-dot { width: 18px; height: 18px; border-radius: 5px; flex: none; margin-top: 3px; }
.pie-grid {
    display: grid; gap: 18px;
    grid-template-columns: repeat(auto-fit, minmax(330px, 1fr));
}
.pie-grid .rp-card { margin-bottom: 0; }
.pie-body { display: flex; align-items: center; gap: 18px; flex-wrap: wrap; }
.pie-body svg { width: 170px; height: 170px; flex: 0 0 auto; }
.pie-legend { flex: 1 1 150px; min-width: 150px; }
.pie-item {
    display: flex; align-items: center; gap: 8px; padding: 4px 0;
    color: #1F2937; font-size: 15px;
}
.pie-dot { width: 13px; height: 13px; border-radius: 4px; flex: 0 0 auto; }
.pie-name { flex: 1; font-weight: 600; }
.pie-val { color: #4B5563; font-weight: 700; white-space: nowrap; }
.pie-empty { color: #6B7280; font-size: 15px; padding: 8px 0; }
.print-only { display: none; }
[class*="st-key-rp_refresh"] button {
    height: 46px !important; border-radius: 12px !important;
    background: #2563A8 !important; border: none !important;
}
[class*="st-key-rp_refresh"] button p {
    color: #FFFFFF !important; font-weight: 800 !important;
    font-size: 16px !important;
}
[class*="st-key-rp_refresh"] button:hover {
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
    .print-only { display: block !important; }
    .rp-card, .k-stats, div[class*="st-key-kc_"] {
        break-inside: avoid; page-break-inside: avoid;
        box-shadow: none !important; border: 1px solid #D5DEE9 !important;
    }
    * {
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
    }
}
</style>"""


def esc(text):
    return _html.escape(str(text))


def nice_step(max_value, ticks=5):
    """A 'round' gridline step so the top of the chart looks tidy."""

    if max_value <= 0:
        return 25

    raw = max_value / ticks
    magnitude = 10 ** math.floor(math.log10(raw))

    for factor in (1, 2, 2.5, 5, 10):
        if raw <= factor * magnitude:
            return factor * magnitude

    return 10 * magnitude


def bar_chart_svg(labels, values, empty_text="No completed sales yet.",
                  values2=None):
    """Vertical bar chart with peso gridlines. Returns an SVG string."""

    width, height = 920, 330
    left, right, top, bottom = 78, 16, 24, 52

    if len(labels) > 12:
        top = 66  

    two = values2 is not None
    max_value = max((values or [0]) + (values2 or [0]))
    step = nice_step(max_value)
    top_value = step * max(1, math.ceil(max_value / step)) if max_value > 0 else step * 4

    plot_w = width - left - right
    plot_h = height - top - bottom

    parts = [
        f'<svg viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
        f'role="img" font-family="Source Sans Pro, Segoe UI, Arial, sans-serif">'
    ]

    ticks = int(round(top_value / step))

    for i in range(ticks + 1):
        value = step * i
        y = top + plot_h - (value / top_value) * plot_h
        parts.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" '
            f'stroke="#E5EAF1" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" '
            f'font-size="13" fill="#6B7280">₱{value:,.0f}</text>'
        )

    count = max(1, len(labels))
    slot = plot_w / count
    bar_w = min(54, slot * 0.62) if not two else min(34, slot * 0.36)
    show_values = count <= (12 if not two else 8)
    label_size = 13 if count <= 12 else (11 if count <= 20 else 10)

    def draw_bar(cx, value, color, text_color, label, kind):
        bar_h = (value / top_value) * plot_h if top_value else 0
        x = cx - bar_w / 2
        y = top + plot_h - bar_h

        if value <= 0:
            return

        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" '
            f'height="{bar_h:.1f}" rx="5" fill="{color}">'
            f'<title>{esc(label)} ({kind}): ₱{value:,.2f}</title></rect>'
        )

        if show_values:
            parts.append(
                f'<text x="{cx:.1f}" y="{y - 6:.1f}" text-anchor="middle" '
                f'font-size="12" font-weight="800" fill="{text_color}">'
                f'₱{value:,.0f}</text>'
            )
        else:
            parts.append(
                f'<text transform="translate({cx + 4:.1f} {y - 6:.1f}) '
                f'rotate(-90)" text-anchor="start" font-size="12" '
                f'font-weight="800" fill="{text_color}">'
                f'₱{value:,.0f}</text>'
            )

    for index, (label, value) in enumerate(zip(labels, values)):

        cx = left + slot * index + slot / 2

        if two:
            gap = bar_w / 2 + 2
            draw_bar(cx - gap, value, BAR_COLOR, "#9A3F08", label, "Paid")
            draw_bar(cx + gap, values2[index], CANCEL_COLOR, "#991B1B",
                     label, "Cancelled")
        else:
            draw_bar(cx, value, BAR_COLOR, "#9A3F08", label, "Paid")

        parts.append(
            f'<text x="{cx:.1f}" y="{height - bottom + 22}" text-anchor="middle" '
            f'font-size="{label_size}" fill="#4B5563">{esc(label)}</text>'
        )

    parts.append("</svg>")

    chart = "".join(parts)

    if not any(v > 0 for v in values):
        chart += f'<div class="rp-sub">{esc(empty_text)}</div>'

    return chart


def donut_svg(slices, total):
    """slices: list of (name, count, color)."""

    radius, stroke, size = 58, 34, 170
    circumference = 2 * math.pi * radius
    center = size / 2

    parts = [
        f'<svg viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg" '
        f'role="img">'
        f'<circle cx="{center}" cy="{center}" r="{radius}" fill="none" '
        f'stroke="#EEF1F5" stroke-width="{stroke}"/>'
    ]

    offset = 0.0

    if total > 0:
        for name, count, color in slices:
            if count <= 0:
                continue

            dash = count / total * circumference
            parts.append(
                f'<circle cx="{center}" cy="{center}" r="{radius}" fill="none" '
                f'stroke="{color}" stroke-width="{stroke}" '
                f'stroke-dasharray="{dash:.2f} {circumference - dash:.2f}" '
                f'stroke-dashoffset="{-offset:.2f}" '
                f'transform="rotate(-90 {center} {center})">'
                f'<title>{esc(name)}: {count}</title></circle>'
            )
            offset += dash

    parts.append(
        f'<text x="{center}" y="{center - 2}" text-anchor="middle" '
        f'font-size="26" font-weight="800" fill="#1B2430">{total}</text>'
        f'<text x="{center}" y="{center + 18}" text-anchor="middle" '
        f'font-size="12" fill="#6B7280">selected</text></svg>'
    )

    return "".join(parts)


def pie_card(title, subtitle, names, counts):
    """names: every option that should appear (even with 0 picks)."""

    ordered = list(names)

    for extra in counts:
        if extra not in ordered:
            ordered.append(extra)

    total = sum(counts.get(name, 0) for name in ordered)

    slices = [
        (name, counts.get(name, 0), PALETTE[i % len(PALETTE)])
        for i, name in enumerate(ordered)
    ]

    legend = ""

    for name, count, color in slices:
        percent = (count / total * 100) if total else 0
        legend += (
            '<div class="pie-item">'
            f'<span class="pie-dot" style="background:{color};"></span>'
            f'<span class="pie-name">{esc(name)}</span>'
            f'<span class="pie-val">{count} · {percent:.0f}%</span></div>'
        )

    if not ordered:
        legend = '<div class="pie-empty">No options yet.</div>'

    elif total == 0:
        legend += '<div class="pie-empty">No customer picks yet.</div>'

    return (
        '<div class="rp-card">'
        f'<div class="rp-title">{esc(title)}</div>'
        f'<div class="rp-sub">{esc(subtitle)}</div>'
        f'<div class="pie-body">{donut_svg(slices, total)}'
        f'<div class="pie-legend">{legend}</div></div></div>'
    )


def parse_order_datetime(order):
    text = str(order[9])

    for fmt, size in (("%Y-%m-%d %I:%M %p", None), ("%Y-%m-%d", 10)):
        try:
            value = text if size is None else text[:size]
            return datetime.strptime(value, fmt), size is None
        except ValueError:
            continue

    return None, False


def completed_sales_series(orders, period, today=None, custom_range=None,
                           mode="paid"):
    """Completed (Claimed) sales grouped for the chosen period.
    Returns (title, subtitle, labels, values)."""

    today = today or date.today()
    if mode == "cancelled":
        completed = [o for o in orders if o[10] == "Cancelled"]

        def amount(order):
            return ui.cancelled_value([order])[1]

    else:
        completed = [o for o in orders
                     if o[11] == "Paid" and o[10] != "Cancelled"]

        def amount(order):
            return float(order[7] or 0)

    if period == "Today":

        bins = {"7 AM – 11 AM": 0.0, "11 AM – 3 PM": 0.0, "3 PM – 7 PM": 0.0}
        other = 0.0

        for order in completed:
            if order_date(order) != today:
                continue

            moment, has_time = parse_order_datetime(order)

            if moment is None or not has_time or not (7 <= moment.hour < 19):
                other += amount(order)
            elif moment.hour < 11:
                bins["7 AM – 11 AM"] += amount(order)
            elif moment.hour < 15:
                bins["11 AM – 3 PM"] += amount(order)
            else:
                bins["3 PM – 7 PM"] += amount(order)

        labels, values = list(bins.keys()), list(bins.values())

        if other > 0:
            labels.append("Outside 7 AM – 7 PM")
            values.append(other)

        return (
            "Sales Performance",
            "Completed sales grouped by 4-hour intervals today "
            "(shop hours 7 AM – 7 PM).",
            labels, values
        )

    if period == "This Week":

        monday = today - timedelta(days=today.weekday())
        values = [0.0] * 7

        for order in completed:
            day = order_date(order)
            if day and monday <= day <= monday + timedelta(days=6):
                values[(day - monday).days] += amount(order)

        labels = [
            f"{(monday + timedelta(days=i)):%a} {(monday + timedelta(days=i)).day}"
            for i in range(7)
        ]

        return (
            "Sales Performance",
            "Completed sales grouped by day this week (Monday to Sunday).",
            labels, values
        )

    if period == "This Month":

        days = calendar.monthrange(today.year, today.month)[1]
        values = [0.0] * days

        for order in completed:
            day = order_date(order)
            if day and day.year == today.year and day.month == today.month:
                values[day.day - 1] += amount(order)

        return (
            "Sales Performance",
            f"Completed sales grouped by day in {today:%B %Y} "
            f"({days} days).",
            [str(i) for i in range(1, days + 1)], values
        )

    if period == "This Year":

        values = [0.0] * 12

        for order in completed:
            day = order_date(order)
            if day and day.year == today.year:
                values[day.month - 1] += amount(order)

        return (
            "Sales Performance",
            f"Completed sales grouped by month in {today.year}.",
            [calendar.month_abbr[i] for i in range(1, 13)], values
        )

    if period == "Custom Date" and custom_range:

        start, end = custom_range
        days = (end - start).days + 1
        span = f"{start:%b} {start.day}, {start.year} to {end:%b} {end.day}, {end.year}"

        if days <= 31:

            day_list = [start + timedelta(days=i) for i in range(days)]
            totals = {d: 0.0 for d in day_list}

            for order in completed:
                day = order_date(order)
                if day in totals:
                    totals[day] += amount(order)

            same_month = start.month == end.month and start.year == end.year

            return (
                "Sales Performance",
                f"Completed sales grouped by day from {span} ({days} day(s)).",
                [str(d.day) if same_month else f"{d.month}/{d.day}"
                 for d in day_list],
                [totals[d] for d in day_list]
            )

        months = (end.year - start.year) * 12 + end.month - start.month + 1

        if months <= 24:

            keys, labels = [], []
            year, month = start.year, start.month

            for _ in range(months):
                keys.append((year, month))
                labels.append(f"{calendar.month_abbr[month]} {year}")
                month += 1
                if month > 12:
                    month, year = 1, year + 1

            totals = {k: 0.0 for k in keys}

            for order in completed:
                day = order_date(order)
                if day and (day.year, day.month) in totals:
                    totals[(day.year, day.month)] += amount(order)

            return (
                "Sales Performance",
                f"Completed sales grouped by month from {span}.",
                labels, [totals[k] for k in keys]
            )

        years = list(range(start.year, end.year + 1))
        totals = {y: 0.0 for y in years}

        for order in completed:
            day = order_date(order)
            if day and day.year in totals:
                totals[day.year] += amount(order)

        return (
            "Sales Performance",
            f"Completed sales grouped by year from {span}.",
            [str(y) for y in years], [totals[y] for y in years]
        )

    dated = [(order_date(o), amount(o)) for o in completed]
    dated = [(d, a) for d, a in dated if d]

    all_days = [order_date(o) for o in orders if order_date(o)]
    first = min(all_days) if all_days else today
    last = max(all_days + [today])

    months = (last.year - first.year) * 12 + last.month - first.month + 1

    if months > 24:

        years = list(range(first.year, last.year + 1))
        totals = {y: 0.0 for y in years}

        for d, a in dated:
            totals[d.year] += a

        return (
            "Sales Performance",
            "Completed sales grouped by year (all time).",
            [str(y) for y in years], [totals[y] for y in years]
        )

    keys, labels = [], []
    year, month = first.year, first.month

    for _ in range(months):
        keys.append((year, month))
        labels.append(f"{calendar.month_abbr[month]} {year}")
        month += 1
        if month > 12:
            month, year = 1, year + 1

    totals = {k: 0.0 for k in keys}

    for d, a in dated:
        totals[(d.year, d.month)] += a

    return (
        "Sales Performance",
        "Completed sales grouped by month (all time).",
        labels, [totals[k] for k in keys]
    )


def count_by(orders, getter):
    counts = {}

    for order in orders:
        name = getter(order)

        if name:
            counts[name] = counts.get(name, 0) + 1

    return counts


def order_type_name(order):
    return "Walk-In Order" if ui.is_walkin_id(order[0]) else "Online Order"


def actual_payment_method(order):
    """What the customer really paid with; before payment, what they chose."""

    if len(order) > 18 and order[11] == "Paid" and order[18]:
        return order[18]

    if len(order) > 14 and order[14]:
        return order[14]

    return "Cash"


def current_service_name(order):
    """The service's CURRENT name (by id), so a renamed service keeps all its
    old orders under the new name instead of splitting into two."""

    for service in get_all_services():
        if service[0] == order[3]:
            return service[1]

    return order[4]


def preference_cards(orders):
    """Pie cards built from the admin's current options, so new services /
    preferences / add-ons / payment methods appear automatically."""

    cards = []

    cards.append(pie_card(
        "Order Type", "Online orders compared with walk-in customers.",
        ["Online Order", "Walk-In Order"], count_by(orders, order_type_name)
    ))

    service_names = [s[1] for s in get_all_services()]
    cards.append(pie_card(
        "Laundry Service", "Which service customers choose most.",
        service_names, count_by(orders, current_service_name)
    ))

    detergent_names = [o["name"] for o in store.get_options(store.DETERGENT)]
    cards.append(pie_card(
        "Washing Preferences", "Detergent preference picked by customers.",
        detergent_names,
        count_by(orders, lambda o: (o[13] if len(o) > 13 and o[13] else "Standard"))
    ))

    payment_names = [o["name"] for o in store.get_options(store.PAYMENT)]
    cards.append(pie_card(
        "Payment Preference",
        "Actual method used for paid orders (the customer's choice for unpaid ones).",
        payment_names,
        count_by(orders, actual_payment_method)
    ))

    main_cards = "".join(cards)

    addon_counts = {}

    for order in orders:
        seen = set()
        for addon in ui.get_addons(order):
            try:
                name = str(addon.get("name", "")).strip()
            except AttributeError:
                continue
            if name and name not in seen:
                seen.add(name)
                addon_counts[name] = addon_counts.get(name, 0) + 1

    groups = {}
    known = set()

    for opt in store.get_options(store.ADDON):
        groups.setdefault(opt["group"] or "Other Add-ons", []).append(opt["name"])
        known.add(opt["name"])

    leftovers = {n: c for n, c in addon_counts.items() if n not in known}

    if leftovers:
        groups.setdefault("Other Add-ons", []).extend(leftovers.keys())

    addon_cards = "".join(
        pie_card(
            group, "Additional service picks in this group.", names,
            {n: addon_counts.get(n, 0) for n in names}
        )
        for group, names in groups.items()
    )

    return main_cards, addon_cards


def render_print_button():
    """Opens the browser's print dialog for the whole report."""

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
        st.markdown(
            "Use your browser's Print (Ctrl + P) to print this report."
        )


def render():

    ui.load_ui_css("admin")

    live_services = {service[0] for service in get_all_services()}
    all_orders = [
        order for order in get_orders() if order[3] in live_services
    ]

    ui.page_header(
        "Business Reports",
        "Review the shop's laundry operations, revenue, and order performance."
    )

    if not all_orders:
        st.info("No data is available for reports yet.")
        return

    st.markdown(REPORT_CSS, unsafe_allow_html=True)

    with st.container(key="kc_period"):

        select_col, refresh_col, print_col = st.columns([2.6, 0.7, 0.7])

        with select_col:
            period = st.selectbox(
                "Report Period (by date the order was submitted)",
                PERIODS,
                key="report_period"
            )

            custom_range = None

            if period == "Custom Date":

                today = date.today()

                from_col, to_col = st.columns(2)

                with from_col:
                    start_date = st.date_input(
                        "From (start date)",
                        value=today.replace(day=1),
                        max_value=today,
                        key="report_custom_start"
                    )

                with to_col:
                    end_date = st.date_input(
                        "To (end date)",
                        value=today,
                        max_value=today,
                        key="report_custom_end"
                    )

                if start_date > end_date:
                    st.markdown(
                        ui.callout(
                            "The start date is after the end date, so the "
                            "dates were swapped for this report.", "warn"
                        ),
                        unsafe_allow_html=True
                    )
                    start_date, end_date = end_date, start_date

                custom_range = (start_date, end_date)

        with refresh_col:
            st.markdown('<div style="height:28px"></div>', unsafe_allow_html=True)
            with st.container(key="rp_refresh"):
                if st.button("Refresh", key="rp_refresh_btn",
                             use_container_width=True):
                    st.rerun()

        with print_col:
            st.markdown('<div style="height:28px"></div>', unsafe_allow_html=True)
            render_print_button()

    if period == "Custom Date" and custom_range:
        start, end = custom_range
        period_label = (
            f"Custom Date ({start:%b} {start.day}, {start.year} – "
            f"{end:%b} {end.day}, {end.year})"
        )
    else:
        period_label = period

    st.markdown(
        '<div class="print-only"><b>I WISH YOU WASH HERE</b> — Business Report '
        f'· Period: {esc(period_label)} · Printed {date.today():%B %d, %Y}</div>',
        unsafe_allow_html=True
    )

    orders = filter_by_period(all_orders, period, custom_range=custom_range)

    if not orders:
        st.info(f"There are no orders for the period: {period_label}.")
        return

    total_orders = len(orders)

    paid_orders = [
        order for order in orders
        if order[11] == "Paid"
    ]

    unpaid_orders = [
        order for order in orders
        if order[11] == "Unpaid"
    ]

    total_revenue = sum(
        order[7] or 0
        for order in paid_orders
    )

    completed_orders = sum(
        order[10] == "Claimed"
        for order in orders
    )

    ui.stat_cards([
        {
            "title": "Total Orders",
            "value": total_orders,
            "note": period_label,
            "icon": "wirte.png",
            "start": "#1E6FB8", "end": "#2F80D0",
        },
        {
            "title": "Total Revenue",
            "value": ui.peso(total_revenue),
            "note": "From paid orders",
            "icon": "growth-graph.png",
            "start": "#187A41", "end": "#2A9D5C",
        },
        {
            "title": "Paid Orders",
            "value": len(paid_orders),
            "note": "Payments completed",
            "icon": "bill.png",
            "start": "#0F766E", "end": "#14958B",
        },
        {
            "title": "Unpaid Orders",
            "value": len(unpaid_orders),
            "note": "Waiting for payment",
            "icon": "warning-sign.png",
            "start": "#B94F06", "end": "#D9690F",
        },
        {
            "title": "Claimed Orders",
            "value": completed_orders,
            "note": "Completed orders",
            "icon": "red_clipboard.png",
            "start": "#4C3FA3", "end": "#6455C7",
        },
    ])

    online_orders = [o for o in orders if not ui.is_walkin_id(o[0])]
    walkin_orders = [o for o in orders if ui.is_walkin_id(o[0])]

    def paid_total(group):
        return sum((o[7] or 0) for o in group if o[11] == "Paid")

    ui.stat_cards([
        {
            "title": "Online Orders",
            "value": len(online_orders),
            "note": f"{ui.peso(paid_total(online_orders))} from paid orders",
            "icon": "file.png",
            "start": "#1E6FB8", "end": "#2F80D0",
        },
        {
            "title": "Walk-In Orders",
            "value": len(walkin_orders),
            "note": f"{ui.peso(paid_total(walkin_orders))} from paid orders",
            "icon": "user.png",
            "start": "#6D4CC2", "end": "#8660DC",
        },
    ])

    source = all_orders if period == "All Time" else orders

    title, subtitle, labels, values = completed_sales_series(
        source, period, custom_range=custom_range, mode="paid"
    )
    cancel_labels, cancel_values = completed_sales_series(
        source, period, custom_range=custom_range, mode="cancelled"
    )[2:]

    paid_sales = sum(values)
    cancelled_n, cancelled_total = ui.cancelled_value(source)
    paid_n = sum(1 for o in source
                 if o[11] == "Paid" and o[10] != "Cancelled")

    st.markdown(
        '<div class="rp-card">'
        f'<div class="rp-title">{esc(title)} — {esc(period_label)}</div>'
        f'<div class="rp-sub">Orange: <b style="color:#9A3F08;">'
        f'{ui.peso(paid_sales)}</b> from {paid_n} paid order(s) · '
        f'Red: <b style="color:#991B1B;">{ui.peso(cancelled_total)}</b> '
        f'from {cancelled_n} cancelled order(s).</div>'
        f'<div class="rp-chart">'
        f'{bar_chart_svg(labels, values, values2=cancel_values)}</div>'
        '<div class="rp-legend">'
        f'<div class="rp-key"><span class="rp-dot" '
        f'style="background:{BAR_COLOR};"></span><div><b>Orange bar = Paid '
        'sales.</b> Money already received from customers. This is the '
        '<b>same amount as Total Revenue</b>, so the bars add up to it '
        '(it includes paid orders that are not yet claimed).</div></div>'
        f'<div class="rp-key"><span class="rp-dot" '
        f'style="background:{CANCEL_COLOR};"></span><div><b>Red bar = '
        'Cancelled orders.</b> Estimated value of the orders that were '
        'cancelled (estimated kg × service price + add-ons). This money '
        'was <b>not earned</b> and is not part of Total Revenue.</div></div>'
        '</div></div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2, gap="large")

    with left:

        with st.container(key="kc_report_status"):

            ui.section_title("Orders by Status")

            status_counts = {}

            for order in orders:

                status = order[10]

                status_counts[status] = (
                    status_counts.get(status, 0) + 1
                )

            st.markdown(
                ui.bar_list([
                    (
                        status,
                        f"{count} order(s)",
                        count / total_orders,
                        ui.STATUS_BAR_COLORS.get(status, "#2563A8")
                    )
                    for status, count in status_counts.items()
                ]),
                unsafe_allow_html=True
            )

    with right:

        with st.container(key="kc_report_revenue"):

            ui.section_title("Revenue by Laundry Service")

            service_revenue = {}

            for order in paid_orders:

                service = current_service_name(order)
                amount = order[7] or 0

                service_revenue[service] = (
                    service_revenue.get(service, 0) + amount
                )

            if service_revenue:

                top = max(service_revenue.values()) or 1

                st.markdown(
                    ui.bar_list([
                        (service, ui.peso(revenue), revenue / top, "#2563A8")
                        for service, revenue in sorted(
                            service_revenue.items(),
                            key=lambda item: item[1],
                            reverse=True
                        )
                    ]),
                    unsafe_allow_html=True
                )

            else:
                st.info("No recorded revenue yet.")

    with st.container(key="kc_report_payment"):

        ui.section_title("Payment Summary")

        paid_percentage = (
            len(paid_orders) / total_orders
        ) * 100

        st.markdown(
            f'<div class="k-big">{paid_percentage:.1f}%</div>'
            + ui.bar_list([
                (
                    "Payment Completion Rate",
                    f"{len(paid_orders)} of {total_orders} orders paid",
                    paid_percentage / 100,
                    "#187A41"
                )
            ]),
            unsafe_allow_html=True
        )

    main_cards, addon_cards = preference_cards(orders)

    ui.section_title("Customer Preferences")
    st.markdown(f'<div class="pie-grid">{main_cards}</div>',
                unsafe_allow_html=True)

    if addon_cards:
        ui.section_title("Additional Services")
        st.markdown(f'<div class="pie-grid">{addon_cards}</div>',
                    unsafe_allow_html=True)