from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.dependencies import get_db, get_current_user
from app.models.transaction import Transaction
from app.models.account import Account
from app.models.category import Category
from app.models.user import User
from app.schemas.transaction import (
    TransactionCreate,
    TransactionUpdate,
    TransactionResponse
)

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED
)
def create_transaction(
    transaction_data: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Verify that the account belongs to the logged-in user
    account = db.execute(
        select(Account).where(
            Account.account_id == transaction_data.account_id,
            Account.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    # Verify that the category belongs to the logged-in user
    category = db.execute(
        select(Category).where(
            Category.category_id == transaction_data.category_id,
            Category.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    # Create the transaction
    new_transaction = Transaction(
        user_id=current_user.user_id,
        account_id=transaction_data.account_id,
        category_id=transaction_data.category_id,
        amount=transaction_data.amount,
        description=transaction_data.description,
        transaction_date=transaction_data.transaction_date
    )

    try:
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid transaction data or database constraint violation"
        )

    except Exception:
        db.rollback()
        raise

    return new_transaction


@router.get(
    "/",
    response_model=list[TransactionResponse]
)
def get_transactions(
    category_id: int | None = Query(default=None, gt=0),
    account_id: int | None = Query(default=None, gt=0),
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Start date cannot be after end date"
        )

    statement = select(Transaction).where(
        Transaction.user_id == current_user.user_id
    )

    if category_id is not None:
        statement = statement.where(
            Transaction.category_id == category_id
        )

    if account_id is not None:
        statement = statement.where(
            Transaction.account_id == account_id
        )

    if start_date is not None:
        statement = statement.where(
            Transaction.transaction_date >= start_date
        )

    if end_date is not None:
        statement = statement.where(
            Transaction.transaction_date <= end_date
        )

    statement = statement.order_by(
        Transaction.transaction_date.desc(),
        Transaction.transaction_id.desc()
    )

    transactions = db.execute(statement).scalars().all()

    return transactions

@router.patch(
    "/{transaction_id}",
    response_model=TransactionResponse
)
def update_transaction(
    transaction_data: TransactionUpdate,
    transaction_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    transaction = db.execute(
        select(Transaction).where(
            Transaction.transaction_id == transaction_id,
            Transaction.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    updates = transaction_data.model_dump(exclude_unset=True)

    new_account_id = updates.get(
        "account_id", transaction.account_id
    )
    new_category_id = updates.get(
        "category_id", transaction.category_id
    )

    account = db.execute(
        select(Account).where(
            Account.account_id == new_account_id,
            Account.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    category = db.execute(
        select(Category).where(
            Category.category_id == new_category_id,
            Category.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    for field, value in updates.items():
        setattr(transaction, field, value)

    try:
        db.commit()
        db.refresh(transaction)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Invalid transaction data"
        )
    except Exception:
        db.rollback()
        raise

    return transaction

@router.delete(
    "/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_transaction(
    transaction_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    transaction = db.execute(
        select(Transaction).where(
            Transaction.transaction_id == transaction_id,
            Transaction.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if transaction is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    try:
        db.delete(transaction)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return None
