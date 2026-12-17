import unittest
from decimal import Decimal
from unittest.mock import patch

from backend.budget import set_monthly_budget, view_budget_report
from backend.models import Expense


class TestBudget(unittest.TestCase):
    def test_exact_budget_utilization(self):
        expenses = [
            Expense("01-01-2026", "food", "A", "0.10"),
            Expense("02-01-2026", "food", "B", "0.20"),
        ]
        with patch("builtins.input", return_value="2026-01"), \
             patch("builtins.print") as printer:
            view_budget_report(expenses, {"2026-01": Decimal("0.30")})
        printer.assert_any_call("Budget Fully Utilized")

    def test_reject_excess_decimal_places(self):
        budgets = {}
        with patch("builtins.input", side_effect=["2026-01", "10.001"]), \
             patch("backend.budget.save_budget") as save:
            set_monthly_budget(budgets)
        self.assertEqual(budgets, {})
        save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
