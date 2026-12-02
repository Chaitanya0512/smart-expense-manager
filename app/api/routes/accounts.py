from fastapi import APIRouter, Depends, HTTPException, Path,  status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.account import Account
from app.models.user import User
from app.schemas.account import AccountCreate, AccountResponse, AccountUpdate

router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"]
)


@router.post(
    "/",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED
)
def create_account(
    account_data: AccountCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing_account = db.execute(
        select(Account).where(
            Account.user_id == current_user.user_id,
            Account.account_name == account_data.account_name
        )
    ).scalar_one_or_none()

    if existing_account:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Account name already exists"
        )

    new_account = Account(
        user_id=current_user.user_id,
        account_name=account_data.account_name,
        initial_balance=account_data.initial_balance
    )

    try:
        db.add(new_account)
        db.commit()
        db.refresh(new_account)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Account name already exists"
        )
    except Exception:
        db.rollback()
        raise

    return new_account


@router.get("/", response_model=list[AccountResponse])
def get_accounts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    accounts = db.execute(
        select(Account)
        .where(Account.user_id == current_user.user_id)
        .order_by(Account.account_id)
    ).scalars().all()

    return accounts
@router.get("/{account_id}", response_model=AccountResponse)
def get_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    account = db.execute(
        select(Account).where(
            Account.account_id == account_id,
            Account.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    return account
@router.patch("/{account_id}", response_model=AccountResponse)
def update_account(
    account_data: AccountUpdate,
    account_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    account = db.execute(
        select(Account).where(
            Account.account_id == account_id,
            Account.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    updates = account_data.model_dump(exclude_unset=True)

    if "account_name" in updates:
        existing_account = db.execute(
            select(Account).where(
                Account.user_id == current_user.user_id,
                Account.account_name == updates["account_name"],
                Account.account_id != account_id
            )
        ).scalar_one_or_none()

        if existing_account:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Account name already exists"
            )

    for field, value in updates.items():
        setattr(account, field, value)

    try:
        db.commit()
        db.refresh(account)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Account update conflicts with existing data"
        )
    except Exception:
        db.rollback()
        raise

    return account
@router.delete(
    "/{account_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_account(
    account_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    account = db.execute(
        select(Account).where(
            Account.account_id == account_id,
            Account.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found"
        )

    try:
        db.delete(account)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete account because transactions are linked to it"
        )

    except Exception:
        db.rollback()
        raise

    return None
