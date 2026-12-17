import sqlite3
import json
from pathlib import Path


APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "laundry.db"


def connect():
    return sqlite3.connect(DB_PATH)


def initialize_db():

    with connect() as conn:

        has_services = conn.execute(
            "SELECT COUNT(*) FROM services"
        ).fetchone()[0]

        if not has_services:

            for service in default_services:

                conn.execute("""
                    INSERT OR IGNORE INTO services
                    (name, description, price_per_kg)
                    VALUES (?, ?, ?)
                """, service)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS services (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                price_per_kg REAL NOT NULL,
                active INTEGER DEFAULT 1
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                contact TEXT,
                service_id INTEGER,
                service_name TEXT NOT NULL,
                estimated_kg REAL NOT NULL,
                actual_kg REAL,
                total_amount REAL,
                notes TEXT,
                created_at TEXT NOT NULL,
                status TEXT DEFAULT 'Online Order Submitted',
                payment_status TEXT DEFAULT 'Unpaid',
                separate_whites_coloreds INTEGER DEFAULT 0,
                detergent_preference TEXT DEFAULT 'Standard',
                payment_preference TEXT DEFAULT 'Cash'
            )
        """)

        existing_columns = [
            column[1]
            for column in conn.execute(
                "PRAGMA table_info(orders)"
            ).fetchall()
        ]

        new_columns = {
            "separate_whites_coloreds": "INTEGER DEFAULT 0",
            "detergent_preference": "TEXT DEFAULT 'Standard'",
            "payment_preference": "TEXT DEFAULT 'Cash'",
            "customer_location": "TEXT",
            "add_ons": "TEXT DEFAULT '[]'",
            "add_ons_total": "REAL DEFAULT 0",
            "payment_method": "TEXT",
            "amount_received": "REAL DEFAULT 0",
            "change_amount": "REAL DEFAULT 0",
            "paid_at": "TEXT"
        }

        for column_name, column_type in new_columns.items():

            if column_name not in existing_columns:

                conn.execute(
                    f"""
                    ALTER TABLE orders
                    ADD COLUMN {column_name} {column_type}
                    """
                )

        default_services = [
            ("Wash & Fold", "Wash, dry, and fold clothes.", 55.00),
            ("Wash & Dry", "Washing and drying service.", 45.00),
            ("Full Service", "Complete wash, dry, and fold.", 65.00),
            ("Special Laundry", "Special handling for bulky items.", 80.00)
        ]

        for service in default_services:

            conn.execute("""
                INSERT OR IGNORE INTO services
                (name, description, price_per_kg)
                VALUES (?, ?, ?)
            """, service)

        conn.commit()


def get_services():

    with connect() as conn:

        return conn.execute("""
            SELECT id, name, description, price_per_kg
            FROM services
            WHERE active = 1
            ORDER BY id
        """).fetchall()


def add_service(name, description, price):

    with connect() as conn:

        conn.execute("""
            INSERT INTO services
            (name, description, price_per_kg)
            VALUES (?, ?, ?)
        """, (name, description, price))

        conn.commit()


def get_all_services():

    with connect() as conn:

        return conn.execute("""
            SELECT id, name, description, price_per_kg, active
            FROM services
            ORDER BY id
        """).fetchall()


def update_service(service_id, name, description, price):

    with connect() as conn:

        conn.execute("""
            UPDATE services
            SET name = ?,
                description = ?,
                price_per_kg = ?
            WHERE id = ?
        """, (name, description, price, service_id))

        conn.commit()


def deactivate_service(service_id):

    with connect() as conn:

        conn.execute("""
            UPDATE services
            SET active = 0
            WHERE id = ?
        """, (service_id,))

        conn.commit()


def create_order(
    customer_name,
    contact,
    service_id,
    service_name,
    estimated_kg,
    notes,
    separate_whites_coloreds=False,
    detergent_preference="Standard",
    payment_preference="Cash",
    customer_location="",
    add_ons=None
):

    

    from datetime import datetime

    if add_ons is None:
        add_ons = []

    add_ons_total = sum(
        float(item.get("price", 0)) *
        int(item.get("quantity", 1))
        for item in add_ons
    )

    add_ons_json = json.dumps(add_ons)

    with connect() as conn:

        cursor = conn.execute("""
            INSERT INTO orders (
                customer_name,
                contact,
                service_id,
                service_name,
                estimated_kg,
                notes,
                created_at,
                separate_whites_coloreds,
                detergent_preference,
                payment_preference,
                customer_location,
                add_ons,
                add_ons_total
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            customer_name,
            contact,
            service_id,
            service_name,
            estimated_kg,
            notes,
            datetime.now().strftime("%Y-%m-%d %I:%M %p"),
            int(separate_whites_coloreds),
            detergent_preference,
            payment_preference,
            customer_location,
            add_ons_json,
            add_ons_total
        ))

        conn.commit()

        return cursor.lastrowid

