from conftest import login, q
from test_workflow import make_booking, approve


def test_TC26_request_part_reduces_stock(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    assert b"Spare part requested" in client.post("/mechanic/jobs/1/parts", data={"part_id": 1, "quantity": 3},
                                                 follow_redirects=True).data
    assert q(app, "SELECT quantity_in_stock s FROM Spare_Parts WHERE part_id=1")[0]["s"] == 7
    assert q(app, "SELECT COUNT(*) c FROM Part_Requests")[0]["c"] == 1


def test_TC27_request_part_not_enough_stock(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    r = client.post("/mechanic/jobs/1/parts", data={"part_id": 2, "quantity": 5}, follow_redirects=True)
    assert b"Not enough stock" in r.data
    assert q(app, "SELECT quantity_in_stock s FROM Spare_Parts WHERE part_id=2")[0]["s"] == 1


def test_TC28_admin_adds_edits_deletes_part(client, app):
    login(client, "admin@t.com", "admin123")
    client.post("/admin/parts", data={"name": "Oil Filter", "quantity": "5", "price": "80"})
    pid = q(app, "SELECT part_id FROM Spare_Parts WHERE name='Oil Filter'")[0]["part_id"]
    client.post(f"/admin/parts/{pid}/edit", data={"name": "Oil Filter", "quantity": "9", "price": "85"})
    assert q(app, "SELECT quantity_in_stock s FROM Spare_Parts WHERE part_id=?", (pid,))[0]["s"] == 9
    client.post(f"/admin/parts/{pid}/delete")
    assert not q(app, "SELECT 1 FROM Spare_Parts WHERE part_id=?", (pid,))


def test_TC29_part_validation(client):
    login(client, "admin@t.com", "admin123")
    assert b"cannot be negative" in client.post("/admin/parts", data={"name": "X", "quantity": "-1", "price": "5"}).data
    assert b"must be numbers" in client.post("/admin/parts", data={"name": "X", "quantity": "a", "price": "5"}).data


def test_TC30_part_used_in_repair_cannot_be_deleted(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    client.post("/mechanic/jobs/1/parts", data={"part_id": 1, "quantity": 1})
    client.get("/logout")
    login(client, "admin@t.com", "admin123")
    assert b"cannot be deleted" in client.post("/admin/parts/1/delete", follow_redirects=True).data


def test_TC31_admin_manages_users(client, app):
    login(client, "admin@t.com", "admin123")
    client.post("/admin/users", data={"name": "New Mech", "email": "nm@t.com", "password": "abcdef",
                                      "phone": "", "role": "Mechanic"})
    row = q(app, "SELECT user_id, role FROM Users WHERE email='nm@t.com'")[0]
    assert row["role"] == "Mechanic"
    client.post(f"/admin/users/{row['user_id']}/edit", data={"name": "Renamed", "phone": "1", "role": "Customer"})
    assert q(app, "SELECT name FROM Users WHERE user_id=?", (row["user_id"],))[0]["name"] == "Renamed"
    client.post(f"/admin/users/{row['user_id']}/delete")
    assert not q(app, "SELECT 1 FROM Users WHERE email='nm@t.com'")


def test_TC32_admin_cannot_delete_himself(client, app):
    login(client, "admin@t.com", "admin123")
    aid = q(app, "SELECT user_id FROM Users WHERE email='admin@t.com'")[0]["user_id"]
    assert b"cannot delete your own" in client.post(f"/admin/users/{aid}/delete", follow_redirects=True).data


def test_TC33_reports_show_numbers(client, app, future_day):
    make_booking(client, future_day)
    approve(client, app)
    login(client, "mech@t.com", "mech123")
    client.post("/mechanic/jobs/1/status", data={"status": "Completed", "notes": ""})
    client.get("/logout")
    login(client, "admin@t.com", "admin123")
    page = client.get("/admin/reports").data
    assert b"Unpaid 800.00" in page and b"Brake Repair" in page and b"Low stock" in page
