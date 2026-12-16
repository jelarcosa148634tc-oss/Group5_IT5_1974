import math
import time

import streamlit as st

WAIT_SECONDS = 10

HAS_FRAGMENT = hasattr(st, "fragment")

CSS = """<style>
[class*="st-key-rm_cancel"] button {
    height: 52px !important; border-radius: 12px !important;
    background: #2563A8 !important; border: none !important;
    box-shadow: 0 6px 16px rgba(37, 99, 168, 0.35) !important;
}
[class*="st-key-rm_cancel"] button p {
    color: #FFFFFF !important; font-size: 17px !important;
    font-weight: 800 !important;
}
[class*="st-key-rm_cancel"] button:hover { background: #173F73 !important; }
[class*="st-key-rm_yes"] button {
    height: 52px !important; border-radius: 12px !important;
    background: #FFFFFF !important; border: 2px solid #D92D20 !important;
}
[class*="st-key-rm_yes"] button p {
    color: #B42318 !important; font-size: 16px !important;
    font-weight: 800 !important;
}
[class*="st-key-rm_yes"] button:disabled {
    background: #F2F4F7 !important; border-color: #D0D5DD !important;
}
[class*="st-key-rm_yes"] button:disabled p { color: #98A2B3 !important; }
[class*="st-key-rm_yes"] button:not(:disabled):hover {
    background: #D92D20 !important;
}
[class*="st-key-rm_yes"] button:not(:disabled):hover p {
    color: #FFFFFF !important;
}
[data-testid="stMain"] div[class*="st-key-remove_"] button,
[data-testid="stMain"] div[class*="st-key-deactivate_"] button,
[data-testid="stMain"] div[class*="st-key-activate_"] button {
    height: 52px !important; min-height: 52px !important;
    border-radius: 12px !important;
}
[data-testid="stMain"] div[class*="st-key-remove_"] button[kind] {
    background: #FDE8E7 !important; border: 1.5px solid #D92D20 !important;
    padding: 0 6px !important; box-shadow: none !important;
}
[data-testid="stMain"] div[class*="st-key-remove_"] button[kind] p {
    color: #B42318 !important; font-size: 16px !important;
    font-weight: 800 !important;
}
[data-testid="stMain"] div[class*="st-key-remove_"] button[kind]:hover {
    background: #D92D20 !important;
}
[data-testid="stMain"] div[class*="st-key-remove_"] button[kind]:hover p {
    color: #FFFFFF !important;
}
div[class*="st-key-notice_ok"] button[kind] {
    height: 50px !important; border-radius: 12px !important;
    background: #2563A8 !important; border: none !important;
}
div[class*="st-key-notice_ok"] button[kind] p {
    color: #FFFFFF !important; font-weight: 800 !important;
    font-size: 16px !important;
}
</style>"""


def load_css():
    st.markdown(CSS, unsafe_allow_html=True)


def _body(item_label, name, remover, flash_key):
    """Dialog content. Runs as a fragment, so only this part refreshes
    every second while the countdown is running."""

    started = st.session_state.get("rm_started", time.time())
    remaining = max(0, math.ceil(WAIT_SECONDS - (time.time() - started)))

    st.markdown(
        f"**Are you sure you want to remove this {item_label.lower()}?**"
    )
    st.markdown(
        f'<div style="background:#FDE8E7;border:1px solid #F4B4AF;'
        f'border-radius:12px;padding:12px 16px;color:#7A1A12;'
        f'font-size:16px;font-weight:700;">{_esc(name)}</div>',
        unsafe_allow_html=True
    )
    st.caption(
        "This cannot be undone. Old orders keep their own details."
    )

    cancel_col, yes_col = st.columns(2)

    with cancel_col:
        with st.container(key="rm_cancel_box"):
            if st.button("Cancel", key="rm_cancel_btn",
                         use_container_width=True):
                st.rerun()

    can_confirm = remaining == 0
    clickable = can_confirm or not HAS_FRAGMENT

    with yes_col:
        with st.container(key="rm_yes_box"):
            label = (
                "Yes, remove" if can_confirm
                else f"Yes, remove ({remaining}s)"
            )
            confirmed = st.button(
                label, key="rm_yes_btn", use_container_width=True,
                disabled=not clickable
            )

    if confirmed:

        remaining = max(0, math.ceil(WAIT_SECONDS - (time.time() - started)))

        if remaining > 0:
            st.warning(f"Please wait {remaining} more second(s).")
            return

        ok, message = remover()

        if ok:
            st.session_state[flash_key] = message
            st.rerun()
        else:
            st.error(message)