def update_order(
    order_id,
    customer_name,
    contact,
    service_id,
    service_name,
    estimated_kg,
    notes,
    separate_whites_coloreds=False,
    detergent_preference="Standard",
    payment_preference="Cash",
    customer_location="",
    add_ons=None
):

    if add_ons is None:
        add_ons = []

    add_ons_total = sum(
        float(item.get("price", 0)) *
        int(item.get("quantity", 1))
        for item in add_ons
    )

    add_ons_json = json.dumps(add_ons)

    with connect() as conn:

        cursor = conn.execute("""
            UPDATE orders
            SET customer_name = ?,
                contact = ?,
                service_id = ?,
                service_name = ?,
                estimated_kg = ?,
                notes = ?,
                separate_whites_coloreds = ?,
                detergent_preference = ?,
                payment_preference = ?,
                customer_location = ?,
                add_ons = ?,
                add_ons_total = ?
            WHERE id = ?
            AND status = 'Online Order Submitted'
            AND payment_status != 'Paid'
        """, (
            customer_name,
            contact,
            service_id,
            service_name,
            estimated_kg,
            notes,
            int(separate_whites_coloreds),
            detergent_preference,
            payment_preference,
            customer_location,
            add_ons_json,
            add_ons_total,
            order_id
        ))

        conn.commit()

        return cursor.rowcount > 0


def cancel_order(order_id):

    with connect() as conn:

        cursor = conn.execute("""
            UPDATE orders
            SET status = 'Cancelled'
            WHERE id = ?
            AND status = 'Online Order Submitted'
            AND payment_status != 'Paid'
        """, (order_id,))

        conn.commit()

        return cursor.rowcount > 0

def update_order(
    order_id,
    customer_name,
    contact,
    service_id,
    service_name,
    estimated_kg,
    notes,
    separate_whites_coloreds=False,
    detergent_preference="Standard",
    payment_preference="Cash",
    customer_location="",
    add_ons=None
):

    if add_ons is None:
        add_ons = []

    add_ons_total = sum(
        float(item.get("price", 0)) *
        int(item.get("quantity", 1))
        for item in add_ons
    )

    add_ons_json = json.dumps(add_ons)

    with connect() as conn:

        cursor = conn.execute("""
            UPDATE orders
            SET customer_name = ?,
                contact = ?,
                service_id = ?,
                service_name = ?,
                estimated_kg = ?,
                notes = ?,
                separate_whites_coloreds = ?,
                detergent_preference = ?,
                payment_preference = ?,
                customer_location = ?,
                add_ons = ?,
                add_ons_total = ?
            WHERE id = ?
            AND status = 'Online Order Submitted'
            AND payment_status != 'Paid'
        """, (
            customer_name,
            contact,
            service_id,
            service_name,
            estimated_kg,
            notes,
            int(separate_whites_coloreds),
            detergent_preference,
            payment_preference,
            customer_location,
            add_ons_json,
            add_ons_total,
            order_id
        ))

        conn.commit()

        return cursor.rowcount > 0


def cancel_order(order_id):

    with connect() as conn:

        cursor = conn.execute("""
            UPDATE orders
            SET status = 'Cancelled'
            WHERE id = ?
            AND status = 'Online Order Submitted'
            AND payment_status != 'Paid'
        """, (order_id,))

        conn.commit()

        return cursor.rowcount > 0


def get_orders():

    with connect() as conn:

        return conn.execute("""
            SELECT *
            FROM orders
            ORDER BY id DESC
        """).fetchall()


def update_order_status(order_id, status):

    with connect() as conn:

        conn.execute("""
            UPDATE orders
            SET status = ?
            WHERE id = ?
        """, (status, order_id))

        conn.commit()


def receive_laundry(order_id, actual_kg, total_amount):

    with connect() as conn:

        conn.execute("""
            UPDATE orders
            SET actual_kg = ?,
                total_amount = ?,
                status = 'Laundry Received'
            WHERE id = ?
        """, (actual_kg, total_amount, order_id))

        conn.commit()


def record_payment(order_id, payment_method, amount_received):

    from datetime import datetime

    with connect() as conn:

        order = conn.execute("""
            SELECT total_amount
            FROM orders
            WHERE id = ?
            AND status = 'Laundry Received'
            AND payment_status = 'Unpaid'
        """, (order_id,)).fetchone()

        if not order:
            return False

        total_amount = float(order[0] or 0)
        amount_received = float(amount_received)

        if amount_received < total_amount:
            return False

        change_amount = amount_received - total_amount

        conn.execute("""
            UPDATE orders
            SET payment_status = 'Paid',
                payment_method = ?,
                amount_received = ?,
                change_amount = ?,
                paid_at = ?
            WHERE id = ?
        """, (
            payment_method,
            amount_received,
            change_amount,
            datetime.now().strftime("%Y-%m-%d %I:%M %p"),
            order_id
        ))

        conn.commit()

        return True
