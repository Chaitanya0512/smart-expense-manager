from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator
)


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
class AccountUpdate(BaseModel):
    account_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=50
    )

    initial_balance: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2
    )

    @field_validator("account_name")
    @classmethod
    def validate_account_name(cls, value):
        if value is not None:
            value = value.strip()

            if len(value) < 2:
                raise ValueError(
                    "Account name must contain at least 2 characters"
                )

        return value

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        for field in ("account_name", "initial_balance"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")

        return self
