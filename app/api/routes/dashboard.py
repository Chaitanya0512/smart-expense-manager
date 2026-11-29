from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.transaction import Transaction
from app.models.category import Category
from app.models.account import Account
from app.models.user import User
from app.schemas.dashboard import DashboardSummaryResponse

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get(
    "/summary",
    response_model=DashboardSummaryResponse
)
def get_dashboard_summary(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Start date cannot be after end date"
        )

    zero = Decimal("0.00")

    # Calculate income and expenses for the selected period.
    totals_query = (
        select(
            Category.type,
            func.coalesce(func.sum(Transaction.amount), 0)
        )
        .select_from(Transaction)
        .join(
            Category,
            and_(
                Transaction.user_id == Category.user_id,
                Transaction.category_id == Category.category_id
            )
        )
        .where(Transaction.user_id == current_user.user_id)
    )

    if start_date is not None:
        totals_query = totals_query.where(
            Transaction.transaction_date >= start_date
        )

    if end_date is not None:
        totals_query = totals_query.where(
            Transaction.transaction_date <= end_date
        )

    totals_query = totals_query.group_by(Category.type)

    totals = db.execute(totals_query).all()

    total_income = zero
    total_expenses = zero

    for category_type, amount in totals:
        if category_type == "income":
            total_income = amount
        elif category_type == "expense":
            total_expenses = amount

    net_savings = total_income - total_expenses

    # Retrieve accounts belonging to the current user.
    accounts = db.execute(
        select(Account)
        .where(Account.user_id == current_user.user_id)
        .order_by(Account.account_id)
    ).scalars().all()

    # Calculate all-time income and expenses for each account.
    account_totals_query = (
        select(
            Transaction.account_id,
            Category.type,
            func.coalesce(func.sum(Transaction.amount), 0)
        )
        .select_from(Transaction)
        .join(
            Category,
            and_(
                Transaction.user_id == Category.user_id,
                Transaction.category_id == Category.category_id
            )
        )
        .where(Transaction.user_id == current_user.user_id)
        .group_by(Transaction.account_id, Category.type)
    )

    account_totals = db.execute(account_totals_query).all()

    balance_lookup = {}

    for account_id, category_type, amount in account_totals:
        balance_lookup[(account_id, category_type)] = amount

    account_balances = []

    for account in accounts:
        initial_balance = account.initial_balance or zero

        account_income = balance_lookup.get(
            (account.account_id, "income"), zero
        )

        account_expenses = balance_lookup.get(
            (account.account_id, "expense"), zero
        )

        current_balance = (
            initial_balance + account_income - account_expenses
        )

        account_balances.append({
            "account_id": account.account_id,
            "account_name": account.account_name,
            "initial_balance": initial_balance,
            "current_balance": current_balance
        })

    total_balance = sum(
        (account["current_balance"] for account in account_balances),
        zero
    )

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "net_savings": net_savings,
        "total_balance": total_balance,
        "start_date": start_date,
        "end_date": end_date,
        "accounts": account_balances
    }
