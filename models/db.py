"""Database access (Model layer): connection handling and schema of the 7 ERD tables."""
import sqlite3
from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS Users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    phone         TEXT,
    role          TEXT NOT NULL CHECK (role IN ('Customer','Mechanic','Admin'))
);
CREATE TABLE IF NOT EXISTS Cars (
    car_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id  INTEGER NOT NULL REFERENCES Users(user_id),
    plate_number TEXT NOT NULL UNIQUE,
    brand        TEXT NOT NULL,
    model        TEXT NOT NULL,
    year         INTEGER
);
CREATE TABLE IF NOT EXISTS Bookings (
    booking_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    car_id       INTEGER NOT NULL REFERENCES Cars(car_id),
    admin_id     INTEGER REFERENCES Users(user_id),
    service_type TEXT NOT NULL,
    booking_date TEXT NOT NULL,
    time_slot    TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'Pending'
                 CHECK (status IN ('Pending','Approved','Rejected')),
    UNIQUE (booking_date, time_slot)
);
CREATE TABLE IF NOT EXISTS Repair_Orders (
    order_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id  INTEGER NOT NULL UNIQUE REFERENCES Bookings(booking_id),
    mechanic_id INTEGER NOT NULL REFERENCES Users(user_id),
    status      TEXT NOT NULL DEFAULT 'Pending'
                CHECK (status IN ('Pending','In Progress','Completed')),
    notes       TEXT,
    start_date  TEXT,
    end_date    TEXT
);
CREATE TABLE IF NOT EXISTS Invoices (
    invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id   INTEGER NOT NULL UNIQUE REFERENCES Repair_Orders(order_id),
    amount     DECIMAL(10,2) NOT NULL,
    issue_date TEXT NOT NULL,
    is_paid    BOOLEAN NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS Spare_Parts (
    part_id           INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT NOT NULL,
    quantity_in_stock INTEGER NOT NULL DEFAULT 0,
    unit_price        DECIMAL(10,2) NOT NULL
);
CREATE TABLE IF NOT EXISTS Part_Requests (
    request_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id     INTEGER NOT NULL REFERENCES Repair_Orders(order_id),
    part_id      INTEGER NOT NULL REFERENCES Spare_Parts(part_id),
    quantity     INTEGER NOT NULL,
    request_date TEXT NOT NULL
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    get_db().executescript(SCHEMA)
    get_db().commit()
