import re

import pytest

from dashboard import create_app
from dashboard.seed import seed_demo

CSRF_RE = re.compile(r'name="csrf_token" value="([^"]+)"')


@pytest.fixture()
def app(tmp_path):
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "DATABASE": str(tmp_path / "test.db"),
        }
    )
    seed_demo(application)
    return application


@pytest.fixture()
def client(app):
    return app.test_client()


def csrf_token(client, path="/login"):
    response = client.get(path)
    match = CSRF_RE.search(response.get_data(as_text=True))
    assert match, f"no CSRF token found on {path}"
    return match.group(1)


def login(client, username="admin", password="demo-admin-password"):
    token = csrf_token(client)
    return client.post(
        "/login",
        data={
            "username": username,
            "password": password,
            "csrf_token": token,
        },
    )
