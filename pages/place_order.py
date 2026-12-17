import html
import json

import streamlit as st

from database import get_all_services, create_order, get_orders
import customer_auth
import options_store as store


def load_new_laundry_css():
    st.markdown(
        """<style>
div.st-key-new_laundry_card {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
}

[class*="st-key-nl_section_"],
.st-key-nl_summary {
    background: #FFFFFF;
    border: 1px solid #D5E5EE;
    border-radius: 18px;
    padding: 24px 26px;
    box-shadow: 0 4px 14px rgba(16, 19, 47, 0.07);
}
.st-key-nl_summary {
    border-top: 5px solid #168BD2;
    padding: 20px 22px;
}

[data-testid="stColumn"]:has(.st-key-nl_summary),
[data-testid="column"]:has(.st-key-nl_summary) {
    position: sticky;
    top: 4.5rem;
    align-self: flex-start;
}

.nl-head {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 6px;
}
.nl-step {
    width: 36px;
    height: 36px;
    flex: 0 0 36px;
    border-radius: 50%;
    background: linear-gradient(135deg, #1E6FB8, #3A8DDE);
    color: #FFFFFF !important;
    font-weight: 700;
    font-size: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
}
.nl-title {
    color: #10132F;
    font-size: 20px;
    font-weight: 700;
    line-height: 1.2;
}
.nl-sub {
    color: #4B5B70;
    font-size: 14px;
    margin-top: 2px;
}
.nl-group {
    color: #10132F;
    font-size: 15px;
    font-weight: 700;
    margin: 14px 0 8px 0;
}
.nl-note {
    color: #34445B;
    font-size: 14px;
    margin: 10px 0 0 0;
}

.st-key-new_laundry_card [data-testid="stWidgetLabel"] p {
    font-weight: 600;
    font-size: 15px !important;
    color: #10132F;
}
.st-key-new_laundry_card [data-baseweb="input"],
.st-key-new_laundry_card [data-baseweb="textarea"],
.st-key-new_laundry_card [data-baseweb="select"] > div {
    background-color: #F8FBFD !important;
    border: 1.5px solid #BFD3E0 !important;
    border-radius: 10px !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.st-key-new_laundry_card [data-baseweb="base-input"] {
    background-color: transparent !important;
}
.st-key-new_laundry_card [data-baseweb="input"]:focus-within,
.st-key-new_laundry_card [data-baseweb="textarea"]:focus-within,
.st-key-new_laundry_card [data-baseweb="select"] > div:focus-within {
    border-color: #168BD2 !important;
    box-shadow: 0 0 0 3px rgba(22, 139, 210, 0.18);
}
.st-key-new_laundry_card [data-testid="stCheckbox"] {
    padding: 6px 8px;
    border-radius: 8px;
    transition: background-color 0.2s ease;
}
.st-key-new_laundry_card [data-testid="stCheckbox"]:hover {
    background-color: #EAF5FC;
}

.svc-card {
    position: relative;
    background: #FFFFFF;
    border: 2px solid #DCE8EE;
    border-radius: 14px;
    padding: 16px 18px;
    min-height: 124px;
    transition: transform 0.2s ease, box-shadow 0.2s ease,
                border-color 0.2s ease, background-color 0.2s ease;
}
.svc-card.compact {
    min-height: 88px;
    padding: 14px 16px;
}
[class*="st-key-service_card_"]:hover .svc-card,
[class*="st-key-addon_card_"]:hover .svc-card,
[class*="st-key-pay_card_"]:hover .svc-card {
    transform: translateY(-3px);
    border-color: #168BD2;
    box-shadow: 0 10px 20px rgba(22, 139, 210, 0.18);
}
.svc-card.selected {
    background: #EEF8FD;
    border-color: #168BD2;
    box-shadow: 0 0 0 3px rgba(22, 139, 210, 0.15);
}
.svc-badge {
    position: absolute;
    top: 12px;
    right: 12px;
    background: #168BD2;
    color: #FFFFFF !important;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 11px;
    border-radius: 20px;
}
.svc-name {
    color: #10132F;
    font-size: 17px;
    font-weight: 700;
    padding-right: 84px;
}
.svc-card.compact .svc-name {
    font-size: 15px;
    line-height: 1.3;
    padding-right: 64px;
}
.svc-desc {
    color: #4B5B70;
    font-size: 14px;
    margin-top: 6px;
}
.svc-price {
    color: #0F6FB0;
    font-size: 17px;
    font-weight: 700;
    margin-top: 10px;
}
.svc-card.compact .svc-price {
    font-size: 15px;
    margin-top: 6px;
}

.svc-wrap {
    position: relative;
}
.svc-card.unavailable {
    filter: blur(2.5px) grayscale(0.7);
    opacity: 0.6;
    user-select: none;
    pointer-events: none;
}
[class*="st-key-service_card_"]:hover .svc-card.unavailable {
    transform: none !important;
    box-shadow: none !important;
    border-color: #DCE8EE !important;
}
.svc-unavail {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    z-index: 2;
    background: #10132F;
    color: #FFFFFF !important;
    font-size: 14px;
    font-weight: 700;
    padding: 6px 18px;
    border-radius: 20px;
    white-space: nowrap;
}
.nl-closed {
    background: #FFF6DD;
    border: 1px solid #F2DCA0;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 16px;
}
.nl-closed-title {
    color: #7A4B07;
    font-size: 19px;
    font-weight: 700;
}
.nl-closed-text {
    color: #5F3B06;
    font-size: 15px;
    margin-top: 4px;
}

[class*="st-key-choose_service_"] button,
[class*="st-key-addon_btn_"] button,
[class*="st-key-pay_btn_"] button {
    min-height: 44px;
    border-radius: 10px !important;
    font-weight: 600;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
[class*="st-key-choose_service_"] button:hover,
[class*="st-key-addon_btn_"] button:hover,
[class*="st-key-pay_btn_"] button:hover {
    transform: translateY(-1px);
    box-shadow: 0 4px 10px rgba(16, 19, 47, 0.15);
}
[class*="st-key-choose_service_"] button[kind="primary"],
[class*="st-key-addon_btn_"] button[kind="primary"],
[class*="st-key-pay_btn_"] button[kind="primary"] {
    background-color: #168BD2 !important;
    border: 1px solid #168BD2 !important;
}
[class*="st-key-choose_service_"] button[kind="primary"] p,
[class*="st-key-addon_btn_"] button[kind="primary"] p,
[class*="st-key-pay_btn_"] button[kind="primary"] p {
    color: #FFFFFF !important;
}
[class*="st-key-choose_service_"] button[kind="secondary"],
[class*="st-key-addon_btn_"] button[kind="secondary"],
[class*="st-key-pay_btn_"] button[kind="secondary"] {
    background-color: #FFFFFF !important;
    border: 1px solid #168BD2 !important;
}
[class*="st-key-choose_service_"] button[kind="secondary"] p,
[class*="st-key-addon_btn_"] button[kind="secondary"] p,
[class*="st-key-pay_btn_"] button[kind="secondary"] p {
    color: #10132F !important;
}
[class*="st-key-addon_btn_"] button[kind="secondary"]:hover,
[class*="st-key-pay_btn_"] button[kind="secondary"]:hover {
    background-color: #BFEAF5 !important;
}

.nl-receipt {
    max-height: 190px;
    overflow-y: auto;
    padding-right: 6px;
}
.nl-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    padding: 8px 0;
    border-bottom: 1px dashed #D5E3EC;
    font-size: 14px;
    color: #10132F;
}
.nl-row div:last-child {
    font-weight: 700;
    text-align: right;
    white-space: nowrap;
}
.nl-row.muted {
    color: #4B5B70;
}
.nl-row.muted div:last-child {
    font-weight: 500;
}
.nl-label {
    color: #4B5B70;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin: 10px 0 0 0;
}
.st-key-confirm_laundry_order button {
    min-height: 52px;
    font-size: 17px !important;
    font-weight: 700;
    border-radius: 12px !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.st-key-confirm_laundry_order button p {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}
.st-key-confirm_laundry_order button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 16px rgba(35, 139, 87, 0.35);
}
.st-key-confirm_laundry_order button:active {
    transform: translateY(0) scale(0.99);
}

@media (max-width: 800px) {
    [data-testid="stColumn"]:has(.st-key-nl_summary),
    [data-testid="column"]:has(.st-key-nl_summary) {
        position: static;
    }
}
</style>""",
        unsafe_allow_html=True,
    )


