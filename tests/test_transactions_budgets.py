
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

# ---------------- BUDGET ALERT TESTS ----------------

def test_budget_alert_thresholds(client):
    test_cases = [
        ("alert50@example.com", "AlertUser50", "500", "within_budget", 50.00),
        ("alert85@example.com", "AlertUser85", "850", "warning", 85.00),
        ("alert105@example.com", "AlertUser105", "1050", "exceeded", 105.00),
    ]

    for email, username, expense, expected_status, expected_percentage in test_cases:
        token = create_user_and_get_token(client, email, username)
        headers = {"Authorization": f"Bearer {token}"}

        account_id, category_id = create_account_and_category(client, token)

        budget = client.post(
            "/budgets/",
            json={
                "category_id": category_id,
                "amount": "1000",
                "budget_month": "2026-11-01"
            },
            headers=headers
        )

        transaction = client.post(
            "/transactions/",
            json={
                "account_id": account_id,
                "category_id": category_id,
                "amount": expense,
                "description": "Budget alert test",
                "transaction_date": "2026-11-15"
            },
            headers=headers
        )

        assert budget.status_code == 201
        assert transaction.status_code == 201

        response = client.get(
            "/budgets/?budget_month=2026-11-01",
            headers=headers
        )

        assert response.status_code == 200

        summary = response.json()[0]

        assert summary["status"] == expected_status
        assert float(summary["percentage_used"]) == expected_percentage

# ---------------- TRANSACTION UPDATE TESTS ----------------

def create_test_transaction(client, token):
    account_id, category_id = create_account_and_category(client, token)

    response = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "1500.00",
            "description": "Original transaction",
            "transaction_date": "2026-11-15"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 201
    return response.json()


def test_update_transaction(client):
    token = create_user_and_get_token(
        client, "update1@example.com", "UpdateUser"
    )
    transaction = create_test_transaction(client, token)

    response = client.patch(
        f"/transactions/{transaction['transaction_id']}",
        json={
            "amount": "2500.00",
            "description": "Updated transaction"
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert float(response.json()["amount"]) == 2500.00
    assert response.json()["description"] == "Updated transaction"


def test_partial_update_transaction(client):
    token = create_user_and_get_token(
        client, "partial1@example.com", "PartialUpdateUser"
    )
    transaction = create_test_transaction(client, token)

    response = client.patch(
        f"/transactions/{transaction['transaction_id']}",
        json={"amount": "3000.00"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert float(response.json()["amount"]) == 3000.00
    assert response.json()["description"] == "Original transaction"


def test_update_rejects_empty_request(client):
    token = create_user_and_get_token(
        client, "empty1@example.com", "EmptyUpdateUser"
    )
    transaction = create_test_transaction(client, token)

    response = client.patch(
        f"/transactions/{transaction['transaction_id']}",
        json={},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 422


def test_update_rejects_another_users_transaction(client):
    token1 = create_user_and_get_token(
        client, "updateowner@example.com", "UpdateOwner"
    )
    token2 = create_user_and_get_token(
        client, "updatevisitor@example.com", "UpdateVisitor"
    )

    transaction = create_test_transaction(client, token1)

    response = client.patch(
        f"/transactions/{transaction['transaction_id']}",
        json={"amount": "5000.00"},
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 404


def test_update_rejects_another_users_account(client):
    token1 = create_user_and_get_token(
        client, "accountowner@example.com", "AccountOwner"
    )
    token2 = create_user_and_get_token(
        client, "accountvisitor@example.com", "AccountVisitor"
    )

    transaction = create_test_transaction(client, token1)
    foreign_account_id, _ = create_account_and_category(client, token2)

    response = client.patch(
        f"/transactions/{transaction['transaction_id']}",
        json={"account_id": foreign_account_id},
        headers={"Authorization": f"Bearer {token1}"}
    )

    assert response.status_code == 404


def test_update_rejects_another_users_category(client):
    token1 = create_user_and_get_token(
        client, "categoryowner@example.com", "CategoryOwner"
    )
    token2 = create_user_and_get_token(
        client, "categoryvisitor@example.com", "CategoryVisitor"
    )

    transaction = create_test_transaction(client, token1)
    _, foreign_category_id = create_account_and_category(client, token2)

    response = client.patch(
        f"/transactions/{transaction['transaction_id']}",
        json={"category_id": foreign_category_id},
        headers={"Authorization": f"Bearer {token1}"}
    )

    assert response.status_code == 404


# ---------------- TRANSACTION DELETE TESTS ----------------

def test_delete_transaction(client):
    token = create_user_and_get_token(
        client, "delete1@example.com", "DeleteUser"
    )
    transaction = create_test_transaction(client, token)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.delete(
        f"/transactions/{transaction['transaction_id']}",
        headers=headers
    )

    assert response.status_code == 204

    get_response = client.get(
        "/transactions/",
        headers=headers
    )

    assert get_response.status_code == 200
    assert all(
        item["transaction_id"] != transaction["transaction_id"]
        for item in get_response.json()
    )


def test_delete_rejects_another_users_transaction(client):
    token1 = create_user_and_get_token(
        client, "deleteowner@example.com", "DeleteOwner"
    )
    token2 = create_user_and_get_token(
        client, "deletevisitor@example.com", "DeleteVisitor"
    )

    transaction = create_test_transaction(client, token1)

    response = client.delete(
        f"/transactions/{transaction['transaction_id']}",
        headers={"Authorization": f"Bearer {token2}"}
    )

    assert response.status_code == 404

def test_update_budget(client):
    token = create_user_and_get_token(
        client, "budgetupdate@example.com", "BudgetUpdateUser"
    )
    headers = {"Authorization": f"Bearer {token}"}
    _, category_id = create_account_and_category(client, token)

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000.00",
            "budget_month": "2026-12-01",
        },
        headers=headers,
    ).json()

    response = client.patch(
        f"/budgets/{budget['budget_id']}",
        json={"amount": "7500.00"},
        headers=headers,
    )

    assert response.status_code == 200
    assert float(response.json()["amount"]) == 7500.00


def test_update_budget_rejects_invalid_amount(client):
    token = create_user_and_get_token(
        client, "budgetinvalid@example.com", "BudgetInvalidUser"
    )
    headers = {"Authorization": f"Bearer {token}"}
    _, category_id = create_account_and_category(client, token)

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000.00",
            "budget_month": "2026-12-01",
        },
        headers=headers,
    ).json()

    response = client.patch(
        f"/budgets/{budget['budget_id']}",
        json={"amount": "-100"},
        headers=headers,
    )

    assert response.status_code == 422


def test_user_cannot_update_another_users_budget(client):
    token1 = create_user_and_get_token(
        client, "budgetowner@example.com", "BudgetOwnerUser"
    )
    token2 = create_user_and_get_token(
        client, "budgetother@example.com", "BudgetOtherUser"
    )

    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}

    _, category_id = create_account_and_category(client, token1)

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000.00",
            "budget_month": "2026-12-01",
        },
        headers=headers1,
    ).json()

    response = client.patch(
        f"/budgets/{budget['budget_id']}",
        json={"amount": "9000.00"},
        headers=headers2,
    )

    assert response.status_code == 404


