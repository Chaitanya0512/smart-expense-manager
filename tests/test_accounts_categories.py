
def create_user_and_get_token(client, email, username):
    client.post(
        "/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "TestPass123"
        }
    )

    response = client.post(
        "/auth/login",
        data={
            "username": email,
            "password": "TestPass123"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def test_create_account(client):
    token = create_user_and_get_token(
        client, "account1@example.com", "AccountUser"
    )

    response = client.post(
        "/accounts/",
        json={
            "account_name": "Savings Account",
            "initial_balance": "25000.00"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 201
    assert response.json()["account_name"] == "Savings Account"
    assert float(response.json()["initial_balance"]) == 25000.00


def test_duplicate_account(client):
    token = create_user_and_get_token(
        client, "account2@example.com", "DuplicateUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "account_name": "Savings",
        "initial_balance": "1000.00"
    }

    first = client.post("/accounts/", json=data, headers=headers)
    second = client.post("/accounts/", json=data, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 409


def test_negative_account_balance(client):
    token = create_user_and_get_token(
        client, "account3@example.com", "NegativeUser"
    )

    response = client.post(
        "/accounts/",
        json={
            "account_name": "Savings",
            "initial_balance": "-500"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 422


def test_account_user_isolation(client):
    token1 = create_user_and_get_token(
        client, "owner@example.com", "Owner"
    )

    token2 = create_user_and_get_token(
        client, "visitor@example.com", "Visitor"
    )

    account = client.post(
        "/accounts/",
        json={
            "account_name": "Private Account",
            "initial_balance": "5000"
        },
        headers={"Authorization": f"Bearer {token1}"}
    )

    account_id = account.json()["account_id"]

    response = client.get(
        f"/accounts/{account_id}",
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 404


def test_create_category(client):
    token = create_user_and_get_token(
        client, "category1@example.com", "CategoryUser"
    )

    response = client.post(
        "/categories/",
        json={
            "name": "Food",
            "type": "expense"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Food"
    assert response.json()["type"] == "expense"


def test_duplicate_category(client):
    token = create_user_and_get_token(
        client, "category2@example.com", "DuplicateCategory"
    )

    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "name": "Food",
        "type": "expense"
    }

    first = client.post("/categories/", json=data, headers=headers)
    second = client.post("/categories/", json=data, headers=headers)

    assert first.status_code == 201
    assert second.status_code == 409


def test_invalid_category_type(client):
    token = create_user_and_get_token(
        client, "category3@example.com", "InvalidCategory"
    )

    response = client.post(
        "/categories/",
        json={
            "name": "Shopping",
            "type": "invalid"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 422


def test_category_user_isolation(client):
    token1 = create_user_and_get_token(
        client, "categoryowner@example.com", "CategoryOwner"
    )

    token2 = create_user_and_get_token(
        client, "categoryvisitor@example.com", "CategoryVisitor"
    )

    client.post(
        "/categories/",
        json={
            "name": "Personal",
            "type": "expense"
        },
        headers={"Authorization": f"Bearer {token1}"}
    )

    response = client.get(
        "/categories/",
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 200
    assert response.json() == []