def section_header(step, title, subtitle=""):
    sub = f'<div class="nl-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f'<div class="nl-head"><div class="nl-step">{step}</div>'
        f'<div><div class="nl-title">{title}</div>{sub}</div></div>',
        unsafe_allow_html=True,
    )


def start_new_order():
    """Button callback: wipe the form so the customer can place another order."""

    for key in list(st.session_state.keys()):
        if str(key).startswith(("new_laundry_", "addon_state_")):
            del st.session_state[key]

    for key in (
        "selected_laundry_service",
        "payment_preference_choice",
        "submitted_order_id",
    ):
        st.session_state.pop(key, None)


TICKET_CSS = """<style>
div.st-key-nl_section_done {
    max-width: 600px; margin: 0 auto !important;
    background: transparent !important; box-shadow: none !important;
    border: none !important; padding: 0 !important;
    overflow: visible !important;
}
.tk-card {
    background: #FFFFFF; border-radius: 24px; overflow: hidden;
    box-shadow: 0 18px 44px rgba(11,16,51,.22);
    margin-bottom: 20px;
}
.tk-top {
    background: linear-gradient(135deg, #0B1033 0%, #1B3A7A 100%);
    color: #FFFFFF; text-align: center; padding: 26px 24px 30px 24px;
}
.tk-check {
    width: 56px; height: 56px; border-radius: 50%; background: #2A9D5C;
    color: #FFFFFF; font-size: 30px; font-weight: 900; line-height: 56px;
    margin: 0 auto 10px auto;
}
.tk-head { font-size: 24px; font-weight: 900; }
.tk-sub { font-size: 16px; font-weight: 600; color: #BFEAF5; margin-top: 2px; }
.tk-refbox { text-align: center; padding: 20px 24px 18px 24px; }
.tk-reflabel { color: #475569; font-size: 14px; font-weight: 800; letter-spacing: 1.2px; }
.tk-ref { color: #168BD2; font-size: 38px; font-weight: 900; margin: 4px 0; }
.tk-hint { color: #1F2937; font-size: 16px; font-weight: 600; }
.tk-cut {
    position: relative; border-top: 3px dashed #BFD3E6; margin: 0 22px;
}
.tk-cut::before, .tk-cut::after {
    content: ""; position: absolute; top: -15px; width: 28px; height: 28px;
    border-radius: 50%; background: #BFEAF5;
}
.tk-cut::before { left: -36px; }
.tk-cut::after { right: -36px; }
.tk-cut { overflow: visible; }
.tk-body { padding: 18px 26px 6px 26px; }
.tk-row {
    display: flex; justify-content: space-between; gap: 16px;
    padding: 10px 0; border-bottom: 1px dashed #D5E3EF;
}
.tk-k { color: #475569; font-size: 16px; font-weight: 700; }
.tk-v { color: #0B1033; font-size: 17px; font-weight: 800; text-align: right; }
.tk-total {
    display: flex; justify-content: space-between; align-items: center;
    background: #0B1033; color: #FFFFFF; border-radius: 16px;
    padding: 16px 20px; margin: 16px 26px 0 26px;
}
.tk-total span:first-child { font-size: 16px; font-weight: 700; }
.tk-total span:last-child { font-size: 28px; font-weight: 900; }
.tk-note {
    background: #FEF3C7; color: #7A4A06; border-radius: 14px;
    margin: 16px 26px 0 26px; padding: 14px 16px; font-size: 16px;
    font-weight: 700; line-height: 1.45;
}
.tk-warn {
    background: #FFFFFF; border: 2px solid #F0B429; border-left-width: 8px;
    border-radius: 16px; padding: 16px 20px; color: #5C3B00;
    font-size: 16px; font-weight: 800; line-height: 1.45;
    box-shadow: 0 8px 22px rgba(11,16,51,.14);
}
.tk-foot {
    color: #1F2937; font-size: 15px; font-weight: 600; text-align: center;
    padding: 16px 26px 22px 26px;
}
</style>"""


