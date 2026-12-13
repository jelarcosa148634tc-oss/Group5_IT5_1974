import sqlite3
from datetime import datetime
from pathlib import Path
import streamlit as st
import ui_kit as ui

DB_PATH = Path(__file__).resolve().parent.parent / "laundry.db"

SHIFT_OPTIONS = [
    "Opening Shift (8:00 AM - 5:00 PM)",
    "Closing Shift (1:00 PM - 9:00 PM)",
    "Full Day (8:00 AM - 9:00 PM)",
]

ROLE_OPTIONS = [
    "Laundry Attendant",
    "Senior Attendant",
    "Wash & Fold Specialist",
    "Cashier / Front Desk",
]


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS staff_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            contact TEXT,
            role_title TEXT DEFAULT 'Laundry Attendant',
            shift TEXT DEFAULT 'Opening Shift (8:00 AM - 5:00 PM)',
            active INTEGER DEFAULT 1,
            created_at TEXT NOT NULL
        )
    """)
    count = conn.execute("SELECT COUNT(*) FROM staff_accounts").fetchone()[0]
    if count == 0:
        now = datetime.now().strftime("%Y-%m-%d %I:%M %p")
        defaults = [
            ("Maria Santos", "msantos", "0917-452-8810", "Senior Attendant", "Opening Shift (8:00 AM - 5:00 PM)", 1, now),
            ("Carlos Reyes", "creyes", "0918-903-1124", "Wash & Fold Specialist", "Closing Shift (1:00 PM - 9:00 PM)", 1, now),
        ]
        conn.executemany("""
            INSERT INTO staff_accounts (full_name, username, contact, role_title, shift, active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, defaults)

    conn.execute("UPDATE staff_accounts SET shift = 'Opening Shift (8:00 AM - 5:00 PM)' WHERE shift LIKE 'Morning%'")
    conn.execute("UPDATE staff_accounts SET shift = 'Closing Shift (1:00 PM - 9:00 PM)' WHERE shift LIKE 'Afternoon%'")
    conn.execute("UPDATE staff_accounts SET shift = 'Full Day (8:00 AM - 9:00 PM)' WHERE shift LIKE 'Full Day%'")
    conn.commit()
    return conn


def _get_staff():
    with _connect() as conn:
        return conn.execute("""
            SELECT id, full_name, username, contact, role_title, shift, active, created_at
            FROM staff_accounts
            ORDER BY active DESC, id ASC
        """).fetchall()


def _add_staff(full_name, username, contact, role_title, shift):
    with _connect() as conn:
        conn.execute("""
            INSERT INTO staff_accounts (full_name, username, contact, role_title, shift, active, created_at)
            VALUES (?, ?, ?, ?, ?, 1, ?)
        """, (
            full_name.strip(),
            username.strip().lower(),
            contact.strip(),
            role_title,
            shift,
            datetime.now().strftime("%Y-%m-%d %I:%M %p"),
        ))
        conn.commit()


def _update_staff(staff_id, full_name, username, contact, role_title, shift):
    with _connect() as conn:
        conn.execute("""
            UPDATE staff_accounts
            SET full_name = ?, username = ?, contact = ?, role_title = ?, shift = ?
            WHERE id = ?
        """, (full_name.strip(), username.strip().lower(), contact.strip(), role_title, shift, staff_id))
        conn.commit()


def _toggle_staff_status(staff_id, new_status):
    with _connect() as conn:
        conn.execute("UPDATE staff_accounts SET active = ? WHERE id = ?", (new_status, staff_id))
        conn.commit()


