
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


def create_account_and_category(client, token):
    headers = {"Authorization": f"Bearer {token}"}

    account = client.post(
        "/accounts/",
        json={
            "account_name": "Test Savings",
            "initial_balance": "10000.00"
        },
        headers=headers
    )

    category = client.post(
        "/categories/",
        json={
            "name": "Food",
            "type": "expense"
        },
        headers=headers
    )

    assert account.status_code == 201
    assert category.status_code == 201

    return account.json()["account_id"], category.json()["category_id"]


def test_create_transaction(client):
    token = create_user_and_get_token(
        client, "transaction1@example.com", "TransactionUser"
    )

    account_id, category_id = create_account_and_category(client, token)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "1500.00",
            "description": "Grocery Shopping",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert float(response.json()["amount"]) == 1500.00
    assert response.json()["description"] == "Grocery Shopping"


def test_transaction_rejects_negative_amount(client):
    token = create_user_and_get_token(
        client, "transaction2@example.com", "NegativeTransaction"
    )

    account_id, category_id = create_account_and_category(client, token)

    response = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "-500",
            "description": "Invalid expense",
            "transaction_date": "2026-11-15"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 422


def test_transaction_rejects_another_users_account(client):
    token1 = create_user_and_get_token(
        client, "transactionowner@example.com", "TransactionOwner"
    )

    token2 = create_user_and_get_token(
        client, "transactionvisitor@example.com", "TransactionVisitor"
    )

    account_id, category_id = create_account_and_category(client, token1)

    response = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "500",
            "description": "Unauthorized transaction",
            "transaction_date": "2026-11-15"
        },
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 404


def test_list_transactions(client):
    token = create_user_and_get_token(
        client, "transactionlist@example.com", "TransactionListUser"
    )

    account_id, category_id = create_account_and_category(client, token)
    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "1200",
            "description": "First expense",
            "transaction_date": "2026-11-10"
        },
        headers=headers
    )

    client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "800",
            "description": "Second expense",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    response = client.get("/transactions/", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["description"] == "Second expense"


def test_create_budget(client):
    token = create_user_and_get_token(
        client, "budget1@example.com", "BudgetUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    account_id, category_id = create_account_and_category(client, token)

    response = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000",
            "budget_month": "2026-11-20"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert response.json()["budget_month"] == "2026-11-01"


def test_budget_rejects_income_category(client):
    token = create_user_and_get_token(
        client, "budget2@example.com", "IncomeBudgetUser"
    )

    headers = {"Authorization": f"Bearer {token}"}

    category = client.post(
        "/categories/",
        json={
            "name": "Salary",
            "type": "income"
        },
        headers=headers
    )

    response = client.post(
        "/budgets/",
        json={
            "category_id": category.json()["category_id"],
            "amount": "10000",
            "budget_month": "2026-11-01"
        },
        headers=headers
    )

    assert response.status_code == 400


def test_duplicate_budget(client):
    token = create_user_and_get_token(
        client, "budget3@example.com", "DuplicateBudgetUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    account_id, category_id = create_account_and_category(client, token)

    data = {
        "category_id": category_id,
        "amount": "5000",
        "budget_month": "2026-11-01"
    }

    first = client.post("/budgets/", json=data, headers=headers)
    second = client.post(
        "/budgets/",
        json={
            **data,
            "budget_month": "2026-11-20"
        },
        headers=headers
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_budget_summary_calculation(client):
    token = create_user_and_get_token(
        client, "budgetsummary@example.com", "BudgetSummaryUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    account_id, category_id = create_account_and_category(client, token)

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000",
            "budget_month": "2026-11-01"
        },
        headers=headers
    )

    transaction = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "1500",
            "description": "November groceries",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    assert budget.status_code == 201
    assert transaction.status_code == 201

    response = client.get(
        "/budgets/?budget_month=2026-11-25",
        headers=headers
    )

    assert response.status_code == 200

    summary = response.json()[0]

    assert float(summary["amount"]) == 5000.00
    assert float(summary["spent"]) == 1500.00
    assert float(summary["remaining"]) == 3500.00
    assert float(summary["percentage_used"]) == 30.00
    assert summary["status"] == "within_budget"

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


def create_account_and_category(client, token):
    headers = {"Authorization": f"Bearer {token}"}

    account = client.post(
        "/accounts/",
        json={
            "account_name": "Test Savings",
            "initial_balance": "10000.00"
        },
        headers=headers
    )

    category = client.post(
        "/categories/",
        json={
            "name": "Food",
            "type": "expense"
        },
        headers=headers
    )

    assert account.status_code == 201
    assert category.status_code == 201

    return account.json()["account_id"], category.json()["category_id"]


def test_create_transaction(client):
    token = create_user_and_get_token(
        client, "transaction1@example.com", "TransactionUser"
    )

    account_id, category_id = create_account_and_category(client, token)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "1500.00",
            "description": "Grocery Shopping",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert float(response.json()["amount"]) == 1500.00
    assert response.json()["description"] == "Grocery Shopping"


def test_transaction_rejects_negative_amount(client):
    token = create_user_and_get_token(
        client, "transaction2@example.com", "NegativeTransaction"
    )

    account_id, category_id = create_account_and_category(client, token)

    response = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "-500",
            "description": "Invalid expense",
            "transaction_date": "2026-11-15"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 422


def test_transaction_rejects_another_users_account(client):
    token1 = create_user_and_get_token(
        client, "transactionowner@example.com", "TransactionOwner"
    )

    token2 = create_user_and_get_token(
        client, "transactionvisitor@example.com", "TransactionVisitor"
    )

    account_id, category_id = create_account_and_category(client, token1)

    response = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "500",
            "description": "Unauthorized transaction",
            "transaction_date": "2026-11-15"
        },
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 404


def test_list_transactions(client):
    token = create_user_and_get_token(
        client, "transactionlist@example.com", "TransactionListUser"
    )

    account_id, category_id = create_account_and_category(client, token)
    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "1200",
            "description": "First expense",
            "transaction_date": "2026-11-10"
        },
        headers=headers
    )

    client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "800",
            "description": "Second expense",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    response = client.get("/transactions/", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["description"] == "Second expense"


def test_create_budget(client):
    token = create_user_and_get_token(
        client, "budget1@example.com", "BudgetUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    account_id, category_id = create_account_and_category(client, token)

    response = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000",
            "budget_month": "2026-11-20"
        },
        headers=headers
    )

    assert response.status_code == 201
    assert response.json()["budget_month"] == "2026-11-01"


