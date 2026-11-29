from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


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
