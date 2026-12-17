import unittest
from datetime import date, datetime
from decimal import Decimal

from backend.demo_store import DemoStore
from backend.models import Expense


class TestDemoStore(unittest.TestCase):
    def setUp(self):
        self.store = DemoStore(today=date(2026, 1, 17))

    def test_sample_dates_and_analytics(self):
        expenses = self.store.load_expenses()
        self.assertEqual(len(expenses), 32)
        self.assertTrue(all(datetime.strptime(e.date, "%d-%m-%Y").date() <= date(2026, 1, 17)
                            for e in expenses))
        stats = self.store.expense_statistics()
        self.assertEqual(stats["total_transactions"], 32)
        self.assertEqual(stats["total_spending"], sum(e.amount for e in expenses))
        self.assertEqual(sum(self.store.category_spending().values()), stats["total_spending"])
        self.assertEqual(len(self.store.monthly_spending()), 4)
        self.assertEqual(len(self.store.mom_growth()), 3)
        self.assertIsNotNone(self.store.median_expense())

    def test_expenses_crud_and_isolation(self):
        second = DemoStore(today=date(2026, 1, 17))
        new = Expense("17-01-2026", "food", "Test", "0.10")
        self.store.insert_expense(new)
        self.assertEqual(len(self.store.load_expenses()), 33)
        self.assertEqual(len(second.load_expenses()), 32)
        self.assertEqual(self.store.update_expense(new.id, "0.20"), 1)
        self.assertEqual(self.store.update_expense(new.id, "0.20"), 0)
        stored = next(e for e in self.store.load_expenses() if e.id == new.id)
        self.assertEqual(stored.amount, Decimal("0.20"))
        stored.amount = Decimal("999.00")
        self.assertEqual(next(e for e in self.store.load_expenses() if e.id == new.id).amount,
                         Decimal("0.20"))
        self.assertEqual(self.store.delete_expense(new.id), 1)
        self.assertEqual(self.store.delete_expense(new.id), 0)
        self.assertEqual(len(self.store.load_expenses()), 32)

    def test_budget_isolation(self):
        second = DemoStore(today=date(2026, 1, 17))
        budgets = self.store.load_budget()
        budgets["2026-01"] = "1500.50"
        self.store.save_budget(budgets)
        self.assertEqual(self.store.load_budget()["2026-01"], Decimal("1500.50"))
        self.assertEqual(second.load_budget()["2026-01"], Decimal("22000.00"))

    def test_empty_demo_analytics(self):
        for expense in self.store.load_expenses():
            self.store.delete_expense(expense.id)
        self.assertEqual(self.store.expense_statistics()["total_transactions"], 0)
        self.assertEqual(self.store.expense_statistics()["total_spending"], Decimal("0.00"))
        self.assertIsNone(self.store.median_expense())
        self.assertEqual(self.store.monthly_spending(), {})
        self.assertEqual(self.store.mom_growth(), [])


if __name__ == "__main__":
    unittest.main()