def render_order_submitted(order_id):
    """Shown after an order is created. The form is hidden, so the order
    cannot be submitted a second time by clicking again."""

    order = next(
        (o for o in get_orders() if o[0] == int(order_id)), None
    )

    st.markdown(TICKET_CSS, unsafe_allow_html=True)

    with st.container(key="nl_section_done"):

        rows = ""
        total = 0.0

        if order:

            price = 0.0

            for service in get_all_services():
                if service[0] == order[3]:
                    price = float(service[3] or 0)

            try:
                add_ons = json.loads(order[16]) if order[16] else []
            except (TypeError, ValueError):
                add_ons = []

            add_on_text = ", ".join(
                f"{item.get('name')}"
                + (f" ×{item['quantity']}" if int(item.get("quantity", 1)) > 1
                   else "")
                for item in add_ons
            ) or "None"

            total = float(order[5] or 0) * price + float(order[17] or 0)

            details = [
                ("Name", order[1]),
                ("Service", order[4]),
                ("Estimated Weight", f"{float(order[5]):g} kg"),
                ("Add-ons", add_on_text),
                ("Submitted", order[9]),
                ("Payment", "Unpaid"),
            ]

            rows = "".join(
                f'<div class="tk-row"><span class="tk-k">{html.escape(k)}'
                f'</span><span class="tk-v">{html.escape(str(v))}</span></div>'
                for k, v in details
            )

        expiry = html.escape(
            customer_auth.expiry_text(int(order_id))
            or f"Store open until {customer_auth.CLOSING_TEXT}."
        )

        st.markdown(
            '<div class="tk-card">'
            '<div class="tk-top"><div class="tk-check">&#10003;</div>'
            '<div class="tk-head">Order Submitted!</div>'
            '<div class="tk-sub">Your laundry order was received.</div></div>'
            '<div class="tk-refbox"><div class="tk-reflabel">'
            'YOUR ORDER REFERENCE</div>'
            f'<div class="tk-ref">IWYWH-{int(order_id):04d}</div>'
            '<div class="tk-hint">Present this reference to our staff.</div>'
            '</div><div class="tk-cut"></div>'
            f'<div class="tk-body">{rows}</div>'
            '<div class="tk-total"><span>Estimated Total</span>'
            f'<span>₱{total:,.2f}</span></div>'
            f'<div class="tk-note">{expiry}</div>'
            '<div class="tk-foot">Staff will confirm the final price after '
            'weighing your laundry.</div></div>',
            unsafe_allow_html=True
        )

        if customer_auth.order_block():
            st.markdown(
                '<div class="tk-warn">You can send another order after the '
                'staff received your laundry at the shop.</div>',
                unsafe_allow_html=True
            )
        else:
            st.button(
                "Place Another Order",
                key="new_laundry_place_another",
                on_click=start_new_order,
                type="primary",
                use_container_width=True
            )


