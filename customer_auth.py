"""Customer accounts for the customer website.  Lives in the project ROOT.

* Visitors can look around, but they must log in before they can fill in
  or send a laundry order.
* A customer can have ONE waiting online order at a time.  The order is
  valid until the store closes (7:00 PM).  If the laundry is not brought to
  the shop by then, the request expires.  After 7:00 PM nobody can send a
  new order (the store is closed).
* Old orders (made before accounts existed) are NOT touched.  They stay in
  the database for staff and admin, but they do not belong to any account.
* Passwords are stored as salted PBKDF2-SHA256 hashes.

New tables are created automatically in laundry.db - database.py is not touched.
"""

import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta

import streamlit as st

from database import connect, get_orders

CLOSING_HOUR = 19                       # 7:00 PM
CLOSING_TEXT = "7:00 PM"
FMT = "%Y-%m-%d %H:%M:%S"
SESSION_DAYS = 7
SESSION_PARAM = "s"

_READY = False

def _now():
    return datetime.now()


def _hash(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 200_000
    ).hex()


def tidy_name(text):
    return " ".join(w.capitalize() for w in (text or "").strip().split())


def valid_email(email):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email or ""))


def initials(user):
    return ((user.get("first") or "?")[:1] + (user.get("last") or "")[:1]).upper()


def display_name(user):
    return f"{user['first']} {user['last']}".strip()


def order_name(user):
    """Name used on the order: 'Lastname, Firstname'."""
    return f"{user['last']}, {user['first']}"


