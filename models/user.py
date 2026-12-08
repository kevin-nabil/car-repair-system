"""User model (Customer, Mechanic and Admin share one table, separated by role)."""
import re
from werkzeug.security import generate_password_hash, check_password_hash
from config import ROLES
from models.db import get_db

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class User:
    @staticmethod
    def create(name, email, password, phone="", role="Customer"):
        name, email = (name or "").strip(), (email or "").strip().lower()
        if not name:
            raise ValueError("Name is required.")
        if not EMAIL_RE.match(email):
            raise ValueError("Enter a valid email address.")
        if len(password or "") < 6:
            raise ValueError("Password must be at least 6 characters.")
        if role not in ROLES:
            raise ValueError("Invalid role.")
        if User.find_by_email(email):
            raise ValueError("This email is already registered.")
        db = get_db()
        cur = db.execute(
            "INSERT INTO Users (name, email, password_hash, phone, role) VALUES (?,?,?,?,?)",
            (name, email, generate_password_hash(password), (phone or "").strip(), role))
        db.commit()
        return cur.lastrowid

    @staticmethod
    def authenticate(email, password):
        user = User.find_by_email((email or "").strip().lower())
        if user and check_password_hash(user["password_hash"], password or ""):
            return user
        return None

    @staticmethod
    def find_by_email(email):
        return get_db().execute("SELECT * FROM Users WHERE email = ?", (email,)).fetchone()

    @staticmethod
    def get(user_id):
        return get_db().execute("SELECT * FROM Users WHERE user_id = ?", (user_id,)).fetchone()

    @staticmethod
    def all():
        return get_db().execute("SELECT * FROM Users ORDER BY user_id").fetchall()

    @staticmethod
    def by_role(role):
        return get_db().execute("SELECT * FROM Users WHERE role = ? ORDER BY name", (role,)).fetchall()

    @staticmethod
    def update(user_id, name, phone, role):
        if role not in ROLES:
            raise ValueError("Invalid role.")
        if not (name or "").strip():
            raise ValueError("Name is required.")
        db = get_db()
        db.execute("UPDATE Users SET name=?, phone=?, role=? WHERE user_id=?",
                   (name.strip(), (phone or "").strip(), role, user_id))
        db.commit()

    @staticmethod
    def delete(user_id):
        db = get_db()
        try:
            db.execute("DELETE FROM Users WHERE user_id = ?", (user_id,))
            db.commit()
        except Exception:
            db.rollback()
            raise ValueError("This user has cars or jobs and cannot be deleted.")
