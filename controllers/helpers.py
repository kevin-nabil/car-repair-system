"""Shared controller helpers: login / role protection decorators."""
from functools import wraps
from flask import session, redirect, url_for, flash, g
from models import User


def load_current_user():
    uid = session.get("user_id")
    g.user = User.get(uid) if uid else None


def role_required(*roles):
    """Decorator: only logged-in users with one of the roles may open the page."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.user is None:
                flash("Please log in first.", "warning")
                return redirect(url_for("auth.login"))
            if g.user["role"] not in roles:
                flash("You are not allowed to open that page.", "danger")
                return redirect(url_for("auth.home"))
            return view(*args, **kwargs)
        return wrapped
    return decorator
