from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    text
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Account(Base):
    __tablename__ = "accounts"

    account_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    account_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    initial_balance: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        server_default=text("0"),
        nullable=True
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "account_name"
        ),
        UniqueConstraint(
            "user_id",
            "account_id",
            name="unique_user_account_id"
        ),
        CheckConstraint(
            "initial_balance >= 0",
            name="accounts_initial_balance_check"
        ),
    )
