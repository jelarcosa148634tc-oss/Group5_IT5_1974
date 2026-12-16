import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta

from database import connect

ADMIN_EMAIL = "admin12345@gmail.com"
ADMIN_PASSWORD = "ADMIN_12345"

CODE_HOURS = 2
FMT = "%Y-%m-%d %H:%M:%S"
_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"      

_READY = False


def _now():
    return datetime.now()


def _hash(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 200_000
    ).hex()


def _new_salt():
    return secrets.token_hex(16)


def tidy_name(text):
    return " ".join(w.capitalize() for w in (text or "").strip().split())


def valid_email(email):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email or ""))


def ensure_tables():
    global _READY

    if _READY:
        return

    with connect() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS auth_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS one_admin_only
            ON auth_users(role) WHERE role = 'admin'
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS staff_access_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                used_by TEXT,
                used_at TEXT
            )
        """)

        has_admin = conn.execute(
            "SELECT 1 FROM auth_users WHERE role = 'admin'"
        ).fetchone()

        if not has_admin:
            salt = _new_salt()
            conn.execute(
                "INSERT INTO auth_users (role, first_name, last_name, email,"
                " password_hash, salt, created_at) VALUES (?,?,?,?,?,?,?)",
                ("admin", "Shop", "Admin", ADMIN_EMAIL,
                 _hash(ADMIN_PASSWORD, salt), salt, _now().strftime(FMT))
            )

        conn.commit()

    _READY = True


def authenticate(email, password):
    """Returns {id, role, name, email} or None."""

    ensure_tables()

    email = (email or "").strip()

    with connect() as conn:
        row = conn.execute(
            "SELECT id, role, first_name, last_name, email, password_hash,"
            " salt FROM auth_users WHERE email = ?", (email,)
        ).fetchone()

    if not row:
        _hash(password or "", "00" * 16)
        return None

    if not hmac.compare_digest(_hash(password or "", row[6]), row[5]):
        return None

    return {
        "id": row[0], "role": row[1],
        "name": f"{row[2]} {row[3]}".strip(), "email": row[4],
        "first": row[2], "last": row[3],
    }


def generate_code():
    """Makes a new code, valid for 2 hours. Returns (code, expires_at)."""

    ensure_tables()

    created = _now()
    expires = created + timedelta(hours=CODE_HOURS)

    with connect() as conn:

        while True:
            code = "STAFF-" + "".join(
                secrets.choice(_ALPHABET) for _ in range(4)
            ) + "-" + "".join(
                secrets.choice(_ALPHABET) for _ in range(4)
            )

            exists = conn.execute(
                "SELECT 1 FROM staff_access_codes WHERE code = ?", (code,)
            ).fetchone()

            if not exists:
                break

        conn.execute(
            "INSERT INTO staff_access_codes (code, created_at, expires_at)"
            " VALUES (?,?,?)",
            (code, created.strftime(FMT), expires.strftime(FMT))
        )
        conn.commit()

    return code, expires


def list_codes(limit=30):
    """Newest first: dicts with code, created, expires, used_by, status."""

    ensure_tables()

    with connect() as conn:
        rows = conn.execute(
            "SELECT code, created_at, expires_at, used_by, used_at"
            " FROM staff_access_codes ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()

    now = _now()
    out = []

    for code, created, expires, used_by, used_at in rows:

        if used_by:
            status = "Used"
        elif datetime.strptime(expires, FMT) <= now:
            status = "Expired"
        else:
            status = "Active"

        out.append({
            "code": code,
            "created": datetime.strptime(created, FMT),
            "expires": datetime.strptime(expires, FMT),
            "used_by": used_by, "status": status,
        })

    return out


def delete_code(code):
    ensure_tables()

    with connect() as conn:
        conn.execute(
            "DELETE FROM staff_access_codes WHERE code = ? AND used_by IS NULL",
            (code,)
        )
        conn.commit()


def register_staff(first, last, email, password, code):
    """Returns (ok, message).  Everything happens in one transaction."""

    ensure_tables()

    first, last = tidy_name(first), tidy_name(last)
    email = (email or "").strip()
    code = (code or "").strip().upper()

    if not (first and last and email and password and code):
        return False, "Please fill in every field."

    if not valid_email(email):
        return False, "Please enter a valid email address."

    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    conn = connect()

    try:
        conn.execute("BEGIN IMMEDIATE")

        row = conn.execute(
            "SELECT id, expires_at, used_by FROM staff_access_codes"
            " WHERE code = ?", (code,)
        ).fetchone()

        if not row:
            conn.rollback()
            return False, "That Staff Access Code is not valid."

        if row[2]:
            conn.rollback()
            return False, "That Staff Access Code was already used."

        if datetime.strptime(row[1], FMT) <= _now():
            conn.rollback()
            return False, ("That Staff Access Code has expired. "
                           "Ask the admin for a new one.")

        taken = conn.execute(
            "SELECT 1 FROM auth_users WHERE email = ?", (email,)
        ).fetchone()

        if taken:
            conn.rollback()
            return False, "An account with that email already exists."

        salt = _new_salt()
        now = _now().strftime(FMT)

        conn.execute(
            "INSERT INTO auth_users (role, first_name, last_name, email,"
            " password_hash, salt, created_at) VALUES (?,?,?,?,?,?,?)",
            ("staff", first, last, email, _hash(password, salt), salt, now)
        )

        conn.execute(
            "UPDATE staff_access_codes SET used_by = ?, used_at = ?"
            " WHERE id = ?", (email, now, row[0])
        )

        conn.commit()
        return True, "Staff account created."

    except Exception:
        conn.rollback()
        return False, "Could not create the account. Please try again."

    finally:
        conn.close()


def list_staff():
    ensure_tables()

    with connect() as conn:
        rows = conn.execute(
            "SELECT id, first_name, last_name, email, created_at"
            " FROM auth_users WHERE role = 'staff' ORDER BY id DESC"
        ).fetchall()

    return [
        {"id": r[0], "name": f"{r[2]}, {r[1]}", "email": r[3],
         "created": datetime.strptime(r[4], FMT)}
        for r in rows
    ]


def remove_staff(user_id):
    """Only staff accounts can be removed - never the admin."""

    ensure_tables()

    with connect() as conn:
        cur = conn.execute(
            "DELETE FROM auth_users WHERE id = ? AND role = 'staff'",
            (user_id,)
        )
        conn.commit()

    if cur.rowcount:
        return True, "Staff account removed."

    return False, "That staff account no longer exists."


def list_directory():
    """Everyone with an account (staff newest first, admin last):
    dicts with id, name ('Lastname, Firstname'), email, role, created."""

    ensure_tables()

    with connect() as conn:
        rows = conn.execute(
            "SELECT id, role, first_name, last_name, email, created_at"
            " FROM auth_users ORDER BY (role = 'admin'), id DESC"
        ).fetchall()

    out = []

    for r in rows:
        name = (f"{r[3]}, {r[2]}" if r[1] == "staff"
                else "Shop Administrator")

        out.append({
            "id": r[0], "role": r[1], "name": name, "email": r[4],
            "created": datetime.strptime(r[5], FMT),
        })

    return out