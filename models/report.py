"""Report model: summary numbers for the admin."""
from models.db import get_db


class Report:
    @staticmethod
    def summary():
        db = get_db()
        one = lambda sql: db.execute(sql).fetchone()[0]
        return {
            "users": one("SELECT COUNT(*) FROM Users"),
            "cars": one("SELECT COUNT(*) FROM Cars"),
            "bookings": one("SELECT COUNT(*) FROM Bookings"),
            "pending_bookings": one("SELECT COUNT(*) FROM Bookings WHERE status='Pending'"),
            "approved_bookings": one("SELECT COUNT(*) FROM Bookings WHERE status='Approved'"),
            "rejected_bookings": one("SELECT COUNT(*) FROM Bookings WHERE status='Rejected'"),
            "orders_pending": one("SELECT COUNT(*) FROM Repair_Orders WHERE status='Pending'"),
            "orders_in_progress": one("SELECT COUNT(*) FROM Repair_Orders WHERE status='In Progress'"),
            "orders_completed": one("SELECT COUNT(*) FROM Repair_Orders WHERE status='Completed'"),
            "revenue_paid": one("SELECT COALESCE(SUM(amount),0) FROM Invoices WHERE is_paid=1"),
            "revenue_unpaid": one("SELECT COALESCE(SUM(amount),0) FROM Invoices WHERE is_paid=0"),
            "low_stock": db.execute(
                "SELECT name, quantity_in_stock FROM Spare_Parts WHERE quantity_in_stock <= 5 "
                "ORDER BY quantity_in_stock").fetchall(),
        }

    @staticmethod
    def invoices():
        return get_db().execute(
            """SELECT i.*, u.name AS customer_name, c.plate_number, b.service_type
               FROM Invoices i JOIN Repair_Orders r ON r.order_id = i.order_id
               JOIN Bookings b ON b.booking_id = r.booking_id JOIN Cars c ON c.car_id = b.car_id
               JOIN Users u ON u.user_id = c.customer_id ORDER BY i.invoice_id DESC""").fetchall()
