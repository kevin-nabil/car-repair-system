"""CustomerController: cars, bookings, repair tracking, invoices and payment."""
from flask import Blueprint, render_template, request, redirect, url_for, flash, g
from config import SERVICES, TIME_SLOTS
from models import Car, Booking, Invoice
from controllers.helpers import role_required

bp = Blueprint("customer", __name__, url_prefix="/customer")


@bp.route("/")
@role_required("Customer")
def dashboard():
    return render_template("customer/dashboard.html", cars=Car.for_customer(g.user["user_id"]),
                           bookings=Booking.for_customer(g.user["user_id"]),
                           invoices=Invoice.for_customer(g.user["user_id"]))


@bp.route("/cars", methods=["GET", "POST"])
@role_required("Customer")
def cars():
    if request.method == "POST":
        f = request.form
        try:
            Car.add(g.user["user_id"], f.get("plate_number"), f.get("brand"), f.get("model"), f.get("year"))
            flash("Car added.", "success")
            return redirect(url_for("customer.cars"))
        except ValueError as err:
            flash(str(err), "danger")
    return render_template("customer/cars.html", cars=Car.for_customer(g.user["user_id"]))


@bp.route("/book", methods=["GET", "POST"])
@role_required("Customer")
def book():
    my_cars = Car.for_customer(g.user["user_id"])
    if request.method == "POST":
        f = request.form
        try:
            Booking.create(int(f.get("car_id") or 0), g.user["user_id"], f.get("service_type"),
                           f.get("booking_date"), f.get("time_slot"))
            flash("Appointment requested. It waits for admin approval.", "success")
            return redirect(url_for("customer.bookings"))
        except ValueError as err:
            flash(str(err), "danger")
    return render_template("customer/book.html", cars=my_cars, services=SERVICES, slots=TIME_SLOTS)


@bp.route("/bookings")
@role_required("Customer")
def bookings():
    return render_template("customer/bookings.html", bookings=Booking.for_customer(g.user["user_id"]))


@bp.route("/invoices")
@role_required("Customer")
def invoices():
    return render_template("customer/invoices.html", invoices=Invoice.for_customer(g.user["user_id"]))


@bp.route("/invoices/<int:invoice_id>/pay", methods=["POST"])
@role_required("Customer")
def pay(invoice_id):
    try:
        Invoice.pay(invoice_id, g.user["user_id"])
        flash("Payment successful. Thank you!", "success")
    except ValueError as err:
        flash(str(err), "danger")
    return redirect(url_for("customer.invoices"))
