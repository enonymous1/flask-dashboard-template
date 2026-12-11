"""Routes: login/logout, dashboard home, users (admin), settings."""

from __future__ import annotations

import sqlite3

from flask import (
    Blueprint,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from . import db
from .auth import login_required, role_required

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    if getattr(g, "user", None) is None:
        return redirect(url_for("main.login"))
    return redirect(url_for("main.dashboard"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db.get_user_by_username(username)
        if user is None or not check_password_hash(
            user["password_hash"], password
        ):
            flash("Invalid username or password.", "error")
            return render_template("login.html"), 401
        session.clear()
        session["user_id"] = user["id"]
        next_page = request.args.get("next", "")
        if not next_page.startswith("/") or next_page.startswith("//"):
            next_page = url_for("main.dashboard")
        return redirect(next_page)
    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("main.login"))


@bp.route("/dashboard")
@login_required
def dashboard():
    connection = db.get_db()
    stats = {
        "users": connection.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        "admins": connection.execute(
            "SELECT COUNT(*) FROM users WHERE role = 'admin'"
        ).fetchone()[0],
        "total_items": connection.execute(
            "SELECT COUNT(*) FROM items"
        ).fetchone()[0],
        "open_items": connection.execute(
            "SELECT COUNT(*) FROM items WHERE status = 'open'"
        ).fetchone()[0],
    }
    items = connection.execute(
        "SELECT * FROM items ORDER BY status, updated_at DESC"
    ).fetchall()
    return render_template("dashboard.html", stats=stats, items=items)


@bp.route("/users", methods=["GET", "POST"])
@role_required("admin")
def users():
    connection = db.get_db()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        display_name = request.form.get("display_name", "").strip()
        role = request.form.get("role", "user")
        password = request.form.get("password", "")
        if role not in ("admin", "user"):
            role = "user"
        if not username or not display_name or len(password) < 8:
            flash(
                "Username, display name, and a password of at least "
                "8 characters are required.",
                "error",
            )
        else:
            try:
                connection.execute(
                    "INSERT INTO users"
                    " (username, display_name, password_hash, role)"
                    " VALUES (?, ?, ?, ?)",
                    (
                        username,
                        display_name,
                        generate_password_hash(password),
                        role,
                    ),
                )
                connection.commit()
                flash(f"User {username} created.", "success")
            except sqlite3.IntegrityError:
                flash(f"Username {username} already exists.", "error")
        return redirect(url_for("main.users"))

    all_users = connection.execute(
        "SELECT * FROM users ORDER BY role, username"
    ).fetchall()
    return render_template("users.html", users=all_users)


@bp.route("/users/<int:user_id>/delete", methods=["POST"])
@role_required("admin")
def delete_user(user_id: int):
    if g.user["id"] == user_id:
        flash("You cannot delete your own account.", "error")
        return redirect(url_for("main.users"))
    connection = db.get_db()
    cursor = connection.execute("DELETE FROM users WHERE id = ?", (user_id,))
    connection.commit()
    if cursor.rowcount == 0:
        abort(404)
    flash("User deleted.", "success")
    return redirect(url_for("main.users"))


@bp.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    if request.method == "POST":
        display_name = request.form.get("display_name", "").strip()
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        if not display_name:
            flash("Display name is required.", "error")
            return redirect(url_for("main.settings"))
        connection = db.get_db()
        if new_password:
            if not check_password_hash(
                g.user["password_hash"], current_password
            ):
                flash("Current password is incorrect.", "error")
                return redirect(url_for("main.settings"))
            if len(new_password) < 8:
                flash("New password must be at least 8 characters.", "error")
                return redirect(url_for("main.settings"))
            connection.execute(
                "UPDATE users SET display_name = ?, password_hash = ?"
                " WHERE id = ?",
                (
                    display_name,
                    generate_password_hash(new_password),
                    g.user["id"],
                ),
            )
        else:
            connection.execute(
                "UPDATE users SET display_name = ? WHERE id = ?",
                (display_name, g.user["id"]),
            )
        connection.commit()
        flash("Settings saved.", "success")
        return redirect(url_for("main.settings"))
    return render_template("settings.html")