def toggle_state(state_key):
    st.session_state[state_key] = not st.session_state.get(state_key, False)


def set_choice(state_key, value):
    st.session_state[state_key] = value


def option_card_html(name, note, selected=False, available=True,
                     selected_text="Selected", compact=True):
    """HTML for a small option card. Unavailable ones are blurred."""

    size = " compact" if compact else ""
    note_html = f'<div class="svc-desc">{html.escape(note)}</div>' if note else ""

    if not available:
        return (
            '<div class="svc-wrap">'
            f'<div class="svc-card{size} unavailable">'
            f'<div class="svc-name">{html.escape(name)}</div>{note_html}'
            '</div><div class="svc-unavail">Unavailable</div></div>'
        )

    badge = (f'<div class="svc-badge">{selected_text}</div>'
             if selected else "")
    selected_class = " selected" if selected else ""

    return (
        f'<div class="svc-card{size}{selected_class}">{badge}'
        f'<div class="svc-name">{html.escape(name)}</div>{note_html}</div>'
    )


def render_addon_card(code, name, price_text, available=True):
    """A selectable add-on card. Returns True when the add-on is selected."""

    state_key = f"addon_state_{code}"
    is_on = bool(available and st.session_state.get(state_key, False))

    with st.container(key=f"addon_card_{code}"):

        st.markdown(
            option_card_html(name, price_text, is_on, available, "Added"),
            unsafe_allow_html=True
        )

        if not available:
            st.button("Unavailable", key=f"addon_btn_{code}",
                      use_container_width=True, disabled=True)
        else:
            st.button(
                "Added" if is_on else "Add",
                key=f"addon_btn_{code}",
                on_click=toggle_state,
                args=(state_key,),
                use_container_width=True,
                type="primary" if is_on else "secondary"
            )

    return is_on


