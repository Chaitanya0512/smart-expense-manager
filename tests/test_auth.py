
def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "TestUser",
            "email": "testuser@example.com",
            "password": "TestPass123"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["username"] == "TestUser"
    assert data["email"] == "testuser@example.com"
    assert "password_hash" not in data


def test_register_duplicate_email(client):
    user_data = {
        "username": "TestUser",
        "email": "duplicate@example.com",
        "password": "TestPass123"
    }

    first_response = client.post("/auth/register", json=user_data)
    second_response = client.post("/auth/register", json=user_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_success(client):
    client.post(
        "/auth/register",
        json={
            "username": "LoginUser",
            "email": "login@example.com",
            "password": "LoginPass123"
        }
    )

    response = client.post(
        "/auth/login",
        data={
            "username": "login@example.com",
            "password": "LoginPass123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client):
    client.post(
        "/auth/register",
        json={
            "username": "WrongPassUser",
            "email": "wrongpass@example.com",
            "password": "CorrectPass123"
        }
    )

    response = client.post(
        "/auth/login",
        data={
            "username": "wrongpass@example.com",
            "password": "WrongPass123"
        }
    )

    assert response.status_code == 401


def test_get_current_user(client):
    client.post(
        "/auth/register",
        json={
            "username": "ProfileUser",
            "email": "profile@example.com",
            "password": "ProfilePass123"
        }
    )

    login_response = client.post(
        "/auth/login",
        data={
            "username": "profile@example.com",
            "password": "ProfilePass123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["email"] == "profile@example.com"
    assert response.json()["username"] == "ProfileUser"
