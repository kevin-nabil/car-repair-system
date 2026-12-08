"""Admin approves -> mechanic works -> invoice -> customer pays."""
from conftest import login, q, user_id


def make_booking(client, day):
    login(client, "cust@t.com", "cust123")
    client.post("/customer/book", data={"car_id": 1, "service_type": "Brake Repair",
                "booking_date": day, "time_slot": "09:00-10:00"})
    client.get("/logout")


def approve(client, app, bid=1, mech="mech@t.com"):
    login(client, "admin@t.com", "admin123")
    r = client.post(f"/admin/bookings/{bid}/approve", data={"mechanic_id": user_id(app, mech)}, follow_redirects=True)
    client.get("/logout")
    return r


def test_TC17_admin_approves_and_assigns_mechanic(client, app, future_day):
    make_booking(client, future_day)
    assert b"approved and assigned" in approve(client, app).data
    assert q(app, "SELECT status FROM Bookings")[0]["status"] == "Approved"
    assert q(app, "SELECT status FROM Repair_Orders")[0]["status"] == "Pending"


def test_TC18_admin_rejects_booking(client, app, future_day):
    make_booking(client, future_day)
    login(client, "admin@t.com", "admin123")
    client.post("/admin/bookings/1/reject", follow_redirects=True)
    assert q(app, "SELECT status FROM Bookings")[0]["status"] == "Rejected"
    assert q(app, "SELECT COUNT(*) c FROM Repair_Orders")[0]["c"] == 0


def test_TC19_booking_cannot_be_reviewed_twice(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "admin@t.com", "admin123")
    r = client.post("/admin/bookings/1/reject", follow_redirects=True)
    assert b"already reviewed" in r.data


def test_TC20_mechanic_sees_only_his_jobs(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    assert b"Brake Repair" in client.get("/mechanic/jobs").data
    client.get("/logout")
    login(client, "mech2@t.com", "mech123")
    assert b"No jobs are assigned" in client.get("/mechanic/jobs").data
    assert b"not assigned to you" in client.get("/mechanic/jobs/1", follow_redirects=True).data


def test_TC21_mechanic_updates_status_and_customer_sees_it(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    client.post("/mechanic/jobs/1/status", data={"status": "In Progress", "notes": "Changing pads"})
    client.get("/logout")
    login(client, "cust@t.com", "cust123")
    page = client.get("/customer/bookings").data
    assert b"In Progress" in page and b"Changing pads" in page


def test_TC22_completing_job_creates_invoice_with_parts(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    client.post("/mechanic/jobs/1/parts", data={"part_id": 1, "quantity": 2})
    client.post("/mechanic/jobs/1/status", data={"status": "Completed", "notes": "Done"})
    inv = q(app, "SELECT amount, is_paid FROM Invoices")[0]
    assert inv["amount"] == 800 + 2 * 250 and inv["is_paid"] == 0


def test_TC23_completed_job_cannot_change(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    client.post("/mechanic/jobs/1/status", data={"status": "Completed", "notes": ""})
    r = client.post("/mechanic/jobs/1/status", data={"status": "Pending", "notes": ""}, follow_redirects=True)
    assert b"cannot be changed" in r.data


def test_TC24_customer_pays_invoice_online(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    client.post("/mechanic/jobs/1/status", data={"status": "Completed", "notes": ""})
    client.get("/logout")
    login(client, "cust@t.com", "cust123")
    assert b"Pay now" in client.get("/customer/invoices").data
    assert b"Payment successful" in client.post("/customer/invoices/1/pay", follow_redirects=True).data
    assert q(app, "SELECT is_paid FROM Invoices")[0]["is_paid"] == 1
    assert b"already paid" in client.post("/customer/invoices/1/pay", follow_redirects=True).data


def test_TC25_other_customer_cannot_pay_invoice(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    client.post("/mechanic/jobs/1/status", data={"status": "Completed", "notes": ""})
    client.get("/logout")
    login(client, "cust2@t.com", "cust123")
    assert b"Invoice not found" in client.post("/customer/invoices/1/pay", follow_redirects=True).data
    assert q(app, "SELECT is_paid FROM Invoices")[0]["is_paid"] == 0
