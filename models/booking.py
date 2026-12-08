"""Booking model: appointment requests that wait for admin approval."""
from datetime import date
from config import SERVICES, TIME_SLOTS
from models.db import get_db


class Booking:
    @staticmethod
    def create(car_id, customer_id, service_type, booking_date, time_slot):
        db = get_db()
        car = db.execute("SELECT * FROM Cars WHERE car_id = ?", (car_id,)).fetchone()
        if not car or car["customer_id"] != customer_id:
            raise ValueError("Please choose one of your own cars.")
        if service_type not in SERVICES:
            raise ValueError("Please choose a service.")
        if time_slot not in TIME_SLOTS:
            raise ValueError("Please choose a time slot.")
        try:
            day = date.fromisoformat(booking_date)
        except (TypeError, ValueError):
            raise ValueError("Please choose a valid date.")
        if day < date.today():
            raise ValueError("The date cannot be in the past.")
        if db.execute("SELECT 1 FROM Bookings WHERE booking_date=? AND time_slot=?",
                      (booking_date, time_slot)).fetchone():
            raise ValueError("This time slot is already booked. Please choose another one.")
        cur = db.execute(
            "INSERT INTO Bookings (car_id, service_type, booking_date, time_slot) VALUES (?,?,?,?)",
            (car_id, service_type, booking_date, time_slot))
        db.commit()
        return cur.lastrowid

    @staticmethod
    def get(booking_id):
        return get_db().execute("SELECT * FROM Bookings WHERE booking_id = ?", (booking_id,)).fetchone()

    @staticmethod
    def for_customer(customer_id):
        """Bookings of a customer with the repair status (if an order exists)."""
        return get_db().execute(
            """SELECT b.*, c.plate_number, c.brand, c.model,
                      r.order_id, r.status AS repair_status, r.notes AS repair_notes
               FROM Bookings b JOIN Cars c ON c.car_id = b.car_id
               LEFT JOIN Repair_Orders r ON r.booking_id = b.booking_id
               WHERE c.customer_id = ? ORDER BY b.booking_date DESC, b.time_slot""",
            (customer_id,)).fetchall()

    @staticmethod
    def pending():
        return get_db().execute(
            """SELECT b.*, c.plate_number, c.brand, c.model, u.name AS customer_name
               FROM Bookings b JOIN Cars c ON c.car_id = b.car_id
               JOIN Users u ON u.user_id = c.customer_id
               WHERE b.status = 'Pending' ORDER BY b.booking_date, b.time_slot""").fetchall()

    @staticmethod
    def approve(booking_id, admin_id, mechanic_id):
        from models.repair_order import RepairOrder
        db = get_db()
        booking = Booking.get(booking_id)
        if not booking:
            raise ValueError("Booking not found.")
        if booking["status"] != "Pending":
            raise ValueError("This booking was already reviewed.")
        mech = db.execute("SELECT role FROM Users WHERE user_id = ?", (mechanic_id,)).fetchone()
        if not mech or mech["role"] != "Mechanic":
            raise ValueError("Please choose a mechanic.")
        db.execute("UPDATE Bookings SET status='Approved', admin_id=? WHERE booking_id=?",
                   (admin_id, booking_id))
        db.commit()
        return RepairOrder.create(booking_id, mechanic_id)

    @staticmethod
    def reject(booking_id, admin_id):
        booking = Booking.get(booking_id)
        if not booking:
            raise ValueError("Booking not found.")
        if booking["status"] != "Pending":
            raise ValueError("This booking was already reviewed.")
        db = get_db()
        db.execute("UPDATE Bookings SET status='Rejected', admin_id=? WHERE booking_id=?",
                   (admin_id, booking_id))
        db.commit()
