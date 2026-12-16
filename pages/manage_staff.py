import html

import streamlit as st

import auth_store
import confirm_remove
import ui_kit as ui

CSS = """<style>
.ms-code {
    background: #EAF2FD; border: 2px dashed #2F80D0; border-radius: 14px;
    padding: 18px 20px; margin: 10px 0 6px 0; text-align: center;
}
.ms-code-value {
    font-family: Consolas, "Courier New", monospace; font-size: 38px;
    font-weight: 900; letter-spacing: .08em; color: #10132F;
}
.ms-code-note { color: #374151; font-size: 16px; font-weight: 600; margin-top: 6px; }
.ms-help { color: #374151; font-size: 16px; margin-bottom: 8px; }
.ms-row {
    display: grid; grid-template-columns: 1.6fr 1.5fr 1.3fr 1fr;
    gap: 10px; align-items: center; padding: 12px 14px;
    border-bottom: 1px solid #EEF1F5; color: #1F2937; font-size: 15px;
}
.ms-head {
    background: #F5F7FA; border-radius: 12px; color: #6B7280;
    font-size: 13px; font-weight: 800; letter-spacing: .05em;
    border-bottom: none;
}
.ms-mono { font-family: Consolas, "Courier New", monospace; font-weight: 800; }
.ms-stat-label { color: #6B7280; font-size: 16px; font-weight: 700; }
.ms-stat-value { color: #10132F; font-size: 44px; font-weight: 900; margin-top: 6px; line-height: 1.1; }
.ms-th { color: #6B7280; font-size: 13px; font-weight: 800; letter-spacing: .05em; padding: 10px 6px; }
.ms-td { color: #1F2937; font-size: 16px; padding: 10px 6px; font-weight: 600; }
.ms-td small { color: #6B7280; font-size: 14px; font-weight: 500; }
.ms-empty { color: #6B7280; font-size: 16px; padding: 22px 8px; text-align: center; }
</style>"""


def stamp(dt):
    return f"{dt:%b} {dt.day}, {dt.year} {dt:%I:%M %p}"


def render():

    ui.load_ui_css("admin")
    confirm_remove.load_css()
    st.markdown(CSS, unsafe_allow_html=True)

    auth_store.ensure_tables()

    flash = st.session_state.pop("staff_flash", None)

    if flash:
        confirm_remove.show_success(flash)

    ui.page_header(
        "Manage Staff",
        "Create Staff Access Codes and manage the staff accounts."
    )

    with st.container(key="kc_staff_code"):

        ui.section_title("Staff Access Code")

        st.markdown(
            '<div class="ms-help">Give a new staff member a code. They use '
            'it in <b>Register as Staff</b> on the login page. Each code '
            f'works <b>once</b> and expires in <b>{auth_store.CODE_HOURS} '
            'hours</b>.</div>',
            unsafe_allow_html=True
        )

        if st.button("Generate New Code", key="gen_code", type="primary"):
            code, expires = auth_store.generate_code()
            st.session_state["new_code"] = (code, expires)

        latest = st.session_state.get("new_code")

        if latest:
            code, expires = latest

            st.markdown(
                '<div class="ms-code">'
                f'<div class="ms-code-value">{html.escape(code)}</div>'
                f'<div class="ms-code-note">Valid until {stamp(expires)} '
                f'({auth_store.CODE_HOURS} hours)</div></div>',
                unsafe_allow_html=True
            )

            st.caption("Tap the copy icon on the box below to copy the code.")
            st.code(code, language=None)

    people = auth_store.list_directory()
    staff_n = sum(p["role"] == "staff" for p in people)
    admin_n = sum(p["role"] == "admin" for p in people)

    left, right = st.columns(2, gap="large")

    with left:
        with st.container(key="kc_stat_staff"):
            st.markdown('<div class="ms-stat-label">Total Staff</div>'
                        f'<div class="ms-stat-value">{staff_n}</div>',
                        unsafe_allow_html=True)

    with right:
        with st.container(key="kc_stat_admin"):
            st.markdown('<div class="ms-stat-label">Total Administrators</div>'
                        f'<div class="ms-stat-value">{admin_n}</div>',
                        unsafe_allow_html=True)

    with st.container(key="kc_staff_list"):

        head_l, head_r = st.columns([5, 1])

        with head_l:
            ui.section_title("Staff Directory", len(people))

        with head_r:
            if st.button("Refresh", key="ms_refresh",
                         use_container_width=True):
                st.rerun()

        widths = [3, 3, 1.3, 1.8, 1.3]

        cols = st.columns(widths)
        for col, text in zip(cols, ["FULL NAME", "EMAIL", "ROLE",
                                    "DATE CREATED", ""]):
            col.markdown(f'<div class="ms-th">{text}</div>',
                         unsafe_allow_html=True)

        for person in people:

            cols = st.columns(widths, vertical_alignment="center")

            is_staff = person["role"] == "staff"

            cols[0].markdown(
                f'<div class="ms-td">{html.escape(person["name"])}</div>',
                unsafe_allow_html=True)
            cols[1].markdown(
                f'<div class="ms-td"><small>{html.escape(person["email"])}'
                '</small></div>', unsafe_allow_html=True)
            cols[2].markdown(
                '<div class="ms-td">'
                + (ui.badge("staff", "#E5E7EB", "#374151") if is_staff
                   else ui.badge("admin", "#FFEDD5", "#C2410C"))
                + '</div>', unsafe_allow_html=True)
            cols[3].markdown(
                f'<div class="ms-td">{person["created"]:%m/%d/%Y}</div>',
                unsafe_allow_html=True)

            if is_staff:
                with cols[4]:
                    if st.button("Remove", key=f"remove_staff_{person['id']}",
                                 use_container_width=True):

                        def remover(user_id=person["id"]):
                            return auth_store.remove_staff(user_id)

                        confirm_remove.ask_to_remove(
                            "Staff Account", person["name"], remover,
                            "staff_flash"
                        )

        if not staff_n:
            st.markdown(
                '<div class="ms-empty">No staff accounts yet. Generate a '
                'code and give it to your staff.</div>',
                unsafe_allow_html=True)

    with st.container(key="kc_code_list"):

        codes = auth_store.list_codes()

        ui.section_title("Recent Access Codes", len(codes))

        if not codes:
            st.markdown('<div class="ms-empty">No codes yet.</div>',
                        unsafe_allow_html=True)

        else:
            colors = {
                "Active": ("#DCFCE7", "#166534"),
                "Used": ("#DBEAFE", "#1E40AF"),
                "Expired": ("#E5E7EB", "#4B5563"),
            }

            rows = (
                '<div class="ms-row ms-head"><div>CODE</div>'
                '<div>EXPIRES</div><div>USED BY</div><div>STATUS</div></div>'
            )

            for item in codes:
                bg, fg = colors[item["status"]]

                rows += (
                    '<div class="ms-row">'
                    f'<div class="ms-mono">{html.escape(item["code"])}</div>'
                    f'<div>{stamp(item["expires"])}</div>'
                    f'<div>{html.escape(item["used_by"] or "—")}</div>'
                    f'<div>{ui.badge(item["status"], bg, fg)}</div></div>'
                )

            st.markdown(rows, unsafe_allow_html=True)