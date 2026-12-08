"""Spare part model (inventory managed by the admin)."""
from models.db import get_db


class SparePart:
    @staticmethod
    def _clean(name, quantity, price):
        name = (name or "").strip()
        if not name:
            raise ValueError("Part name is required.")
        try:
            quantity, price = int(quantity), float(price)
        except (TypeError, ValueError):
            raise ValueError("Quantity and price must be numbers.")
        if quantity < 0 or price < 0:
            raise ValueError("Quantity and price cannot be negative.")
        return name, quantity, price

    @staticmethod
    def add(name, quantity, price):
        name, quantity, price = SparePart._clean(name, quantity, price)
        db = get_db()
        cur = db.execute("INSERT INTO Spare_Parts (name, quantity_in_stock, unit_price) VALUES (?,?,?)",
                         (name, quantity, price))
        db.commit()
        return cur.lastrowid

    @staticmethod
    def update(part_id, name, quantity, price):
        name, quantity, price = SparePart._clean(name, quantity, price)
        db = get_db()
        db.execute("UPDATE Spare_Parts SET name=?, quantity_in_stock=?, unit_price=? WHERE part_id=?",
                   (name, quantity, price, part_id))
        db.commit()

    @staticmethod
    def delete(part_id):
        db = get_db()
        if db.execute("SELECT 1 FROM Part_Requests WHERE part_id = ?", (part_id,)).fetchone():
            raise ValueError("This part was used in a repair and cannot be deleted.")
        db.execute("DELETE FROM Spare_Parts WHERE part_id = ?", (part_id,))
        db.commit()

    @staticmethod
    def get(part_id):
        return get_db().execute("SELECT * FROM Spare_Parts WHERE part_id = ?", (part_id,)).fetchone()

    @staticmethod
    def all():
        return get_db().execute("SELECT * FROM Spare_Parts ORDER BY name").fetchall()
