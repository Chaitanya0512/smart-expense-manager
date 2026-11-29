
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AccountCreate(BaseModel):
    account_name: str = Field(
        min_length=2,
        max_length=50
    )

    initial_balance: Decimal = Field(
        default=Decimal("0.00"),
        ge=0,
        max_digits=12,
        decimal_places=2
    )

    @field_validator("account_name")
    @classmethod
    def validate_account_name(cls, value):
        value = value.strip()

        if len(value) < 2:
            raise ValueError(
                "Account name must contain at least 2 characters"
            )

        return value


class AccountResponse(BaseModel):
    account_id: int
    account_name: str
    initial_balance: Decimal
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
