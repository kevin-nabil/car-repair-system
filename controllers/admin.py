"""AdminController: booking review, user management, spare parts inventory and reports."""
from flask import Blueprint, render_template, request, redirect, url_for, flash, g
from config import ROLES
from models import User, Booking, SparePart, PartRequest, Report
from controllers.helpers import role_required

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@role_required("Admin")
def dashboard():
    return render_template("admin/dashboard.html", stats=Report.summary(), pending=len(Booking.pending()))


@bp.route("/bookings")
@role_required("Admin")
def bookings():
    return render_template("admin/bookings.html", bookings=Booking.pending(),
                           mechanics=User.by_role("Mechanic"))


@bp.route("/bookings/<int:booking_id>/approve", methods=["POST"])
@role_required("Admin")
def approve(booking_id):
    try:
        Booking.approve(booking_id, g.user["user_id"], int(request.form.get("mechanic_id") or 0))
        flash("Booking approved and assigned to the mechanic.", "success")
    except ValueError as err:
        flash(str(err), "danger")
    return redirect(url_for("admin.bookings"))


@bp.route("/bookings/<int:booking_id>/reject", methods=["POST"])
@role_required("Admin")
def reject(booking_id):
    try:
        Booking.reject(booking_id, g.user["user_id"])
        flash("Booking rejected.", "info")
    except ValueError as err:
        flash(str(err), "danger")
    return redirect(url_for("admin.bookings"))


@bp.route("/users", methods=["GET", "POST"])
@role_required("Admin")
def users():
    if request.method == "POST":
        f = request.form
        try:
            User.create(f.get("name"), f.get("email"), f.get("password"), f.get("phone"), f.get("role"))
            flash("User added.", "success")
            return redirect(url_for("admin.users"))
        except ValueError as err:
            flash(str(err), "danger")
    return render_template("admin/users.html", users=User.all(), roles=ROLES)


@bp.route("/users/<int:user_id>/edit", methods=["POST"])
@role_required("Admin")
def edit_user(user_id):
    f = request.form
    try:
        User.update(user_id, f.get("name"), f.get("phone"), f.get("role"))
        flash("User updated.", "success")
    except ValueError as err:
        flash(str(err), "danger")
    return redirect(url_for("admin.users"))


@bp.route("/users/<int:user_id>/delete", methods=["POST"])
@role_required("Admin")
def delete_user(user_id):
    if user_id == g.user["user_id"]:
        flash("You cannot delete your own account.", "danger")
    else:
        try:
            User.delete(user_id)
            flash("User deleted.", "info")
        except ValueError as err:
            flash(str(err), "danger")
    return redirect(url_for("admin.users"))


@bp.route("/parts", methods=["GET", "POST"])
@role_required("Admin")
def parts():
    if request.method == "POST":
        f = request.form
        try:
            SparePart.add(f.get("name"), f.get("quantity"), f.get("price"))
            flash("Spare part added.", "success")
            return redirect(url_for("admin.parts"))
        except ValueError as err:
            flash(str(err), "danger")
    return render_template("admin/parts.html", parts=SparePart.all(), requests=PartRequest.all())


@bp.route("/parts/<int:part_id>/edit", methods=["POST"])
@role_required("Admin")
def edit_part(part_id):
    f = request.form
    try:
        SparePart.update(part_id, f.get("name"), f.get("quantity"), f.get("price"))
        flash("Spare part updated.", "success")
    except ValueError as err:
        flash(str(err), "danger")
    return redirect(url_for("admin.parts"))


@bp.route("/parts/<int:part_id>/delete", methods=["POST"])
@role_required("Admin")
def delete_part(part_id):
    try:
        SparePart.delete(part_id)
        flash("Spare part deleted.", "info")
    except ValueError as err:
        flash(str(err), "danger")
    return redirect(url_for("admin.parts"))


@bp.route("/reports")
@role_required("Admin")
def reports():
    return render_template("admin/reports.html", stats=Report.summary(), invoices=Report.invoices())