def render_choice_cards(options, state_key, key_prefix):
    """Single-choice cards (washing preference / payment). Inactive options
    are shown blurred and cannot be picked. Returns the chosen name."""

    active_names = [o["name"] for o in options if o["active"]]

    if st.session_state.get(state_key) not in active_names:
        st.session_state[state_key] = active_names[0] if active_names else ""

    chosen = st.session_state[state_key]
    columns = st.columns(3)

    for index, opt in enumerate(options):

        is_chosen = opt["active"] and opt["name"] == chosen

        with columns[index % 3]:

            with st.container(key=f"pay_card_{key_prefix}{opt['id']}"):

                st.markdown(
                    option_card_html(opt["name"], opt["description"],
                                     is_chosen, opt["active"]),
                    unsafe_allow_html=True
                )

                if not opt["active"]:
                    st.button("Unavailable",
                              key=f"pay_btn_{key_prefix}{opt['id']}",
                              use_container_width=True, disabled=True)
                else:
                    st.button(
                        "Selected" if is_chosen else "Choose",
                        key=f"pay_btn_{key_prefix}{opt['id']}",
                        on_click=set_choice,
                        args=(state_key, opt["name"]),
                        use_container_width=True,
                        type="primary" if is_chosen else "secondary"
                    )

    return st.session_state[state_key]


def service_card_html(service, is_selected=False, available=True):

    name = html.escape(str(service[1]))
    description = html.escape(str(service[2] or "Laundry service"))
    price = float(service[3])

    if not available:
        return (
            '<div class="svc-wrap">'
            '<div class="svc-card unavailable">'
            f'<div class="svc-name">{name}</div>'
            f'<div class="svc-desc">{description}</div>'
            f'<div class="svc-price">₱{price:,.2f} / kg</div>'
            '</div>'
            '<div class="svc-unavail">Unavailable</div>'
            '</div>'
        )

    badge = '<div class="svc-badge">Selected</div>' if is_selected else ""
    selected_class = " selected" if is_selected else ""

    return (
        f'<div class="svc-card{selected_class}">'
        f'{badge}'
        f'<div class="svc-name">{name}</div>'
        f'<div class="svc-desc">{description}</div>'
        f'<div class="svc-price">₱{price:,.2f} / kg</div>'
        f'</div>'
    )


