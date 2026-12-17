import unittest

from backend.models import Expense


class TestExpense(unittest.TestCase):

    def setUp(self):
        self.expense = Expense(
            "17-12-2026",
            "food",
            "Pizza",
            500
        )

    def test_expense_creation(self):
        self.assertEqual(self.expense.category, "food")
        self.assertEqual(self.expense.amount, 500)
        self.assertEqual(self.expense.description, "Pizza")

    def test_unique_id(self):
        another_expense = Expense(
            "17-12-2026", "food", "Pizza", 500
        )

        self.assertNotEqual(
            self.expense.id,
            another_expense.id
        )

    def test_to_dict(self):
        data = self.expense.to_dict()

        self.assertIsInstance(data, dict)
        self.assertEqual(data["amount"], 500)

    def test_from_dict(self):
        data = self.expense.to_dict()

        restored = Expense.from_dict(data)

        self.assertEqual(restored.id, self.expense.id)
        self.assertEqual(restored.amount, self.expense.amount)
        self.assertEqual(restored.date, self.expense.date)


if __name__ == "__main__":
    unittest.main()