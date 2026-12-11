from conftest import csrf_token, login


def test_admin_can_reach_users_page(client):
    login(client, username="admin", password="demo-admin-password")
    response = client.get("/users")
    assert response.status_code == 200
    assert b"All users" in response.data
    assert b"Add user" in response.data


def test_regular_user_cannot_reach_users_page(client):
    login(client, username="demo", password="demo-user-password")
    assert client.get("/dashboard").status_code == 200
    assert client.get("/users").status_code == 403


def test_post_without_csrf_token_rejected(client):
    login(client)
    response = client.post(
        "/users",
        data={
            "username": "mallory",
            "display_name": "Mallory",
            "role": "admin",
            "password": "long-enough-password",
        },
    )
    assert response.status_code == 400


def test_post_with_wrong_csrf_token_rejected(client):
    login(client)
    response = client.post("/logout", data={"csrf_token": "bogus"})
    assert response.status_code == 400


def test_admin_can_add_and_delete_user(client):
    login(client)
    token = csrf_token(client, "/users")
    response = client.post(
        "/users",
        data={
            "username": "new.person",
            "display_name": "New Person",
            "role": "user",
            "password": "long-enough-password",
            "csrf_token": token,
        },
    )
    assert response.status_code == 302
    page = client.get("/users").get_data(as_text=True)
    assert "new.person" in page

    # Find the new user's delete form and submit it.
    import re

    match = re.search(r'action="/users/([0-9]+)/delete"', page)
    assert match
    # The last delete form belongs to the newest user in sort order;
    # delete every non-self user is overkill, so resolve by checking
    # the row order instead: usernames sort admin, alex, demo,
    # new.person, sam -- delete forms appear in that order minus self.
    ids = re.findall(r'action="/users/([0-9]+)/delete"', page)
    token = csrf_token(client, "/users")
    response = client.post(
        f"/users/{ids[2]}/delete", data={"csrf_token": token}
    )
    assert response.status_code == 302
    assert "new.person" not in client.get("/users").get_data(as_text=True)
