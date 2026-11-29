from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TransactionCreate(BaseModel):
    category_id: int = Field(gt=0)
    account_id: int = Field(gt=0)

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    description: str | None = Field(
        default=None,
        max_length=500
    )

    transaction_date: date

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        if value is not None:
            value = value.strip()
            if not value:
                return None
        return value


class TransactionResponse(BaseModel):
    transaction_id: int
    category_id: int
    account_id: int
    amount: Decimal
    description: str | None
    transaction_date: date
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
