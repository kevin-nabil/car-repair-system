"""Repair order model: the job created from an approved booking."""
from datetime import date
from config import ORDER_STATUSES
from models.db import get_db


class RepairOrder:
    @staticmethod
    def create(booking_id, mechanic_id):
        db = get_db()
        cur = db.execute("INSERT INTO Repair_Orders (booking_id, mechanic_id) VALUES (?,?)",
                         (booking_id, mechanic_id))
        db.commit()
        return cur.lastrowid

    @staticmethod
    def get(order_id):
        return get_db().execute(
            """SELECT r.*, b.service_type, b.booking_date, b.time_slot, c.plate_number, c.brand,
                      c.model, c.customer_id, u.name AS customer_name
               FROM Repair_Orders r JOIN Bookings b ON b.booking_id = r.booking_id
               JOIN Cars c ON c.car_id = b.car_id JOIN Users u ON u.user_id = c.customer_id
               WHERE r.order_id = ?""", (order_id,)).fetchone()

    @staticmethod
    def for_mechanic(mechanic_id):
        return get_db().execute(
            """SELECT r.*, b.service_type, b.booking_date, b.time_slot, c.plate_number, c.brand,
                      c.model, u.name AS customer_name
               FROM Repair_Orders r JOIN Bookings b ON b.booking_id = r.booking_id
               JOIN Cars c ON c.car_id = b.car_id JOIN Users u ON u.user_id = c.customer_id
               WHERE r.mechanic_id = ? ORDER BY r.status = 'Completed', b.booking_date, b.time_slot""",
            (mechanic_id,)).fetchall()

    @staticmethod
    def update_status(order_id, mechanic_id, status, notes=""):
        from models.invoice import Invoice
        order = RepairOrder.get(order_id)
        if not order or order["mechanic_id"] != mechanic_id:
            raise ValueError("This job is not assigned to you.")
        if status not in ORDER_STATUSES:
            raise ValueError("Invalid status.")
        if order["status"] == "Completed":
            raise ValueError("A completed job cannot be changed.")
        today = date.today().isoformat()
        start = order["start_date"] or (today if status in ("In Progress", "Completed") else None)
        end = today if status == "Completed" else None
        db = get_db()
        db.execute("UPDATE Repair_Orders SET status=?, notes=?, start_date=?, end_date=? WHERE order_id=?",
                   (status, (notes or "").strip(), start, end, order_id))
        db.commit()
        if status == "Completed":
            Invoice.generate(order_id)