if HAS_FRAGMENT:
    try:
        _body_ticking = st.fragment(run_every=1)(_body)
    except TypeError:
        _body_ticking = st.fragment(_body)
else:
    _body_ticking = _body


@st.dialog("Remove permanently?")
def _confirm_dialog(item_label, name, remover, flash_key):

    load_css()
    _body_ticking(item_label, name, remover, flash_key)


def _esc(text):
    import html
    return html.escape(str(text))


@st.dialog("Cannot remove")
def _notice_dialog(message):

    load_css()

    st.markdown(
        f'<div style="background:#FFF1F0;border:1px solid #F4B4AF;'
        f'border-radius:12px;padding:16px 18px;color:#7A1A12;'
        f'font-size:16px;font-weight:600;line-height:1.5;">'
        f'{_esc(message)}</div>',
        unsafe_allow_html=True
    )

    with st.container(key="notice_ok_box"):
        if st.button("OK", key="notice_ok_btn", use_container_width=True):
            st.rerun()


@st.dialog("Success")
def _success_dialog(message, note=""):

    load_css()

    st.markdown(
        f'<div style="background:#E8F7EE;border:1px solid #BFE6CE;'
        f'border-radius:12px;padding:18px 20px;color:#14633B;'
        f'font-size:17px;font-weight:700;line-height:1.5;">'
        f'&#10003;&nbsp; {_esc(message)}</div>',
        unsafe_allow_html=True
    )

    if note:
        st.markdown(
            f'<div style="background:#EAF3FF;border:1px solid #BCD6F5;'
            f'border-radius:12px;padding:16px 20px;color:#1E3F8F;'
            f'font-size:16px;font-weight:600;line-height:1.5;'
            f'margin-top:10px;">{_esc(note)}</div>',
            unsafe_allow_html=True
        )

    with st.container(key="notice_ok_success"):
        if st.button("OK", key="success_ok_btn", use_container_width=True):
            st.rerun()


def show_success(message, note=""):
    """A success pop-up in the middle of the screen (optional blue note)."""
    _success_dialog(message, note)


def show_notice(message):
    """A pop-up message in the middle of the screen."""
    _notice_dialog(message)


@st.dialog("Are you sure?")
def _simple_confirm_dialog(heading, name, note, yes_label, remover, flash_key):

    load_css()

    st.markdown(f"**{_esc(heading)}**")
    st.markdown(
        f'<div style="background:#FDE8E7;border:1px solid #F4B4AF;'
        f'border-radius:12px;padding:12px 16px;color:#7A1A12;'
        f'font-size:16px;font-weight:700;">{_esc(name)}</div>',
        unsafe_allow_html=True
    )

    if note:
        st.caption(note)

    back_col, yes_col = st.columns(2)

    with back_col:
        with st.container(key="rm_cancel_box"):
            if st.button("Back", key="rm_cancel_btn", use_container_width=True):
                st.rerun()

    with yes_col:
        with st.container(key="rm_yes_box"):
            if st.button(yes_label, key="rm_yes_btn", use_container_width=True):
                ok, message = remover()

                if ok:
                    st.session_state[flash_key] = message
                    st.rerun()
                else:
                    st.error(message)


def ask_to_confirm(heading, name, note, yes_label, remover, flash_key):
    """A plain "Are you sure?" pop-up (no waiting time)."""
    _simple_confirm_dialog(heading, name, note, yes_label, remover, flash_key)


def ask_to_remove(item_label, name, remover, flash_key):
    """Open the confirmation dialog.

    remover: function returning (ok, message). Called only after the
    10-second wait and the final "Yes, remove" click.
    """
    st.session_state["rm_started"] = time.time()
    _confirm_dialog(item_label, name, remover, flash_key)