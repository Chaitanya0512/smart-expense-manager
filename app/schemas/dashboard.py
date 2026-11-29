from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class AccountBalance(BaseModel):
    account_id: int
    account_name: str
    initial_balance: Decimal
    current_balance: Decimal

    model_config = ConfigDict(from_attributes=True)


class DashboardSummaryResponse(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    net_savings: Decimal
    total_balance: Decimal
    start_date: date | None
    end_date: date | None
    accounts: list[AccountBalance]