def test_delete_budget(client):
    token = create_user_and_get_token(
        client, "budgetdelete@example.com", "BudgetDeleteUser"
    )
    headers = {"Authorization": f"Bearer {token}"}
    _, category_id = create_account_and_category(client, token)

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000.00",
            "budget_month": "2026-12-01",
        },
        headers=headers,
    ).json()

    response = client.delete(
        f"/budgets/{budget['budget_id']}",
        headers=headers,
    )

    assert response.status_code == 204

    get_response = client.get("/budgets/", headers=headers)
    assert get_response.status_code == 200
    assert get_response.json() == []


def test_user_cannot_delete_another_users_budget(client):
    token1 = create_user_and_get_token(
        client, "budgetdeleteowner@example.com", "BudgetDeleteOwner"
    )
    token2 = create_user_and_get_token(
        client, "budgetdeleteother@example.com", "BudgetDeleteOther"
    )

    headers1 = {"Authorization": f"Bearer {token1}"}
    headers2 = {"Authorization": f"Bearer {token2}"}

    _, category_id = create_account_and_category(client, token1)

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000.00",
            "budget_month": "2026-12-01",
        },
        headers=headers1,
    ).json()

    response = client.delete(
        f"/budgets/{budget['budget_id']}",
        headers=headers2,
    )

    assert response.status_code == 404
def test_category_type_change_rejected_with_transactions(client):
    token = create_user_and_get_token(
        client, "categorytransaction@example.com", "CategoryTransactionUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    account_id, category_id = create_account_and_category(client, token)

    transaction = client.post(
        "/transactions/",
        json={
            "account_id": account_id,
            "category_id": category_id,
            "amount": "1500.00",
            "description": "Food expense",
            "transaction_date": "2026-11-15"
        },
        headers=headers
    )

    assert transaction.status_code == 201

    response = client.patch(
        f"/categories/{category_id}",
        json={"type": "income"},
        headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Cannot change category type because transactions "
        "or budgets are linked to it"
    )

def test_category_type_change_rejected_with_budgets(client):
    token = create_user_and_get_token(
        client, "categorybudget@example.com", "CategoryBudgetUser"
    )

    headers = {"Authorization": f"Bearer {token}"}
    _, category_id = create_account_and_category(client, token)

    budget = client.post(
        "/budgets/",
        json={
            "category_id": category_id,
            "amount": "5000.00",
            "budget_month": "2026-11-01"
        },
        headers=headers
    )

    assert budget.status_code == 201

    response = client.patch(
        f"/categories/{category_id}",
        json={"type": "income"},
        headers=headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Cannot change category type because transactions "
        "or budgets are linked to it"
    )
