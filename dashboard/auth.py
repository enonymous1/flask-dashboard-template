"""Authentication helpers: login guard and role guard."""

from __future__ import annotations

from functools import wraps

from flask import abort, g, redirect, request, url_for


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if getattr(g, "user", None) is None:
            return redirect(url_for("main.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def role_required(role: str):
    """Require the current user to hold ``role`` (admin satisfies all)."""

    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = getattr(g, "user", None)
            if user is None:
                return redirect(url_for("main.login", next=request.path))
            if user["role"] != role and user["role"] != "admin":
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator
