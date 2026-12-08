import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

SERVICES = {  # service type -> labour price (EGP)
    "Oil Change": 300,
    "Brake Repair": 800,
    "Engine Diagnostics": 500,
    "Tire Replacement": 600,
    "AC Repair": 700,
    "General Maintenance": 400,
}
TIME_SLOTS = ["09:00-10:00", "10:00-11:00", "11:00-12:00", "12:00-13:00",
              "14:00-15:00", "15:00-16:00", "16:00-17:00"]
ROLES = ("Customer", "Mechanic", "Admin")
BOOKING_STATUSES = ("Pending", "Approved", "Rejected")
ORDER_STATUSES = ("Pending", "In Progress", "Completed")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    DATABASE = os.path.join(BASE_DIR, "carrepair.db")


class TestConfig(Config):
    TESTING = True
    DATABASE = ":memory:"
