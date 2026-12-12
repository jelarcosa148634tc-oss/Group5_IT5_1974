import streamlit as st

import ui_kit as ui


PLANNED = [
    (
        "+",
        "Add staff accounts",
        "Create accounts for new staff members of the shop."
    ),
    (
        "✎",
        "Edit staff information",
        "Update a staff member's name, contact details and role."
    ),
    (
        "⏻",
        "Activate or deactivate accounts",
        "Control who can access the Staff panel without deleting records."
    ),
]


def render():

    ui.load_ui_css("admin")

    ui.page_header(
        "Manage Staff",
        "Add, edit, and manage staff accounts.",
        pill="Coming soon"
    )

    with st.container(key="kc_staff_soon"):

        ui.section_title("Staff management is under development")

        items = "".join(
            '<div class="k-todo">'
            f'<div class="k-todo-icon">{icon}</div>'
            '<div>'
            f'<div class="k-todo-title">{ui.esc(title)}</div>'
            f'<div class="k-todo-text">{ui.esc(text)}</div>'
            '</div></div>'
            for icon, title, text in PLANNED
        )

        st.markdown(items, unsafe_allow_html=True)

        st.markdown(
            ui.callout(
                "These features will be available in a future update.",
                "info"
            ),
            unsafe_allow_html=True
        )