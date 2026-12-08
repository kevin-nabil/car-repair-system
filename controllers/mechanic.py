"""MechanicController: assigned jobs, status updates and spare-part requests."""
from flask import Blueprint, render_template, request, redirect, url_for, flash, g
from config import ORDER_STATUSES
from models import RepairOrder, SparePart, PartRequest
from controllers.helpers import role_required

bp = Blueprint("mechanic", __name__, url_prefix="/mechanic")


@bp.route("/jobs")
@role_required("Mechanic")
def jobs():
    return render_template("mechanic/jobs.html", jobs=RepairOrder.for_mechanic(g.user["user_id"]))


@bp.route("/jobs/<int:order_id>")
@role_required("Mechanic")
def job(order_id):
    order = RepairOrder.get(order_id)
    if not order or order["mechanic_id"] != g.user["user_id"]:
        flash("This job is not assigned to you.", "danger")
        return redirect(url_for("mechanic.jobs"))
    return render_template("mechanic/job.html", job=order, statuses=ORDER_STATUSES,
                           parts=SparePart.all(), requests=PartRequest.for_order(order_id))


@bp.route("/jobs/<int:order_id>/status", methods=["POST"])
@role_required("Mechanic")
def update_status(order_id):
    try:
        RepairOrder.update_status(order_id, g.user["user_id"], request.form.get("status"),
                                  request.form.get("notes"))
        flash("Job status updated.", "success")
    except ValueError as err:
        flash(str(err), "danger")
    return redirect(url_for("mechanic.job", order_id=order_id))


@bp.route("/jobs/<int:order_id>/parts", methods=["POST"])
@role_required("Mechanic")
def request_part(order_id):
    try:
        PartRequest.create(order_id, g.user["user_id"], int(request.form.get("part_id") or 0),
                           request.form.get("quantity"))
        flash("Spare part requested.", "success")
    except ValueError as err:
        flash(str(err), "danger")
    return redirect(url_for("mechanic.job", order_id=order_id))
