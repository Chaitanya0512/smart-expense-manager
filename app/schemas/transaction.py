from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic import model_validator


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


class TransactionUpdate(BaseModel):
    category_id: int | None = Field(default=None, gt=0)
    account_id: int | None = Field(default=None, gt=0)
    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2
    )
    description: str | None = Field(default=None, max_length=500)
    transaction_date: date | None = None

    @field_validator("description")
    @classmethod
    def validate_description(cls, value):
        if value is not None:
            value = value.strip()
            if not value:
                return None
        return value

    @model_validator(mode="after")
    def validate_at_least_one_field(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        return self

    @model_validator(mode="after")
    def validate_non_nullable_fields(self):
        for field in (
            "category_id",
            "account_id",
            "amount",
            "transaction_date"
        ):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self
