from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict, field_validator


class BudgetCreate(BaseModel):
    category_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    budget_month: date

    @field_validator("budget_month")
    @classmethod
    def normalize_budget_month(cls, value):
        return value.replace(day=1)


class BudgetResponse(BaseModel):
    budget_id: int
    category_id: int
    amount: Decimal
    budget_month: date
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BudgetSummary(BaseModel):
    budget_id: int
    category_id: int
    category_name: str
    amount: Decimal
    spent: Decimal
    remaining: Decimal
    percentage_used: Decimal
    status: Literal["within_budget", "warning", "exceeded"]
    budget_month: date

class BudgetUpdate(BaseModel):
    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )
