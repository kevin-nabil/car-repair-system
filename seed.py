"""Fill the database with demo data:  python seed.py"""
from app import create_app
from models import User, Car, SparePart

app = create_app()
with app.app_context():
    if not User.find_by_email("admin@garage.com"):
        User.create("Garage Admin", "admin@garage.com", "admin123", "01000000001", "Admin")
        User.create("Mohamed Mechanic", "mechanic@garage.com", "mech123", "01000000002", "Mechanic")
        User.create("Ali Mechanic", "ali@garage.com", "mech123", "01000000004", "Mechanic")
        cid = User.create("Kevin Customer", "customer@garage.com", "cust123", "01000000003", "Customer")
        Car.add(cid, "ABC 1234", "Toyota", "Corolla", 2018)
        for name, qty, price in [("Brake Pads", 20, 250), ("Oil Filter", 30, 80),
                                 ("Spark Plug", 40, 60), ("Car Battery", 4, 1800), ("Tire", 12, 900)]:
            SparePart.add(name, qty, price)
    print("Demo data ready.")
    print("admin@garage.com / admin123   mechanic@garage.com / mech123   customer@garage.com / cust123")