def render_ordering_closed(all_services):
    """Every service is switched off: no new orders can be placed."""

    with st.container(key="nl_section_closed"):

        st.markdown(
            '<div class="nl-closed">'
            '<div class="nl-closed-title">'
            'Online ordering is currently closed</div>'
            '<div class="nl-closed-text">All of our laundry services are '
            'unavailable right now. Please check back later.</div>'
            '</div>',
            unsafe_allow_html=True
        )

        columns = st.columns(2)

        for index, service in enumerate(all_services):

            with columns[index % 2]:
                st.markdown(
                    service_card_html(service, available=False),
                    unsafe_allow_html=True
                )


def render():

    load_new_laundry_css()

    st.title("New Laundry Order")

    if st.session_state.get("submitted_order_id") is not None:
        render_order_submitted(st.session_state["submitted_order_id"])
        return

    all_services = get_all_services()

    if not all_services:
        st.warning("No available laundry services at the moment.")
        return

    services = [service for service in all_services if service[4]]

    if not services:
        render_ordering_closed(all_services)
        return

    service_ids = [service[0] for service in services]

    if st.session_state.get("selected_laundry_service") not in service_ids:
        st.session_state.selected_laundry_service = services[0][0]

    if "payment_preference_choice" not in st.session_state:
        st.session_state["payment_preference_choice"] = ""

    selected_addons = []

    account = customer_auth.current_user()

    if account:
        st.session_state["new_laundry_first_name"] = account["first"]
        st.session_state["new_laundry_last_name"] = account["last"]

    with st.container(key="new_laundry_card"):

        form_col, summary_col = st.columns([1.9, 1.1], gap="large")

        with form_col:

            with st.container(key="nl_section_1"):

                section_header(
                    1, "Customer Information",
                    "Tell us who the laundry belongs to."
                )

                name_col1, name_col2 = st.columns(2)

                with name_col1:
                    first_name = st.text_input(
                        "First Name *",
                        placeholder="Enter first name",
                        key="new_laundry_first_name",
                        disabled=bool(account)
                    )

                with name_col2:
                    last_name = st.text_input(
                        "Last Name *",
                        placeholder="Enter last name",
                        key="new_laundry_last_name",
                        disabled=bool(account)
                    )

                customer_name = f"{last_name.strip()}, {first_name.strip()}"

                contact = st.text_input(
                    "Contact Number *",
                    placeholder="Enter your mobile number",
                    key="new_laundry_contact"
                )

                customer_location = st.text_input(
                    "Customer Location *",
                    placeholder="House No., Street, Barangay, Municipality",
                    key="new_laundry_location"
                )

            with st.container(key="nl_section_2"):

                section_header(
                    2, "Select Laundry Service",
                    "Prices are charged per kilogram."
                )

                service_columns = st.columns(2)

                for index, service in enumerate(all_services):

                    service_id = service[0]
                    is_available = bool(service[4])

                    is_selected = (
                        is_available
                        and st.session_state.selected_laundry_service
                        == service_id
                    )

                    with service_columns[index % 2]:

                        with st.container(key=f"service_card_{service_id}"):

                            st.markdown(
                                service_card_html(
                                    service, is_selected, is_available
                                ),
                                unsafe_allow_html=True
                            )

                            if not is_available:

                                st.button(
                                    "Unavailable",
                                    key=f"choose_service_{service_id}",
                                    use_container_width=True,
                                    disabled=True
                                )

                            elif st.button(
                                "Selected" if is_selected else "Choose Service",
                                key=f"choose_service_{service_id}",
                                use_container_width=True,
                                type="primary" if is_selected else "secondary"
                            ):
                                st.session_state.selected_laundry_service = (
                                    service_id
                                )
                                st.rerun()

                selected_service = next(
                    service for service in services
                    if service[0] == st.session_state.selected_laundry_service
                )

            with st.container(key="nl_section_3"):

                section_header(
                    3, "Laundry Details",
                    "How much laundry, and anything we should know?"
                )

                estimated_weight = st.number_input(
                    "Estimated Laundry Weight (kg)",
                    min_value=0.5,
                    max_value=100.0,
                    value=3.0,
                    step=0.5,
                    key="new_laundry_weight"
                )

                separate_whites_coloreds = st.checkbox(
                    "Separate white and colored clothes",
                    key="new_laundry_separate"
                )

                notes = st.text_area(
                    "Special Care Notes",
                    placeholder="Enter special instructions...",
                    height=85,
                    key="new_laundry_notes"
                )

            with st.container(key="nl_section_4"):

                section_header(4, "Washing Preferences",
                               "Choose your detergent preference.")

                detergent_preference = render_choice_cards(
                    store.get_options(store.DETERGENT),
                    "new_laundry_detergent", "det"
                ) or "Standard"

            with st.container(key="nl_section_5"):

                section_header(
                    5, "Additional Services",
                    "Select the additional services you want."
                )

                addon_options = store.get_options(store.ADDON)

                groups = []
                for opt in addon_options:
                    if opt["group"] not in groups:
                        groups.append(opt["group"])

                for group in groups:

                    if group:
                        st.markdown(
                            f'<div class="nl-group">'
                            f'{html.escape(group)}</div>',
                            unsafe_allow_html=True
                        )

                    group_options = [o for o in addon_options
                                     if o["group"] == group]
                    columns = st.columns(3)
                    hanger_on = False

                    for index, opt in enumerate(group_options):

                        is_hanger = opt["code"] == "hanger"
                        price_text = (
                            f"From +₱{opt['price']:,.0f}" if is_hanger
                            else f"+₱{opt['price']:,.2f}".replace(".00", "")
                        )

                        with columns[index % 3]:
                            is_on = render_addon_card(
                                opt["id"], opt["name"], price_text,
                                opt["active"]
                            )

                        if is_on and is_hanger:
                            hanger_on = True
                        elif is_on:
                            selected_addons.append({
                                "name": opt["name"],
                                "price": float(opt["price"]),
                                "quantity": 1
                            })

                    if hanger_on:

                        hanger_col1, hanger_col2 = st.columns(2)

                        with hanger_col1:
                            hanger_option = st.radio(
                                "Hanger Service Option",
                                ["Per Piece (+₱5 each)", "Per Load (+₱30)"],
                                key="new_laundry_hanger_option"
                            )

                        if hanger_option == "Per Piece (+₱5 each)":

                            with hanger_col2:
                                hanger_quantity = st.number_input(
                                    "Number of Clothes",
                                    min_value=1,
                                    max_value=100,
                                    value=1,
                                    step=1,
                                    key="new_laundry_hanger_qty"
                                )

                            selected_addons.append({
                                "name": "Hanger Service",
                                "price": 5.00,
                                "quantity": int(hanger_quantity)
                            })

                        else:

                            selected_addons.append({
                                "name": "Hanger Service",
                                "price": 30.00,
                                "quantity": 1
                            })

            with st.container(key="nl_section_6"):

                section_header(
                    6, "Payment Preference",
                    "Choose how you plan to pay at the shop."
                )

                render_choice_cards(
                    store.get_options(store.PAYMENT),
                    "payment_preference_choice", "pm"
                )

                payment_preference = (
                    st.session_state["payment_preference_choice"] or "Cash"
                )

                st.markdown(
                    '<p class="nl-note">Payment will be completed at the '
                    'shop after staff confirms the actual laundry weight '
                    'and final price.</p>',
                    unsafe_allow_html=True
                )

        with summary_col:

            with st.container(key="nl_summary"):

                section_header(7, "Order Summary")

                service_price = float(selected_service[3])
                service_total = estimated_weight * service_price

                add_ons_total = sum(
                    item["price"] * item["quantity"]
                    for item in selected_addons
                )

                estimated_total = service_total + add_ons_total

                st.html(
                    f"""
                    <div style="
                        background-color: #10132F;
                        background-image: linear-gradient(135deg, #10132F, #1B2A5E);
                        border-radius: 14px;
                        padding: 18px 20px;
                        margin: 6px 0 12px 0;
                        color: #FFFFFF;
                    ">
                        <div style="
                            color: #FFFFFF;
                            font-size: 14px;
                        ">
                            Estimated Total
                        </div>

                        <div style="
                            color: #FFFFFF;
                            font-size: 34px;
                            font-weight: 700;
                            margin: 4px 0;
                        ">
                            ₱{estimated_total:,.2f}
                        </div>

                        <div style="
                            color: #FFFFFF;
                            font-size: 13px;
                        ">
                            Final amount will be confirmed by staff.
                        </div>
                    </div>
                    """
                )

                receipt = (
                    '<div class="nl-receipt">'
                    '<div class="nl-row"><div>Service</div>'
                    f'<div>{html.escape(str(selected_service[1]))}</div></div>'
                    '<div class="nl-row"><div>Estimated Weight</div>'
                    f'<div>{estimated_weight:.1f} kg</div></div>'
                    '<div class="nl-row"><div>Service Amount</div>'
                    f'<div>₱{service_total:,.2f}</div></div>'
                    '<div class="nl-label">Selected Add-ons</div>'
                )

                if selected_addons:

                    for item in selected_addons:

                        item_total = item["price"] * item["quantity"]
                        item_name = html.escape(str(item["name"]))

                        if item["quantity"] > 1:
                            item_name += f" × {item['quantity']}"

                        receipt += (
                            f'<div class="nl-row"><div>{item_name}</div>'
                            f'<div>₱{item_total:,.2f}</div></div>'
                        )

                else:
                    receipt += (
                        '<div class="nl-row muted">'
                        '<div>No add-ons selected.</div><div></div></div>'
                    )

                receipt += (
                    '<div class="nl-row"><div>Add-ons Total</div>'
                    f'<div>₱{add_ons_total:,.2f}</div></div>'
                    '<div class="nl-row"><div>Payment</div>'
                    f'<div>{html.escape(payment_preference)}</div></div>'
                    '</div>'
                )

                st.markdown(receipt, unsafe_allow_html=True)

                st.info(
                    "After submitting your online order, bring your laundry "
                    "to the shop and present your order reference."
                )

                submitted = st.button(
                    "Confirm Laundry Order",
                    type="primary",
                    use_container_width=True,
                    key="confirm_laundry_order"
                )

                if submitted:

                    block = customer_auth.order_block()

                    if block:
                        st.error(block[1])

                    elif not first_name.strip():
                        st.error("Please enter your first name.")

                    elif not last_name.strip():
                        st.error("Please enter your last name.")

                    elif not contact.strip():
                        st.error("Please enter your contact number.")

                    elif not customer_location.strip():
                        st.error("Please enter your location.")

                    else:

                        new_order_id = None

                        try:
                            new_order_id = create_order(
                                customer_name=customer_name.strip(),
                                contact=contact.strip(),
                                service_id=selected_service[0],
                                service_name=selected_service[1],
                                estimated_kg=estimated_weight,
                                notes=notes.strip(),
                                separate_whites_coloreds=separate_whites_coloreds,
                                detergent_preference=detergent_preference,
                                payment_preference=payment_preference,
                                customer_location=customer_location.strip(),
                                add_ons=selected_addons
                            )

                            customer_auth.link_order(
                                new_order_id, customer_auth.current_user()["id"]
                            )

                            st.session_state["submitted_order_id"] = (
                                new_order_id
                            )

                        except Exception as error:
                            st.error(f"Unable to submit your order: {error}")

                        if new_order_id is not None:
                            st.rerun()