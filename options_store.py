from database import connect

DETERGENT = "detergent"
ADDON = "addon"
PAYMENT = "payment"

KIND_LABELS = {
    DETERGENT: "Washing Preference",
    ADDON: "Additional Service",
    PAYMENT: "Payment Method",
}

DEFAULTS = [
    (DETERGENT, "standard", "Standard", "Regular detergent", "", 0),
    (DETERGENT, "hypo", "Hypoallergenic", "Gentle on sensitive skin", "", 0),
    (DETERGENT, "own", "Own Detergent", "You bring your own", "", 0),

    (ADDON, "fabcon", "Extra Fabcon / Scent Booster", "",
     "Detergent & Fabric Conditioner Upgrades", 20),
    (ADDON, "bleach", "Zonrox / Color-Safe Bleach", "",
     "Detergent & Fabric Conditioner Upgrades", 20),
    (ADDON, "baby", "Hypoallergenic / Baby Detergent", "",
     "Detergent & Fabric Conditioner Upgrades", 35),
    (ADDON, "stain", "Heavy Stain Pre-Treatment", "",
     "Stain & Special Garment Care", 30),
    (ADDON, "mesh", "Mesh Laundry Bag Rental/Use", "",
     "Stain & Special Garment Care", 25),
    (ADDON, "hanger", "Hanger Service", "",
     "Stain & Special Garment Care", 5),
    (ADDON, "airdry", "Air-Dry / Hang Dry Only", "",
     "Drying & Folding Preferences", 30),
    (ADDON, "ecobag", "Eco-Bag / Reusable Laundry Bag", "",
     "Drying & Folding Preferences", 50),
    (ADDON, "vacuum", "Vacuum-Seal Packaging", "",
     "Drying & Folding Preferences", 40),

    (PAYMENT, "cash", "Cash", "Pay in cash at the shop", "", 0),
    (PAYMENT, "gcash", "GCash", "Pay with GCash at the shop", "", 0),
    (PAYMENT, "maya", "Maya", "Pay with Maya at the shop", "", 0),
]

_ready = False


def ensure_table():
    global _ready
    if _ready:
        return

    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS shop_options (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                code TEXT,
                name TEXT NOT NULL,
                description TEXT,
                group_name TEXT,
                price REAL DEFAULT 0,
                active INTEGER DEFAULT 1,
                sort_order INTEGER DEFAULT 0
            )
        """)

        count = conn.execute("SELECT COUNT(*) FROM shop_options").fetchone()[0]

        if count == 0:
            for order, (kind, code, name, desc, group, price) in enumerate(DEFAULTS):
                conn.execute("""
                    INSERT INTO shop_options
                    (kind, code, name, description, group_name, price, active, sort_order)
                    VALUES (?, ?, ?, ?, ?, ?, 1, ?)
                """, (kind, code, name, desc, group, price, order))

        conn.commit()

    _ready = True


def get_options(kind, only_active=False):
    """Returns a list of dicts: id, kind, code, name, description, group, price, active."""
    ensure_table()

    query = """
        SELECT id, kind, code, name, description, group_name, price, active
        FROM shop_options
        WHERE kind = ?
    """
    if only_active:
        query += " AND active = 1"
    query += " ORDER BY sort_order, id"

    with connect() as conn:
        rows = conn.execute(query, (kind,)).fetchall()

    return [
        {
            "id": r[0], "kind": r[1], "code": r[2] or "", "name": r[3],
            "description": r[4] or "", "group": r[5] or "",
            "price": float(r[6] or 0), "active": bool(r[7]),
        }
        for r in rows
    ]


def count_active(kind):
    return len(get_options(kind, only_active=True))


def add_option(kind, name, description="", group="", price=0.0):
    ensure_table()

    with connect() as conn:
        next_order = conn.execute(
            "SELECT COALESCE(MAX(sort_order), 0) + 1 FROM shop_options"
        ).fetchone()[0]

        conn.execute("""
            INSERT INTO shop_options
            (kind, code, name, description, group_name, price, active, sort_order)
            VALUES (?, '', ?, ?, ?, ?, 1, ?)
        """, (kind, name.strip(), description.strip(), group.strip(),
              float(price), next_order))
        conn.commit()


def update_option(option_id, name, description="", group="", price=0.0):
    ensure_table()

    with connect() as conn:
        conn.execute("""
            UPDATE shop_options
            SET name = ?, description = ?, group_name = ?, price = ?
            WHERE id = ?
        """, (name.strip(), description.strip(), group.strip(),
              float(price), option_id))
        conn.commit()


def set_active(option_id, active):
    ensure_table()

    with connect() as conn:
        conn.execute(
            "UPDATE shop_options SET active = ? WHERE id = ?",
            (1 if active else 0, option_id)
        )
        conn.commit()


def delete_option(option_id):
    ensure_table()

    with connect() as conn:
        conn.execute("DELETE FROM shop_options WHERE id = ?", (option_id,))
        conn.commit()