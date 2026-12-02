from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator
)


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    type: Literal["income", "expense"]


    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()

        if len(value) < 2:
            raise ValueError(
                "Category name must contain at least 2 characters"
            )

        return value


class CategoryResponse(BaseModel):
    category_id: int
    name: str
    type: Literal["income", "expense"]
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)

class CategoryUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=50
    )

    type: Literal["income", "expense"] | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if value is not None:
            value = value.strip()

            if len(value) < 2:
                raise ValueError(
                    "Category name must contain at least 2 characters"
                )

        return value

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        for field in ("name", "type"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")

        return self
