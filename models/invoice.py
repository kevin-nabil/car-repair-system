"""Invoice model: generated when a repair is completed, paid online by the customer."""
from datetime import date
from config import SERVICES
from models.db import get_db


class Invoice:
    @staticmethod
    def generate(order_id):
        db = get_db()
        existing = db.execute("SELECT invoice_id FROM Invoices WHERE order_id = ?", (order_id,)).fetchone()
        if existing:
            return existing["invoice_id"]
        service = db.execute(
            """SELECT b.service_type FROM Repair_Orders r JOIN Bookings b ON b.booking_id = r.booking_id
               WHERE r.order_id = ?""", (order_id,)).fetchone()["service_type"]
        parts = db.execute(
            """SELECT COALESCE(SUM(p.quantity * s.unit_price), 0) AS total
               FROM Part_Requests p JOIN Spare_Parts s ON s.part_id = p.part_id
               WHERE p.order_id = ?""", (order_id,)).fetchone()["total"]
        amount = SERVICES.get(service, 0) + parts
        cur = db.execute("INSERT INTO Invoices (order_id, amount, issue_date) VALUES (?,?,?)",
                         (order_id, amount, date.today().isoformat()))
        db.commit()
        return cur.lastrowid

    @staticmethod
    def for_customer(customer_id):
        return get_db().execute(
            """SELECT i.*, b.service_type, c.plate_number, c.brand, c.model
               FROM Invoices i JOIN Repair_Orders r ON r.order_id = i.order_id
               JOIN Bookings b ON b.booking_id = r.booking_id JOIN Cars c ON c.car_id = b.car_id
               WHERE c.customer_id = ? ORDER BY i.invoice_id DESC""", (customer_id,)).fetchall()

    @staticmethod
    def get_for_customer(invoice_id, customer_id):
        return get_db().execute(
            """SELECT i.*, b.service_type, c.plate_number, c.brand, c.model
               FROM Invoices i JOIN Repair_Orders r ON r.order_id = i.order_id
               JOIN Bookings b ON b.booking_id = r.booking_id JOIN Cars c ON c.car_id = b.car_id
               WHERE i.invoice_id = ? AND c.customer_id = ?""", (invoice_id, customer_id)).fetchone()

    @staticmethod
    def pay(invoice_id, customer_id):
        invoice = Invoice.get_for_customer(invoice_id, customer_id)
        if not invoice:
            raise ValueError("Invoice not found.")
        if invoice["is_paid"]:
            raise ValueError("This invoice is already paid.")
        db = get_db()
        db.execute("UPDATE Invoices SET is_paid = 1 WHERE invoice_id = ?", (invoice_id,))
        db.commit()  # real payment gateway is TBD-1 in the SRS; payment is simulated here
