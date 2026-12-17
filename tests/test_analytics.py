import unittest

from backend.models import Expense

from backend.analytics import (
    total_spending,
    category_spending,
    monthly_spending,
    expense_statistics,
    mom_growth
)


class TestAnalytics(unittest.TestCase):

    def setUp(self):

        self.expenses = [
            Expense("10-01-2026", "food", "Pizza", 500),
            Expense("15-01-2026", "books", "Python", 300),
            Expense("10-02-2026", "food", "Dinner", 1200)
        ]

    def test_total_spending(self):

        self.assertEqual(
            total_spending(self.expenses), 2000
        )

    def test_category_spending(self):

        result = category_spending(self.expenses)

        self.assertEqual(result["food"], 1700)
        self.assertEqual(result["books"], 300)

    def test_monthly_spending(self):

        result = monthly_spending(self.expenses)

        self.assertEqual(result["2026-01"], 800)
        self.assertEqual(result["2026-02"], 1200)

    def test_expense_statistics(self):

        stats = expense_statistics(self.expenses)

        self.assertEqual(stats["total"], 2000)
        self.assertEqual(stats["count"], 3)
        self.assertEqual(stats["median"], 500)
        self.assertEqual(stats["highest"].amount, 1200)
        self.assertEqual(stats["lowest"].amount, 300)
        self.assertEqual(stats["spending_range"], 900)

        self.assertAlmostEqual(
            stats["average"], 666.67, places=2
        )

    def test_mom_growth(self):

        results = mom_growth(self.expenses)

        self.assertEqual(len(results), 1)

        self.assertAlmostEqual(
            results[0]["growth"], 50.0
        )

    def test_empty_expenses(self):

        self.assertEqual(total_spending([]), 0)

        self.assertIsNone(expense_statistics([]))


if __name__ == "__main__":
    unittest.main()