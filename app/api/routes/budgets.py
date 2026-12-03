from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.budget import Budget
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.budget import (
    BudgetCreate,
    BudgetResponse,
    BudgetSummary,
    BudgetUpdate,
)


router = APIRouter(prefix="/budgets", tags=["Budgets"])


def get_next_month(month: date) -> date:
    if month.month == 12:
        return date(month.year + 1, 1, 1)
    return date(month.year, month.month + 1, 1)


@router.post("/", response_model=BudgetResponse, status_code=201)
def create_budget(
    budget_data: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Verify that the category belongs to the logged-in user.
    category = db.scalar(
        select(Category).where(
            Category.category_id == budget_data.category_id,
            Category.user_id == current_user.user_id,
        )
    )

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found",
        )

    # Budgets are allowed only for expense categories.
    if category.type != "expense":
        raise HTTPException(
            status_code=400,
            detail="Budgets can only be created for expense categories",
        )

    # Store the first day of the selected month.
    budget_month = budget_data.budget_month.replace(day=1)

    existing_budget = db.scalar(
        select(Budget).where(
            Budget.user_id == current_user.user_id,
            Budget.category_id == budget_data.category_id,
            Budget.budget_month == budget_month,
        )
    )

    if existing_budget:
        raise HTTPException(
            status_code=409,
            detail="A budget already exists for this category and month",
        )

    new_budget = Budget(
        user_id=current_user.user_id,
        category_id=budget_data.category_id,
        amount=budget_data.amount,
        budget_month=budget_month,
    )


    try:
        db.add(new_budget)
        db.commit()
        db.refresh(new_budget)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A budget already exists for this category and month",
        )
    except Exception:
        db.rollback()
        raise

    return new_budget


@router.get("/", response_model=list[BudgetSummary])
def get_budgets(
    budget_month: date | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Budget, Category.name)
        .join(
            Category,
            (Budget.user_id == Category.user_id)
            & (Budget.category_id == Category.category_id),
        )
        .where(Budget.user_id == current_user.user_id)
        .order_by(Budget.budget_month.desc(), Category.name)
    )

    if budget_month:
        selected_month = budget_month.replace(day=1)
        query = query.where(Budget.budget_month == selected_month)

    results = db.execute(query).all()

    summaries = []

    for budget, category_name in results:
        next_month = get_next_month(budget.budget_month)

        spent = db.scalar(
            select(func.coalesce(func.sum(Transaction.amount), 0))
            .join(
                Category,
                (Transaction.user_id == Category.user_id)
                & (Transaction.category_id == Category.category_id),
            )
            .where(
                Transaction.user_id == current_user.user_id,
                Transaction.category_id == budget.category_id,
                Category.type == "expense",
                Transaction.transaction_date >= budget.budget_month,
                Transaction.transaction_date < next_month,
            )
        )

        spent = Decimal(str(spent))
        remaining = budget.amount - spent
        percentage_used = (spent / budget.amount) * Decimal("100")

        if percentage_used >= Decimal("100"):
            status = "exceeded"
        elif percentage_used >= Decimal("80"):
            status = "warning"
        else:
            status = "within_budget"

        summaries.append(
            BudgetSummary(
                budget_id=budget.budget_id,
                category_id=budget.category_id,
                category_name=category_name,
                amount=budget.amount,
                spent=spent,
                remaining=remaining,
                percentage_used=percentage_used.quantize(Decimal("0.01")),
                status=status,
                budget_month=budget.budget_month,
            )
        )

    return summaries

@router.patch("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    budget_data: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    budget = db.scalar(
        select(Budget).where(
            Budget.budget_id == budget_id,
            Budget.user_id == current_user.user_id,
        )
    )

    if not budget:
        raise HTTPException(
            status_code=404,
            detail="Budget not found",
        )

    budget.amount = budget_data.amount

    try:
        db.commit()
        db.refresh(budget)
    except Exception:
        db.rollback()
        raise

    return budget


@router.delete("/{budget_id}", status_code=204)
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    budget = db.scalar(
        select(Budget).where(
            Budget.budget_id == budget_id,
            Budget.user_id == current_user.user_id,
        )
    )

    if not budget:
        raise HTTPException(
            status_code=404,
            detail="Budget not found",
        )

    db.delete(budget)
    db.commit()

    return None
