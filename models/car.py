"""Car model."""
from datetime import date
from models.db import get_db


class Car:
    @staticmethod
    def add(customer_id, plate_number, brand, model, year):
        plate_number = (plate_number or "").strip().upper()
        brand, model = (brand or "").strip(), (model or "").strip()
        if not (plate_number and brand and model):
            raise ValueError("Plate number, brand and model are required.")
        try:
            year = int(year) if str(year).strip() else None
        except ValueError:
            raise ValueError("Year must be a number.")
        if year is not None and not (1950 <= year <= date.today().year + 1):
            raise ValueError("Enter a realistic year of manufacture.")
        db = get_db()
        if db.execute("SELECT 1 FROM Cars WHERE plate_number = ?", (plate_number,)).fetchone():
            raise ValueError("A car with this plate number already exists.")
        cur = db.execute(
            "INSERT INTO Cars (customer_id, plate_number, brand, model, year) VALUES (?,?,?,?,?)",
            (customer_id, plate_number, brand, model, year))
        db.commit()
        return cur.lastrowid

    @staticmethod
    def for_customer(customer_id):
        return get_db().execute(
            "SELECT * FROM Cars WHERE customer_id = ? ORDER BY car_id", (customer_id,)).fetchall()

    @staticmethod
    def get(car_id):
        return get_db().execute("SELECT * FROM Cars WHERE car_id = ?", (car_id,)).fetchone()
