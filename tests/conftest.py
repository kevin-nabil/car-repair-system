import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pytest
from datetime import date, timedelta
from app import create_app
from config import TestConfig
from models import User, Car, SparePart
from models.db import get_db


@pytest.fixture
def app(tmp_path):
    class Cfg(TestConfig):
        DATABASE = str(tmp_path / "test.db")
    app = create_app(Cfg)
    with app.app_context():
        User.create("Admin", "admin@t.com", "admin123", "", "Admin")
        User.create("Mech", "mech@t.com", "mech123", "", "Mechanic")
        User.create("Mech2", "mech2@t.com", "mech123", "", "Mechanic")
        cid = User.create("Cust", "cust@t.com", "cust123", "010", "Customer")
        User.create("Cust2", "cust2@t.com", "cust123", "011", "Customer")
        Car.add(cid, "ABC 123", "Toyota", "Corolla", 2018)
        SparePart.add("Brake Pads", 10, 250)
        SparePart.add("Battery", 1, 1800)
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, email, password):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)


@pytest.fixture
def future_day():
    return (date.today() + timedelta(days=3)).isoformat()


def user_id(app, email):
    with app.app_context():
        return User.find_by_email(email)["user_id"]


def q(app, sql, args=()):
    with app.app_context():
        return get_db().execute(sql, args).fetchall()