def ensure_tables():
    global _READY

    if _READY:
        return

    with connect() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS customer_orders (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL,
                expired INTEGER NOT NULL DEFAULT 0
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS customer_sessions (
                token TEXT PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL
            )
        """)

        conn.commit()

    _READY = True


def _user_from_row(row):
    return {"id": row[0], "first": row[1], "last": row[2], "email": row[3]}


def register(first, last, email, password):
    """Returns (ok, message, user)."""

    ensure_tables()

    first, last = tidy_name(first), tidy_name(last)
    email = (email or "").strip()

    if not (first and last and email and password):
        return False, "Please fill in every field.", None

    if not valid_email(email):
        return False, "Please enter a valid Gmail / email address.", None

    if len(password) < 6:
        return False, "Password must be at least 6 characters.", None

    salt = secrets.token_hex(16)

    try:
        with connect() as conn:
            cur = conn.execute(
                "INSERT INTO customers (first_name, last_name, email,"
                " password_hash, salt, created_at) VALUES (?,?,?,?,?,?)",
                (first, last, email, _hash(password, salt), salt,
                 _now().strftime(FMT))
            )
            conn.commit()
            user_id = cur.lastrowid

    except Exception:
        return False, "An account with that email already exists.", None

    return True, "Account created.", {
        "id": user_id, "first": first, "last": last, "email": email
    }


def authenticate(email, password):
    ensure_tables()

    with connect() as conn:
        row = conn.execute(
            "SELECT id, first_name, last_name, email, password_hash, salt"
            " FROM customers WHERE email = ?", ((email or "").strip(),)
        ).fetchone()

    if not row:
        _hash(password or "", "00" * 16)       # same work, no timing hint
        return None

    if not hmac.compare_digest(_hash(password or "", row[5]), row[4]):
        return None

    return _user_from_row(row)


def update_profile(user_id, first, last, new_password=None):
    """Returns (ok, message, user)."""

    ensure_tables()

    first, last = tidy_name(first), tidy_name(last)

    if not (first and last):
        return False, "First name and last name are required.", None

    if new_password is not None and len(new_password) < 6:
        return False, "Password must be at least 6 characters.", None

    with connect() as conn:

        conn.execute(
            "UPDATE customers SET first_name = ?, last_name = ?"
            " WHERE id = ?", (first, last, user_id)
        )

        if new_password:
            salt = secrets.token_hex(16)
            conn.execute(
                "UPDATE customers SET password_hash = ?, salt = ?"
                " WHERE id = ?", (_hash(new_password, salt), salt, user_id)
            )

        conn.commit()

        row = conn.execute(
            "SELECT id, first_name, last_name, email FROM customers"
            " WHERE id = ?", (user_id,)
        ).fetchone()

    return True, "Profile updated.", _user_from_row(row)


def current_user():
    return st.session_state.get("customer_user")


def login(user):
    """Remember the user in this browser session (and across a refresh)."""

    ensure_tables()
    st.session_state["customer_user"] = user

    token = secrets.token_urlsafe(24)
    expires = _now() + timedelta(days=SESSION_DAYS)

    with connect() as conn:
        conn.execute(
            "DELETE FROM customer_sessions WHERE expires_at < ?",
            (_now().strftime(FMT),)
        )
        conn.execute(
            "INSERT INTO customer_sessions (token, customer_id, expires_at)"
            " VALUES (?,?,?)", (token, user["id"], expires.strftime(FMT))
        )
        conn.commit()

    try:
        st.query_params[SESSION_PARAM] = token
    except Exception:
        pass


def logout():
    token = None

    try:
        token = st.query_params.get(SESSION_PARAM)
        if SESSION_PARAM in st.query_params:
            del st.query_params[SESSION_PARAM]
    except Exception:
        pass

    if token:
        ensure_tables()
        with connect() as conn:
            conn.execute("DELETE FROM customer_sessions WHERE token = ?",
                         (token,))
            conn.commit()

    st.session_state.pop("customer_user", None)


def restore_session():
    """After a browser refresh, log the customer in again from the link."""

    ensure_tables()

    if current_user():
        return

    try:
        token = st.query_params.get(SESSION_PARAM)
    except Exception:
        token = None

    if not token:
        return

    with connect() as conn:
        row = conn.execute(
            "SELECT c.id, c.first_name, c.last_name, c.email"
            " FROM customer_sessions s JOIN customers c"
            " ON c.id = s.customer_id"
            " WHERE s.token = ? AND s.expires_at > ?",
            (token, _now().strftime(FMT))
        ).fetchone()

    if row:
        st.session_state["customer_user"] = _user_from_row(row)


def closing_time(day=None):
    day = day or _now()
    return day.replace(hour=CLOSING_HOUR, minute=0, second=0, microsecond=0)


def store_is_open(now=None):
    now = now or _now()
    return now < closing_time(now)


def link_order(order_id, user_id, now=None):
    """Connect a new order to the account.  It is valid until 7:00 PM."""

    ensure_tables()

    now = now or _now()

    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO customer_orders"
            " (order_id, customer_id, expires_at, expired) VALUES (?,?,?,0)",
            (order_id, user_id, closing_time(now).strftime(FMT))
        )
        conn.commit()


def expire_overdue(now=None):
    """Orders that were not brought to the shop before 7:00 PM expire.
    They become 'Cancelled' (so staff and admin see them as cancelled).
    Only orders made with an account are touched."""

    ensure_tables()

    now = now or _now()

    with connect() as conn:

        rows = conn.execute(
            "SELECT co.order_id FROM customer_orders co"
            " JOIN orders o ON o.id = co.order_id"
            " WHERE co.expired = 0 AND co.expires_at <= ?"
            " AND o.status = 'Online Order Submitted'",
            (now.strftime(FMT),)
        ).fetchall()

        for (order_id,) in rows:
            conn.execute(
                "UPDATE orders SET status = 'Cancelled'"
                " WHERE id = ? AND status = 'Online Order Submitted'",
                (order_id,)
            )
            conn.execute(
                "UPDATE customer_orders SET expired = 1 WHERE order_id = ?",
                (order_id,)
            )

        conn.commit()

    return len(rows)


def expired_ids():
    ensure_tables()

    with connect() as conn:
        rows = conn.execute(
            "SELECT order_id FROM customer_orders WHERE expired = 1"
        ).fetchall()

    return {r[0] for r in rows}


def is_expired(order_id):
    return order_id in expired_ids()


def my_orders():
    """The logged-in customer's own orders (newest first). A visitor has none."""

    user = current_user()

    if not user:
        return []

    ensure_tables()

    with connect() as conn:
        rows = conn.execute(
            "SELECT order_id FROM customer_orders WHERE customer_id = ?",
            (user["id"],)
        ).fetchall()

    mine = {r[0] for r in rows}

    return [order for order in get_orders() if order[0] in mine]


def exclude_expired(orders):
    """Hide expired online requests (used by the admin/staff portal)."""

    gone = expired_ids()

    if not gone:
        return orders

    return [order for order in orders if order[0] not in gone]


def expiry_text(order_id):
    """Receipt text: closing time + when this request expires."""

    ensure_tables()

    with connect() as conn:
        row = conn.execute(
            "SELECT expires_at FROM customer_orders WHERE order_id = ?",
            (order_id,)
        ).fetchone()

    if not row:
        return ""

    when = datetime.strptime(row[0], FMT)

    return (
        f"Store open until {CLOSING_TEXT}. Bring your laundry to the shop "
        f"before this request expires today at "
        f"{when.strftime('%I:%M %p').lstrip('0')} "
        f"({when.strftime('%b %d, %Y')})."
    )


def pending_order():
    """The customer's own order id that is still waiting for drop-off."""

    for order in my_orders():
        if order[10] == "Online Order Submitted":
            return order[0]

    return None


def order_block(now=None):
    """None if the customer may send an order, otherwise (kind, message)."""

    if not current_user():
        return ("login", "Login first before fill up")

    if not store_is_open(now):
        return (
            "closed",
            f"The store is closed (it closes at {CLOSING_TEXT}). "
            f"You can send a new order again tomorrow, before {CLOSING_TEXT}."
        )

    waiting = pending_order()

    if waiting:
        return (
            "pending",
            f"You already sent an order (IWYWH-{int(waiting):04d}). Please bring your "
            f"laundry to the shop before {CLOSING_TEXT} today. You can send "
            f"another order after the staff received your laundry."
        )

    return None