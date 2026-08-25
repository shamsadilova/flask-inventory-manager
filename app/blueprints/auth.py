import functools

from flask import (Blueprint, flash, g, redirect, render_template, request,
                   session, url_for)

from ..errors import AppError
from ..repositories import user_repository
from ..services import auth_service

bp = Blueprint("auth", __name__, url_prefix="/auth")


@bp.before_app_request
def load_logged_in_user():
    user_id = session.get("user_id")
    g.user = user_repository.find_by_id(user_id) if user_id else None


def login_required(view):
    @functools.wraps(view)
    def wrapped(**kwargs):
        if g.user is None:
            return redirect(url_for("auth.login", next=request.path))
        return view(**kwargs)

    return wrapped


@bp.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        user = auth_service.authenticate(
            request.form.get("username"), request.form.get("password")
        )
        if user is None:
            flash("Wrong username or password.", "error")
        else:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(request.args.get("next") or url_for("dashboard.index"))
    return render_template("auth/login.html")


@bp.route("/register", methods=("GET", "POST"))
def register():
    if request.method == "POST":
        try:
            auth_service.register(
                request.form.get("username"), request.form.get("password")
            )
        except AppError as exc:
            flash(exc.message, "error")
        else:
            flash("Account created, you can log in now.", "success")
            return redirect(url_for("auth.login"))
    return render_template("auth/register.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
