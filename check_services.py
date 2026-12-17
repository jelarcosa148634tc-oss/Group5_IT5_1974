import sys

from database import connect

with connect() as conn:

    if len(sys.argv) > 1:
        service_id = int(sys.argv[1])
        cursor = conn.execute("DELETE FROM services WHERE id = ?", (service_id,))
        conn.commit()
        print(f"Deleted {cursor.rowcount} service row(s) with id {service_id}.\n")

    rows = conn.execute("""
        SELECT s.id, s.name, s.active,
               (SELECT COUNT(*) FROM orders o WHERE o.service_id = s.id)
        FROM services s ORDER BY s.id
    """).fetchall()

print("ID | NAME | ACTIVE | ORDERS")

for row in rows:
    print(" | ".join(str(value) for value in row))