def render():
    ui.load_ui_css("admin")

    st.markdown("""
        <style>
        div.stButton > button[kind="primary"],
        div[data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background-color: #168BD2 !important;
            border-color: #168BD2 !important;
            color: #FFFFFF !important;
        }
        div.stButton > button[kind="primary"]:hover,
        div[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
            background-color: #1274B0 !important;
            border-color: #1274B0 !important;
        }
        </style>
    """, unsafe_allow_html=True)

    staff_list = _get_staff()
    total_staff = len(staff_list)
    active_count = sum(1 for s in staff_list if s[6] == 1)
    inactive_count = total_staff - active_count

    ui.page_header(
        "Manage Staff",
        "Add new staff accounts, update staff details, and manage shop access.",
        pill=f"{active_count} Active Staff"
    )

    ui.stat_cards([
        {
            "title": "Total Staff Accounts",
            "value": total_staff,
            "note": "All registered shop personnel",
            "icon": "dashboard.png",
            "start": "#10132F", "end": "#1B2A5E",
        },
        {
            "title": "Active Accounts",
            "value": active_count,
            "note": "Authorized to access Staff Panel",
            "icon": "green_clean_clothes.png",
            "start": "#187A41", "end": "#2A9D5C",
        },
        {
            "title": "Inactive Accounts",
            "value": inactive_count,
            "note": "Deactivated or on leave",
            "icon": "red_clipboard.png",
            "start": "#B94F06", "end": "#D9690F",
        },
    ])

    with st.expander("Add New Staff Account", expanded=False):
        with st.form("add_staff_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                full_name = st.text_input("Full Name *", placeholder="e.g., Juan Dela Cruz")
                contact = st.text_input("Contact Number *", placeholder="e.g., 0917-123-4567")
            with c2:
                username = st.text_input("Username *", placeholder="e.g., jdelacruz")
                role_title = st.selectbox("Position / Role", ROLE_OPTIONS)
            shift = st.selectbox("Assigned Shift", SHIFT_OPTIONS)
            submitted = st.form_submit_button("Create Staff Account", type="primary", use_container_width=True)
            if submitted:
                if not full_name.strip() or not username.strip():
                    st.error("Full Name and Username are required.")
                else:
                    try:
                        _add_staff(full_name, username, contact, role_title, shift)
                        st.success(f"Staff account for {full_name.strip()} has been created.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("That username is already taken. Please choose another.")

    ui.section_title("Staff Directory", total_staff)

    f1, f2 = st.columns([2, 1])
    with f1:
        query = st.text_input("Search staff", placeholder="Search by name, username, or position...", label_visibility="collapsed")
    with f2:
        status_filter = st.selectbox("Filter status", ["All Accounts", "Active Only", "Inactive Only"], label_visibility="collapsed")

    filtered = []
    for s in staff_list:
        if status_filter == "Active Only" and s[6] != 1:
            continue
        if status_filter == "Inactive Only" and s[6] != 0:
            continue
        if query.strip():
            haystack = f"{s[1]} {s[2]} {s[3]} {s[4]} {s[5]}".lower()
            if query.strip().lower() not in haystack:
                continue
        filtered.append(s)

    if not filtered:
        st.info("No matching staff accounts found.")
        return

    for s in filtered:
        staff_id, s_name, s_user, s_contact, s_role, s_shift, s_active, s_created = s
        status_pill = (
            ui.badge("Active", "#DCFCE7", "#166534")
            if s_active == 1
            else ui.badge("Inactive", "#FEE2E2", "#991B1B")
        )

        card_html = (
            f'<div style="background:#FFFFFF;border:1px solid #DCE8EE;border-radius:14px;'
            f'padding:16px 20px;margin-top:8px;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">'
            f'<div><div class="k-ref">{ui.esc(s_name)} '
            f'<span style="font-size:13px;color:#64748B;font-weight:500;">(@{ui.esc(s_user)})</span></div>'
            f'<div class="k-date">Added: {ui.esc(s_created)}</div></div>'
            f'<div>{status_pill}</div></div>'
            + ui.tiles([
                ("Position", ui.esc(s_role)),
                ("Contact Number", ui.esc(s_contact or "Not provided")),
                ("Assigned Shift", ui.esc(s_shift)),
            ])
            + "</div>"
        )
        st.markdown(card_html, unsafe_allow_html=True)

        b1, b2 = st.columns([3, 1])
        with b1:
            with st.expander(f"Edit Information — {s_name}"):
                with st.form(f"edit_staff_{staff_id}"):
                    ec1, ec2 = st.columns(2)
                    with ec1:
                        new_name = st.text_input("Full Name", value=s_name, key=f"en_{staff_id}")
                        new_contact = st.text_input("Contact Number", value=s_contact or "", key=f"ec_{staff_id}")
                    with ec2:
                        new_user = st.text_input("Username", value=s_user, key=f"eu_{staff_id}")
                        role_idx = ROLE_OPTIONS.index(s_role) if s_role in ROLE_OPTIONS else 0
                        new_role = st.selectbox("Position / Role", ROLE_OPTIONS, index=role_idx, key=f"er_{staff_id}")
                    shift_idx = SHIFT_OPTIONS.index(s_shift) if s_shift in SHIFT_OPTIONS else 0
                    new_shift = st.selectbox("Assigned Shift", SHIFT_OPTIONS, index=shift_idx, key=f"es_{staff_id}")

                    if st.form_submit_button("Save Changes", use_container_width=True):
                        if not new_name.strip() or not new_user.strip():
                            st.error("Name and username cannot be empty.")
                        else:
                            try:
                                _update_staff(staff_id, new_name, new_user, new_contact, new_role, new_shift)
                                st.success("Staff details updated.")
                                st.rerun()
                            except sqlite3.IntegrityError:
                                st.error("Username already exists.")
        with b2:
            if s_active == 1:
                if st.button("Deactivate", key=f"deact_{staff_id}", use_container_width=True):
                    _toggle_staff_status(staff_id, 0)
                    st.rerun()
            else:
                if st.button("Activate", key=f"act_{staff_id}", type="primary", use_container_width=True):
                    _toggle_staff_status(staff_id, 1)
                    st.rerun()