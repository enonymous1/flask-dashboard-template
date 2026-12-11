from conftest import csrf_token, login


def test_login_page_renders(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert b"Sign in" in response.data


def test_dashboard_redirects_when_signed_out(client):
    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_login_and_logout_flow(client):
    response = login(client)
    assert response.status_code == 302
    assert "/dashboard" in response.headers["Location"]

    response = client.get("/dashboard")
    assert response.status_code == 200
    assert b"Open items" in response.data
    assert b"built-in method" not in response.data

    token = csrf_token(client, "/dashboard")
    response = client.post("/logout", data={"csrf_token": token})
    assert response.status_code == 302

    response = client.get("/dashboard")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_bad_password_rejected(client):
    response = login(client, password="wrong-password")
    assert response.status_code == 401
    assert b"Invalid username or password" in response.data
    assert client.get("/dashboard").status_code == 302


def test_unknown_user_rejected(client):
    response = login(client, username="nobody", password="whatever-123")
    assert response.status_code == 401
