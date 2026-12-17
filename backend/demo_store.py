"""Private-to-each-session, synthetic FinTrack demo data.

No database, filesystem or credentials are used. The normal MySQL application
and CLI remain available independently of the public portfolio demo.
"""
from calendar import monthrange
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from backend.analytics import (
    category_spending, expense_statistics, mom_growth, monthly_spending
)
from backend.models import Expense
from backend.utils import validate_amount


class DemoStore:
    MAX_EXPENSES = 500
    MAX_BUDGETS = 120

    def __init__(self, today=None):
        today = today or date.today()
        self._expenses = {}
        self._budgets = {}
        sample = (
            (1, "housing", "Monthly rent", "10500.00"),
            (3, "food", "Groceries", "2450.50"),
            (5, "transport", "Metro pass", "900.00"),
            (8, "utilities", "Electricity and internet", "1650.00"),
            (12, "food", "Dining out", "780.00"),
            (15, "shopping", "Household essentials", "1250.00"),
            (19, "education", "Learning materials", "650.00"),
            (23, "entertainment", "Movie and snacks", "420.00"),
        )
        factors = ("0.92", "1.04", "1.12", "1.00")
        current_month = today.year * 12 + today.month - 1
        for index, offset in enumerate((-3, -2, -1, 0)):
            year, month_index = divmod(current_month + offset, 12)
            month = month_index + 1
            last_day = monthrange(year, month)[1]
            if offset == 0:
                last_day = min(last_day, today.day)
            self._budgets[f"{year:04d}-{month:02d}"] = Decimal("22000.00")
            for day, category, description, amount in sample:
                # Keep the current month's sample dates no later than today.
                expense_date = date(year, month, min(day, last_day))
                value = (Decimal(amount) * Decimal(factors[index])).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
                expense = Expense(expense_date.strftime("%d-%m-%Y"),
                                  category, description, value)
                self._expenses[expense.id] = expense

    def load_expenses(self):
        return [Expense.from_dict(item.to_dict()) for item in self._expenses.values()]

    def insert_expense(self, expense):
        if len(self._expenses) >= self.MAX_EXPENSES:
            raise ValueError("The public demo supports up to 500 expenses. Reset sample data to continue.")
        if expense.id in self._expenses:
            raise ValueError("Expense ID already exists")
        self._expenses[expense.id] = Expense.from_dict(expense.to_dict())

    def update_expense(self, expense_id, new_amount):
        amount = validate_amount(new_amount)
        expense = self._expenses.get(expense_id)
        if expense is None or expense.amount == amount:
            return 0
        expense.amount = amount
        return 1

    def delete_expense(self, expense_id):
        return int(self._expenses.pop(expense_id, None) is not None)

    def load_budget(self):
        return dict(self._budgets)

    def save_budget(self, budgets):
        if len(budgets) > self.MAX_BUDGETS:
            raise ValueError("The public demo supports up to 120 monthly budgets.")
        self._budgets = {month: validate_amount(amount) for month, amount in budgets.items()}

    def expense_statistics(self):
        stats = expense_statistics(self.load_expenses())
        if stats is None:
            return {"total_spending": Decimal("0.00"), "total_transactions": 0,
                    "average_expense": None, "highest_expense": None,
                    "lowest_expense": None, "spending_range": None}
        return {"total_spending": stats["total"], "total_transactions": stats["count"],
                "average_expense": stats["average"], "highest_expense": stats["highest"].amount,
                "lowest_expense": stats["lowest"].amount, "spending_range": stats["spending_range"]}

    def median_expense(self):
        stats = expense_statistics(self.load_expenses())
        return stats["median"] if stats else None

    def category_spending(self):
        return dict(sorted(category_spending(self.load_expenses()).items(),
                           key=lambda item: item[1], reverse=True))

    def monthly_spending(self):
        return dict(sorted(monthly_spending(self.load_expenses()).items()))

    def mom_growth(self):
        results = []
        for item in mom_growth(self.load_expenses()):
            growth = item["growth"]
            if growth is not None:
                growth = growth.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            results.append({"previous_month": item["previous_month"],
                            "current_month": item["current_month"],
                            "previous_spending": item["previous"],
                            "current_spending": item["current"], "growth": growth})
        return results
