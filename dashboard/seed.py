"""Fictional demo seed data.

Demo credentials are documented in the README as demo-only. Seeding
refuses to run in production so demo accounts can never reach a real
deployment by accident.
"""

from __future__ import annotations

import secrets

from werkzeug.security import generate_password_hash

from . import db

# Demo-only accounts (see README). Never use these outside a local demo.
DEMO_USERS = [
    ("admin", "Admin User", "demo-admin-password", "admin"),
    ("demo", "Demo User", "demo-user-password", "user"),
]

# Extra fictional users with unusable (random, undocumented) passwords so
# the users list looks real without creating more known credentials.
EXTRA_USERS = [
    ("alex.example", "Alex Example", "user"),
    ("sam.sample", "Sam Sample", "user"),
]

DEMO_ITEMS = [
    ("Review onboarding checklist", "Alex Example", "open"),
    ("Update inventory spreadsheet", "Sam Sample", "open"),
    ("Schedule quarterly planning", "Admin User", "done"),
    ("Audit user accounts", "Demo User", "open"),
    ("Publish release notes", "Alex Example", "done"),
]


def seed_demo(app) -> None:
    if app.config.get("ENV") == "production":
        raise RuntimeError(
            "Refusing to seed demo data when FLASK_ENV=production. "
            "Demo credentials must never reach production."
        )
    with app.app_context():
        connection = db.get_db()
        for username, display_name, password, role in DEMO_USERS:
            connection.execute(
                "INSERT OR IGNORE INTO users"
                " (username, display_name, password_hash, role)"
                " VALUES (?, ?, ?, ?)",
                (username, display_name, generate_password_hash(password), role),
            )
        for username, display_name, role in EXTRA_USERS:
            connection.execute(
                "INSERT OR IGNORE INTO users"
                " (username, display_name, password_hash, role)"
                " VALUES (?, ?, ?, ?)",
                (
                    username,
                    display_name,
                    generate_password_hash(secrets.token_urlsafe(32)),
                    role,
                ),
            )
        existing_items = connection.execute(
            "SELECT COUNT(*) FROM items"
        ).fetchone()[0]
        if existing_items == 0:
            connection.executemany(
                "INSERT INTO items (name, owner, status) VALUES (?, ?, ?)",
                DEMO_ITEMS,
            )
        connection.commit()
