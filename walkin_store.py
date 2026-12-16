from datetime import date

from database import connect, create_order, receive_laundry

_ready = False


def ensure_table():
    global _ready
    if _ready:
        return

    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS walkin_orders (
                order_id INTEGER PRIMARY KEY,
                day TEXT NOT NULL,
                seq INTEGER NOT NULL
            )
        """)
        conn.commit()

    _ready = True


def label_for(seq):
    return f"WALK-IN-{int(seq):03d}"


def labels():
    """{order_id: 'WALK-IN-003'} for every walk-in order."""
    ensure_table()

    with connect() as conn:
        rows = conn.execute(
            "SELECT order_id, seq FROM walkin_orders"
        ).fetchall()

    return {order_id: label_for(seq) for order_id, seq in rows}


def walkin_ids():
    ensure_table()

    with connect() as conn:
        return {
            row[0] for row in
            conn.execute("SELECT order_id FROM walkin_orders").fetchall()
        }


def is_walkin(order_id):
    return order_id in walkin_ids()


def online_only(orders):
    ids = walkin_ids()
    return [o for o in orders if o[0] not in ids]


def walkin_only(orders):
    ids = walkin_ids()
    return [o for o in orders if o[0] in ids]


def todays_count():
    ensure_table()

    with connect() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM walkin_orders WHERE day = ?",
            (date.today().isoformat(),)
        ).fetchone()[0]


def create_walkin_order(
    customer_name, contact, service, actual_kg, total_amount, notes,
    separate, detergent, payment_preference, location, add_ons
):
    """Create the order, number it for today, and mark it Laundry Received
    (a walk-in customer hands over the laundry and it is weighed at once).
    Returns (order_id, label)."""

    ensure_table()

    order_id = create_order(
        customer_name, contact, service[0], service[1], actual_kg, notes,
        separate, detergent, payment_preference, location, add_ons
    )

    today = date.today().isoformat()

    with connect() as conn:
        seq = conn.execute(
            "SELECT COALESCE(MAX(seq), 0) + 1 FROM walkin_orders WHERE day = ?",
            (today,)
        ).fetchone()[0]

        conn.execute(
            "INSERT INTO walkin_orders (order_id, day, seq) VALUES (?, ?, ?)",
            (order_id, today, seq)
        )
        conn.commit()

    receive_laundry(order_id, actual_kg, total_amount)

    return order_id, label_for(seq)
