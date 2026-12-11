import pytest

from dashboard import create_app
from dashboard.seed import seed_demo


def test_secret_key_required_in_production(tmp_path, monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app(
            {
                "TESTING": True,
                "ENV": "production",
                "DATABASE": str(tmp_path / "prod.db"),
            }
        )


def test_production_with_secret_key_starts(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "ENV": "production",
            "SECRET_KEY": "real-production-secret",
            "DATABASE": str(tmp_path / "prod.db"),
        }
    )
    assert app.test_client().get("/login").status_code == 200


def test_seed_refuses_in_production(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "ENV": "production",
            "SECRET_KEY": "real-production-secret",
            "DATABASE": str(tmp_path / "prod.db"),
        }
    )
    with pytest.raises(RuntimeError, match="production"):
        seed_demo(app)


def test_seed_is_idempotent(app):
    seed_demo(app)
    seed_demo(app)
    client = app.test_client()
    from conftest import login

    login(client)
    page = client.get("/users").get_data(as_text=True)
    assert page.count("<td>alex.example</td>") == 1
