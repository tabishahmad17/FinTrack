from decimal import Decimal
from pydantic import BaseModel, Field


class AmountInput(BaseModel):

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )


class ExpenseInput(AmountInput):

    date: str
    category: str
    description: str
    allow_duplicate: bool = False