def test_budget_rejects_income_category(client):
    token = create_user_and_get_token(
        client, "budget2@example.com", "IncomeBudgetUser"
    )

    headers = {"Authorization": f"Bearer {token}"}

    category = client.post(
        "/categories/",
        json={
            "name": "Salary",
            "type": "income"
        },
        headers=headers
    )

    response = client.post(
        "/budgets/",
        json={
            "category_id": category.json()["category_id"],
            "amount": "10000",
            "budget_month": "2026-11-01"
        },
        headers=headers
    )

    assert response.status_code == 400


def test_duplicate_budget(client):
    token = create_user_and_get_token(
        client, "budget3@example.com", "DuplicateBudgetUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    account_id, category_id = create_account_and_category(client, token)

    data = {
        "category_id": category_id,
        "amount": "5000",
        "budget_month": "2026-11-01"
    }

    first = client.post("/budgets/", json=data, headers=headers)
    second = client.post(
        "/budgets/",
        json={
            **data,
            "budget_month": "2026-11-20"
        },
        headers=headers
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_budget_summary_calculation(client):
    token = create_user_and_get_token(
        client, "budgetsummary@example.com", "BudgetSummaryUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    account_id, category_id = create_account_and_category(client, token)

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000",
            "budget_month": "2026-11-01"
        },
        headers=headers
    )

    transaction = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "1500",
            "description": "November groceries",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    assert budget.status_code == 201
    assert transaction.status_code == 201

    response = client.get(
        "/budgets/?budget_month=2026-11-25",
        headers=headers
    )

    assert response.status_code == 200

    summary = response.json()[0]

    assert float(summary["amount"]) == 5000.00
    assert float(summary["spent"]) == 1500.00
    assert float(summary["remaining"]) == 3500.00
    assert float(summary["percentage_used"]) == 30.00
    assert summary["status"] == "within_budget"
