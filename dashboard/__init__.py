"""Flask dashboard template application package."""

from __future__ import annotations

import os
import secrets
import sys
from pathlib import Path

from flask import Flask, g, session

from . import db
from .routes import bp as main_bp


def create_app(test_config: dict | None = None) -> Flask:
    """Application factory.

    Configuration comes from the environment:
    - FLASK_ENV: "production" requires SECRET_KEY (fails loud otherwise);
      anything else is development and gets a loud-warning dev fallback.
    - SECRET_KEY: session signing key.
    - DATABASE_PATH: SQLite file path (default: instance/dashboard.db).
    - PROJECT_NAME: display name (default: the template placeholder).
    """
    app = Flask(__name__, instance_relative_config=True)

    env = os.environ.get("FLASK_ENV", "development")
    secret_key = os.environ.get("SECRET_KEY")
    if test_config and "SECRET_KEY" in test_config:
        secret_key = test_config["SECRET_KEY"]
    if test_config and "ENV" in test_config:
        env = test_config["ENV"]

    if env == "production" and not secret_key:
        raise RuntimeError(
            "SECRET_KEY environment variable is required when "
            "FLASK_ENV=production. Refusing to start with an insecure key."
        )
    if not secret_key:
        secret_key = "dev-only-insecure-secret-key-change-me"
        print(
            "WARNING: SECRET_KEY is not set; using an insecure development "
            "fallback. Set SECRET_KEY before deploying anywhere real.",
            file=sys.stderr,
        )

    app.config.from_mapping(
        SECRET_KEY=secret_key,
        ENV=env,
        PROJECT_NAME=os.environ.get("PROJECT_NAME", "__PROJECT_NAME__"),
        DATABASE=os.environ.get(
            "DATABASE_PATH", str(Path(app.instance_path) / "dashboard.db")
        ),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=(env == "production"),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    database_path = Path(app.config["DATABASE"])
    if str(database_path) != ":memory:":
        database_path.parent.mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    with app.app_context():
        db.init_db()

    app.register_blueprint(main_bp)

    @app.before_request
    def load_current_user():
        user_id = session.get("user_id")
        g.user = db.get_user(user_id) if user_id else None

    @app.before_request
    def csrf_protect():
        from flask import abort, request

        if request.method == "POST":
            expected = session.get("csrf_token", "")
            supplied = request.form.get("csrf_token") or request.headers.get(
                "X-CSRFToken", ""
            )
            if not expected or not secrets.compare_digest(expected, supplied):
                abort(400, description="Invalid or missing CSRF token.")

    @app.context_processor
    def inject_globals():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        user = getattr(g, "user", None)
        initials = ""
        nav_open_items = 0
        if user is not None:
            parts = user["display_name"].split()
            initials = "".join(part[0] for part in parts[:2]).upper()
            nav_open_items = db.get_db().execute(
                "SELECT COUNT(*) FROM items WHERE status = 'open'"
            ).fetchone()[0]
        return {
            "csrf_token": session["csrf_token"],
            "current_user": user,
            "project_name": app.config["PROJECT_NAME"],
            "app_version": "0.1.0",
            "user_initials": initials,
            "nav_open_items": nav_open_items,
        }

    @app.cli.command("seed-demo")
    def seed_demo_command():
        """Seed fictional demo users/items (refuses in production)."""
        from .seed import seed_demo

        seed_demo(app)
        print("Demo data seeded (fictional users and items).")

    return app
