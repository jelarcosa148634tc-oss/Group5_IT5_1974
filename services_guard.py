import database

DEFAULT_NAMES = (
    "Wash & Fold", "Wash & Dry", "Full Service", "Special Laundry"
)


def _service_ids():
    try:
        with database.connect() as conn:
            return {
                row[0]: row[1]
                for row in conn.execute("SELECT id, name FROM services")
            }
    except Exception:
        return None         


def initialize_db():

    before = _service_ids()

    database.initialize_db()

    if not before:
        return               

    after = _service_ids() or {}
    new_rows = [sid for sid in after if sid not in before]

    if not new_rows:
        return

    with database.connect() as conn:
        for sid in new_rows:
            if after[sid] not in DEFAULT_NAMES:
                continue

            used = conn.execute(
                "SELECT COUNT(*) FROM orders WHERE service_id = ?", (sid,)
            ).fetchone()[0]

            if not used:
                conn.execute("DELETE FROM services WHERE id = ?", (sid,))

        conn.commit()
