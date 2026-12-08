from conftest import login, q


def test_TC09_add_car(client, app):
    login(client, "cust@t.com", "cust123")
    r = client.post("/customer/cars", data={"plate_number": "xyz 999", "brand": "Kia", "model": "Rio", "year": "2020"},
                    follow_redirects=True)
    assert b"Car added" in r.data and b"XYZ 999" in r.data


def test_TC10_add_car_duplicate_plate(client):
    login(client, "cust@t.com", "cust123")
    r = client.post("/customer/cars", data={"plate_number": "ABC 123", "brand": "Kia", "model": "Rio", "year": "2020"})
    assert b"already exists" in r.data


def test_TC11_add_car_missing_fields(client):
    login(client, "cust@t.com", "cust123")
    r = client.post("/customer/cars", data={"plate_number": "", "brand": "", "model": "", "year": ""})
    assert b"required" in r.data


def book(client, day, slot="10:00-11:00", car_id=1, service="Oil Change"):
    return client.post("/customer/book", data={"car_id": car_id, "service_type": service,
                       "booking_date": day, "time_slot": slot}, follow_redirects=True)


def test_TC12_book_appointment_is_pending(client, app, future_day):
    login(client, "cust@t.com", "cust123")
    assert b"waits for admin approval" in book(client, future_day).data
    assert q(app, "SELECT status FROM Bookings")[0]["status"] == "Pending"


def test_TC13_double_booking_same_slot_rejected(client, future_day):
    login(client, "cust@t.com", "cust123")
    book(client, future_day)
    assert b"already booked" in book(client, future_day).data


def test_TC14_past_date_rejected(client):
    login(client, "cust@t.com", "cust123")
    assert b"cannot be in the past" in book(client, "2020-01-01").data


def test_TC15_cannot_book_someone_elses_car(client, future_day):
    login(client, "cust2@t.com", "cust123")
    assert b"your own cars" in book(client, future_day).data


def test_TC16_customer_sees_waiting_status(client, future_day):
    login(client, "cust@t.com", "cust123")
    book(client, future_day)
    assert b"Waiting for admin approval" in client.get("/customer/bookings").data
