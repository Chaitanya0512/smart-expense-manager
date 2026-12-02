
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

# ---------------- ACCOUNT CRUD TESTS ----------------

def test_get_account_by_id(client):
    token = create_user_and_get_token(
        client, "getaccount@example.com", "GetAccountUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/accounts/",
        json={
            "account_name": "My Savings",
            "initial_balance": "5000.00"
        },
        headers=headers
    )

    account_id = created.json()["account_id"]

    response = client.get(
        f"/accounts/{account_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["account_name"] == "My Savings"


def test_update_account(client):
    token = create_user_and_get_token(
        client, "updateaccount@example.com", "UpdateAccountUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/accounts/",
        json={
            "account_name": "Old Name",
            "initial_balance": "1000.00"
        },
        headers=headers
    )

    account_id = created.json()["account_id"]

    response = client.patch(
        f"/accounts/{account_id}",
        json={
            "account_name": "New Name",
            "initial_balance": "2500.00"
        },
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["account_name"] == "New Name"
    assert float(response.json()["initial_balance"]) == 2500.00


def test_update_account_rejects_empty_request(client):
    token = create_user_and_get_token(
        client, "emptyaccount@example.com", "EmptyAccountUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/accounts/",
        json={"account_name": "Savings"},
        headers=headers
    )

    account_id = created.json()["account_id"]

    response = client.patch(
        f"/accounts/{account_id}",
        json={},
        headers=headers
    )

    assert response.status_code == 422


def test_update_account_rejects_duplicate_name(client):
    token = create_user_and_get_token(
        client, "duplicateupdate@example.com", "DuplicateUpdateUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    first = client.post(
        "/accounts/",
        json={"account_name": "Savings"},
        headers=headers
    )

    second = client.post(
        "/accounts/",
        json={"account_name": "Current"},
        headers=headers
    )

    response = client.patch(
        f"/accounts/{second.json()['account_id']}",
        json={"account_name": "Savings"},
        headers=headers
    )

    assert first.status_code == 201
    assert response.status_code == 409


def test_update_account_rejects_another_users_account(client):
    token1 = create_user_and_get_token(
        client, "accountowner2@example.com", "AccountOwner2"
    )
    token2 = create_user_and_get_token(
        client, "accountvisitor2@example.com", "AccountVisitor2"
    )

    created = client.post(
        "/accounts/",
        json={"account_name": "Private Savings"},
        headers={"Authorization": f"Bearer {token1}"}
    )

    response = client.patch(
        f"/accounts/{created.json()['account_id']}",
        json={"account_name": "Hacked Name"},
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 404


def test_delete_account(client):
    token = create_user_and_get_token(
        client, "deleteaccount@example.com", "DeleteAccountUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/accounts/",
        json={"account_name": "Temporary Account"},
        headers=headers
    )

    account_id = created.json()["account_id"]

    response = client.delete(
        f"/accounts/{account_id}",
        headers=headers
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/accounts/{account_id}",
        headers=headers
    )

    assert get_response.status_code == 404


def test_delete_account_rejects_linked_transactions(client):
    token = create_user_and_get_token(
        client, "linkedaccount@example.com", "LinkedAccountUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    account = client.post(
        "/accounts/",
        json={"account_name": "Linked Savings"},
        headers=headers
    )

    category = client.post(
        "/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers
    )

    transaction = client.post(
        "/transactions/",
        json={
            "account_id": account.json()["account_id"],
            "category_id": category.json()["category_id"],
            "amount": "500.00",
            "description": "Test expense",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    assert transaction.status_code == 201

    response = client.delete(
        f"/accounts/{account.json()['account_id']}",
        headers=headers
    )

    assert response.status_code == 409

# ---------------- CATEGORY CRUD TESTS ----------------

def test_get_category_by_id(client):
    token = create_user_and_get_token(
        client, "getcategory@example.com", "GetCategoryUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/categories/",
        json={"name": "Transport", "type": "expense"},
        headers=headers
    )

    category_id = created.json()["category_id"]

    response = client.get(
        f"/categories/{category_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Transport"


def test_update_category(client):
    token = create_user_and_get_token(
        client, "updatecategory@example.com", "UpdateCategoryUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers
    )

    category_id = created.json()["category_id"]

    response = client.patch(
        f"/categories/{category_id}",
        json={"name": "Groceries"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Groceries"
    assert response.json()["type"] == "expense"


def test_update_category_type(client):
    token = create_user_and_get_token(
        client, "categorytype@example.com", "CategoryTypeUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/categories/",
        json={"name": "Other", "type": "expense"},
        headers=headers
    )

    response = client.patch(
        f"/categories/{created.json()['category_id']}",
        json={"type": "income"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["type"] == "income"


def test_update_category_rejects_empty_request(client):
    token = create_user_and_get_token(
        client, "emptycategory@example.com", "EmptyCategoryUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers
    )

    response = client.patch(
        f"/categories/{created.json()['category_id']}",
        json={},
        headers=headers
    )

    assert response.status_code == 422


def test_update_category_rejects_duplicate(client):
    token = create_user_and_get_token(
        client, "duplicatecategoryupdate@example.com",
        "DuplicateCategoryUpdate"
    )
    headers = {"Authorization": f"Bearer {token}"}

    first = client.post(
        "/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers
    )

    second = client.post(
        "/categories/",
        json={"name": "Travel", "type": "expense"},
        headers=headers
    )

    response = client.patch(
        f"/categories/{second.json()['category_id']}",
        json={"name": "Food"},
        headers=headers
    )

    assert first.status_code == 201
    assert response.status_code == 409


def test_update_category_rejects_another_users_category(client):
    token1 = create_user_and_get_token(
        client, "categoryowner3@example.com", "CategoryOwner3"
    )
    token2 = create_user_and_get_token(
        client, "categoryvisitor3@example.com", "CategoryVisitor3"
    )

    created = client.post(
        "/categories/",
        json={"name": "Private", "type": "expense"},
        headers={"Authorization": f"Bearer {token1}"}
    )

    response = client.patch(
        f"/categories/{created.json()['category_id']}",
        json={"name": "Hacked"},
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 404


def test_delete_category(client):
    token = create_user_and_get_token(
        client, "deletecategory@example.com", "DeleteCategoryUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post(
        "/categories/",
        json={"name": "Temporary", "type": "expense"},
        headers=headers
    )

    category_id = created.json()["category_id"]

    response = client.delete(
        f"/categories/{category_id}",
        headers=headers
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/categories/{category_id}",
        headers=headers
    )

    assert get_response.status_code == 404


def test_delete_category_rejects_linked_transaction(client):
    token = create_user_and_get_token(
        client, "linkedcategory@example.com", "LinkedCategoryUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    account = client.post(
        "/accounts/",
        json={"account_name": "Savings"},
        headers=headers
    )

    category = client.post(
        "/categories/",
        json={"name": "Food", "type": "expense"},
        headers=headers
    )

    transaction = client.post(
        "/transactions/",
        json={
            "account_id": account.json()["account_id"],
            "category_id": category.json()["category_id"],
            "amount": "500.00",
            "description": "Test expense",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    assert transaction.status_code == 201

    response = client.delete(
        f"/categories/{category.json()['category_id']}",
        headers=headers
    )

    assert response.status_code == 409


def test_delete_category_rejects_linked_budget(client):
    token = create_user_and_get_token(
        client, "linkedbudgetcategory@example.com",
        "LinkedBudgetCategoryUser"
    )
    headers = {"Authorization": f"Bearer {token}"}

    category = client.post(
        "/categories/",
        json={"name": "Shopping", "type": "expense"},
        headers=headers
    )

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category.json()["category_id"],
            "amount": "5000.00",
            "budget_month": "2026-12-01"
        },
        headers=headers
    )

    assert budget.status_code == 201

    response = client.delete(
        f"/categories/{category.json()['category_id']}",
        headers=headers
    )

    assert response.status_code == 409
