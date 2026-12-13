import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "laundry.db"

DETERGENT = "detergent"
ADDON = "addon"
PAYMENT = "payment"

_DEFAULT_OPTIONS = [
    (DETERGENT, "standard", "Standard Detergent", "Regular liquid detergent included", 0.0, "", 1),
    (DETERGENT, "hypoallergenic", "Hypoallergenic", "Gentle on sensitive skin", 0.0, "", 1),
    (ADDON, "fabcon", "Fabric Conditioner", "Extra softness and fresh scent", 20.0, "Care & Finish", 1),
    (ADDON, "hanger", "Hanger Service", "Clothes returned on hangers", 5.0, "Care & Finish", 1),
    (PAYMENT, "cash", "Cash", "Pay with cash at the shop", 0.0, "", 1),
    (PAYMENT, "gcash", "GCash", "Pay via GCash at the shop", 0.0, "", 1),
]


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS service_options (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            code TEXT NOT NULL,
            name TEXT NOT NULL,
            description TEXT DEFAULT '',
            price REAL DEFAULT 0.0,
            group_name TEXT DEFAULT '',
            active INTEGER DEFAULT 1
        )
    """)
    count = conn.execute("SELECT COUNT(*) FROM service_options").fetchone()[0]
    if count == 0:
        conn.executemany("""
            INSERT INTO service_options (category, code, name, description, price, group_name, active)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, _DEFAULT_OPTIONS)
    conn.commit()
    return conn


def get_options(category, active_only=False):
    with _connect() as conn:
        if active_only:
            rows = conn.execute("""
                SELECT id, category, code, name, description, price, group_name, active
                FROM service_options
                WHERE category = ? AND active = 1
                ORDER BY id ASC
            """, (category,)).fetchall()
        else:
            rows = conn.execute("""
                SELECT id, category, code, name, description, price, group_name, active
                FROM service_options
                WHERE category = ?
                ORDER BY active DESC, id ASC
            """, (category,)).fetchall()

    return [
        {
            "id": r[0],
            "category": r[1],
            "code": r[2],
            "name": r[3],
            "description": r[4] or "",
            "price": float(r[5] or 0.0),
            "group": r[6] or "",
            "active": bool(r[7]),
        }
        for r in rows
    ]


def add_option(category, name, description="", price=0.0, group=""):
    clean_name = name.strip()
    code = "".join(ch.lower() if ch.isalnum() else "_" for ch in clean_name).strip("_") or "opt"
    with _connect() as conn:
        exists = conn.execute(
            "SELECT 1 FROM service_options WHERE category = ? AND LOWER(name) = LOWER(?)",
            (category, clean_name),
        ).fetchone()
        if exists:
            raise sqlite3.IntegrityError("Option already exists in this category.")
        conn.execute("""
            INSERT INTO service_options (category, code, name, description, price, group_name, active)
            VALUES (?, ?, ?, ?, ?, ?, 1)
        """, (category, code, clean_name, description.strip(), float(price), group.strip()))
        conn.commit()


def update_option(option_id, name, description="", price=0.0, group=""):
    clean_name = name.strip()
    with _connect() as conn:
        cat_row = conn.execute(
            "SELECT category FROM service_options WHERE id = ?",
            (option_id,),
        ).fetchone()
        if cat_row:
            dup = conn.execute(
                "SELECT 1 FROM service_options WHERE category = ? AND LOWER(name) = LOWER(?) AND id != ?",
                (cat_row[0], clean_name, option_id),
            ).fetchone()
            if dup:
                raise sqlite3.IntegrityError("Another option already uses that name.")
        conn.execute("""
            UPDATE service_options
            SET name = ?, description = ?, price = ?, group_name = ?
            WHERE id = ?
        """, (clean_name, description.strip(), float(price), group.strip(), option_id))
        conn.commit()


def set_option_active(option_id, active):
    with _connect() as conn:
        conn.execute(
            "UPDATE service_options SET active = ? WHERE id = ?",
            (1 if active else 0, option_id),
        )
        conn.commit()