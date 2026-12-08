"""Part request model: a mechanic asks for spare parts for a repair order."""
from datetime import date
from models.db import get_db
from models.spare_part import SparePart
from models.repair_order import RepairOrder


class PartRequest:
    @staticmethod
    def create(order_id, mechanic_id, part_id, quantity):
        order = RepairOrder.get(order_id)
        if not order or order["mechanic_id"] != mechanic_id:
            raise ValueError("This job is not assigned to you.")
        if order["status"] == "Completed":
            raise ValueError("The job is already completed.")
        part = SparePart.get(part_id)
        if not part:
            raise ValueError("Please choose a part.")
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            raise ValueError("Quantity must be a number.")
        if quantity < 1:
            raise ValueError("Quantity must be at least 1.")
        if quantity > part["quantity_in_stock"]:
            raise ValueError(f"Not enough stock: only {part['quantity_in_stock']} left. Choose another part or quantity.")
        db = get_db()
        db.execute("UPDATE Spare_Parts SET quantity_in_stock = quantity_in_stock - ? WHERE part_id = ?",
                   (quantity, part_id))
        cur = db.execute(
            "INSERT INTO Part_Requests (order_id, part_id, quantity, request_date) VALUES (?,?,?,?)",
            (order_id, part_id, quantity, date.today().isoformat()))
        db.commit()
        return cur.lastrowid

    @staticmethod
    def for_order(order_id):
        return get_db().execute(
            """SELECT p.*, s.name FROM Part_Requests p JOIN Spare_Parts s ON s.part_id = p.part_id
               WHERE p.order_id = ? ORDER BY p.request_id""", (order_id,)).fetchall()

    @staticmethod
    def all():
        return get_db().execute(
            """SELECT p.*, s.name AS part_name, u.name AS mechanic_name, c.plate_number
               FROM Part_Requests p JOIN Spare_Parts s ON s.part_id = p.part_id
               JOIN Repair_Orders r ON r.order_id = p.order_id JOIN Users u ON u.user_id = r.mechanic_id
               JOIN Bookings b ON b.booking_id = r.booking_id JOIN Cars c ON c.car_id = b.car_id
               ORDER BY p.request_id DESC""").fetchall()
