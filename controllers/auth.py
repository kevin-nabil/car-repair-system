"""AuthController: register, login, logout and the role-based home page."""
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, g
from models import User

bp = Blueprint("auth", __name__)
HOME = {"Customer": "customer.dashboard", "Mechanic": "mechanic.jobs", "Admin": "admin.dashboard"}


@bp.route("/")
def home():
    if g.user is None:
        return redirect(url_for("auth.login"))
    return redirect(url_for(HOME[g.user["role"]]))


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            User.create(request.form.get("name"), request.form.get("email"),
                        request.form.get("password"), request.form.get("phone"), "Customer")
        except ValueError as err:
            flash(str(err), "danger")
            return render_template("register.html", form=request.form), 400
        flash("Account created. You can log in now.", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html", form={})


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.authenticate(request.form.get("email"), request.form.get("password"))
        if user is None:
            flash("Wrong email or password.", "danger")
            return render_template("login.html"), 401
        session.clear()
        session["user_id"] = user["user_id"]
        return redirect(url_for(HOME[user["role"]]))
    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    flash("You are logged out.", "info")
    return redirect(url_for("auth.login"))
