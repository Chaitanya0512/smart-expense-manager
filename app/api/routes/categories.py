from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import get_db, get_current_user
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.budget import Budget
from app.models.user import User
from app.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate
)

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED
)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing_category = db.execute(
        select(Category).where(
            Category.user_id == current_user.user_id,
            Category.name == category_data.name,
            Category.type == category_data.type
        )
    ).scalar_one_or_none()

    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists"
        )

    new_category = Category(
        user_id=current_user.user_id,
        name=category_data.name,
        type=category_data.type
    )

    try:
        db.add(new_category)
        db.commit()
        db.refresh(new_category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists"
        )

    except Exception:
        db.rollback()
        raise

    return new_category


@router.get("/", response_model=list[CategoryResponse])
def get_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    categories = db.execute(
        select(Category)
        .where(Category.user_id == current_user.user_id)
        .order_by(Category.category_id)
    ).scalars().all()

    return categories
@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    category = db.execute(
        select(Category).where(
            Category.category_id == category_id,
            Category.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    return category


@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_data: CategoryUpdate,
    category_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    category = db.execute(
        select(Category).where(
            Category.category_id == category_id,
            Category.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    updates = category_data.model_dump(exclude_unset=True)

    new_name = updates.get("name", category.name)
    new_type = updates.get("type", category.type)

    if new_type != category.type:
        existing_transaction = db.execute(
            select(Transaction.transaction_id).where(
                Transaction.category_id == category_id,
                Transaction.user_id == current_user.user_id
            ).limit(1)
        ).scalar_one_or_none()

        existing_budget = db.execute(
            select(Budget.budget_id).where(
                Budget.category_id == category_id,
                Budget.user_id == current_user.user_id
            ).limit(1)
        ).scalar_one_or_none()

        if existing_transaction or existing_budget:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    "Cannot change category type because transactions "
                    "or budgets are linked to it"
                )
            )

    existing_category = db.execute(
        select(Category).where(
            Category.user_id == current_user.user_id,
            Category.name == new_name,
            Category.type == new_type,
            Category.category_id != category_id
        )
    ).scalar_one_or_none()

    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category already exists"
        )

    for field, value in updates.items():
        setattr(category, field, value)

    try:
        db.commit()
        db.refresh(category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category update conflicts with existing data"
        )
    except Exception:
        db.rollback()
        raise

    return category
@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_category(
    category_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    category = db.execute(
        select(Category).where(
            Category.category_id == category_id,
            Category.user_id == current_user.user_id
        )
    ).scalar_one_or_none()

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    try:
        db.delete(category)
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete category because transactions or budgets are linked to it"
        )

    except Exception:
        db.rollback()
        raise

    return None
