# Car Repair System (Phase 2)

Python / Flask web app with SQLite and a Bootstrap front end (MVC).

## Run it
```
pip install -r requirements.txt
python seed.py        # demo users, one car and some spare parts
python app.py         # open http://127.0.0.1:5000
```
Demo logins: admin@garage.com / admin123, mechanic@garage.com / mech123, customer@garage.com / cust123

## Run the tests
```
python -m pytest -v
```

## Structure (MVC)
- `models/`      Model: one class per table (User, Car, Booking, RepairOrder, Invoice, SparePart, PartRequest, Report)
- `controllers/` Controller: auth, customer, mechanic, admin (Flask Blueprints)
- `templates/`   View: Jinja2 + Bootstrap 5
- `tests/`       33 automated test cases (TC01-TC33)
