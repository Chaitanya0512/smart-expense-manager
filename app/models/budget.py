from sqlalchemy import (
    Column,
    Integer,
    Numeric,
    Date,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func,
    ForeignKeyConstraint,
)
from app.core.database import Base


class Budget(Base):
    __tablename__ = "budgets"

    budget_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    category_id = Column(Integer, nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    budget_month = Column(Date, nullable=False)
    created_at = Column(DateTime, server_default=func.current_timestamp())

    __table_args__ = (
        ForeignKeyConstraint(
            ["user_id", "category_id"],
            ["categories.user_id", "categories.category_id"],
            name="fk_budget_category",
        ),
        UniqueConstraint(
            "user_id",
            "category_id",
            "budget_month",
            name="unique_user_category_month",
        ),
        CheckConstraint("amount > 0", name="budgets_amount_check"),
        CheckConstraint("EXTRACT(DAY FROM budget_month) = 1", name="budget_month_first_day_check"),
    )
