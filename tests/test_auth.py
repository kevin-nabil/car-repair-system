from conftest import login, q


def test_TC01_register_new_customer(client, app):
    r = client.post("/register", data={"name": "New", "email": "new@t.com", "password": "secret1", "phone": "1"},
                    follow_redirects=True)
    assert b"Account created" in r.data
    assert q(app, "SELECT role FROM Users WHERE email='new@t.com'")[0]["role"] == "Customer"


def test_TC02_register_duplicate_email_rejected(client):
    r = client.post("/register", data={"name": "X", "email": "cust@t.com", "password": "secret1"})
    assert r.status_code == 400 and b"already registered" in r.data


def test_TC03_register_short_password_rejected(client):
    r = client.post("/register", data={"name": "X", "email": "x@t.com", "password": "123"})
    assert r.status_code == 400 and b"at least 6" in r.data


def test_TC04_password_is_stored_hashed(app):
    row = q(app, "SELECT password_hash FROM Users WHERE email='cust@t.com'")[0]
    assert row["password_hash"] != "cust123" and len(row["password_hash"]) > 30


def test_TC05_login_each_role_goes_to_its_home(client):
    assert b"Welcome, Cust" in login(client, "cust@t.com", "cust123").data
    client.get("/logout")
    assert b"My Assigned Jobs" in login(client, "mech@t.com", "mech123").data
    client.get("/logout")
    assert b"Admin Dashboard" in login(client, "admin@t.com", "admin123").data


def test_TC06_login_wrong_password(client):
    r = client.post("/login", data={"email": "cust@t.com", "password": "bad"})
    assert r.status_code == 401 and b"Wrong email or password" in r.data


def test_TC07_pages_need_login(client):
    r = client.get("/customer/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_TC08_role_based_access(client):
    login(client, "cust@t.com", "cust123")
    r = client.get("/admin/", follow_redirects=True)
    assert b"not allowed" in r.data
    assert client.get("/mechanic/jobs", follow_redirects=True).status_code == 200
    assert b"not allowed" in client.get("/mechanic/jobs", follow_redirects=True).data
