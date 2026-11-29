from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    Numeric,
    Text,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    CheckConstraint,
    text
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    category_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    account_id: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    transaction_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["user_id", "category_id"],
            ["categories.user_id", "categories.category_id"],
            name="fk_transaction_category"
        ),

        ForeignKeyConstraint(
            ["user_id", "account_id"],
            ["accounts.user_id", "accounts.account_id"],
            name="fk_transaction_account"
        ),

        CheckConstraint(
            "amount > 0",
            name="transactions_amount_check"
        ),
    )
