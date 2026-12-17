import os
import unittest
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

from unittest.mock import patch
from mysql.connector import IntegrityError

from backend.models import Expense

from backend.database import (
    insert_expense,
    load_expenses,
    update_expense,
    delete_expense
)


from backend.analytics import (
    total_spending, monthly_spending, expense_statistics, mom_growth
)
from backend.sql_analytics import (
    sql_total_spending, sql_category_spending, sql_monthly_spending,
    sql_expense_statistics, sql_median_expense, sql_mom_growth
)


class TestDatabase(unittest.TestCase):

    def setUp(self):

        database_patch = patch.dict(
            os.environ,
            {"DB_NAME": "expense_management_test"}
        )

        database_patch.start()

        self.addCleanup(database_patch.stop)

        self.expense = Expense(
            "17-12-2026",
            "food",
            "Integration Test",
            500
        )

        self.addCleanup(
            delete_expense, self.expense.id
        )

    def test_database_crud(self):

        # CREATE

        insert_expense(self.expense)

        # READ

        expenses = load_expenses()

        saved_expense = next(
            expense for expense in expenses
            if expense.id == self.expense.id
        )

        self.assertEqual(saved_expense.amount, 500)

        # UPDATE

        affected_rows = update_expense(
            self.expense.id, 900
        )

        self.assertEqual(affected_rows, 1)

        expenses = load_expenses()

        updated_expense = next(
            expense for expense in expenses
            if expense.id == self.expense.id
        )

        self.assertEqual(updated_expense.amount, 900)

        # DELETE

        affected_rows = delete_expense(
            self.expense.id
        )

        self.assertEqual(affected_rows, 1)

        expenses = load_expenses()

        existing_ids = {
            expense.id for expense in expenses
        }

        self.assertNotIn(
            self.expense.id, existing_ids
        )

    def test_sql_analytics_matches_python(self):
        category = f"ci-{uuid4().hex}"
        for date, amount in [
            ("10-01-2026", "0.10"), ("12-01-2026", "0.20"),
            ("10-02-2026", "0.60")
        ]:
            expense = Expense(date, category, "SQL analytics test", amount)
            self.addCleanup(delete_expense, expense.id)
            insert_expense(expense)

        expenses = load_expenses()
        stats = expense_statistics(expenses)
        self.assertEqual(sql_total_spending(), total_spending(expenses))
        self.assertEqual(sql_category_spending()[category], Decimal("0.90"))
        self.assertEqual(sql_monthly_spending(), monthly_spending(expenses))
        self.assertEqual(sql_expense_statistics()["total_transactions"], stats["count"])
        self.assertEqual(sql_median_expense(), stats["median"])

        sql_results = sql_mom_growth()
        python_results = mom_growth(expenses)
        self.assertEqual(len(sql_results), len(python_results))
        for actual, expected in zip(sql_results, python_results):
            self.assertEqual(actual["current_month"], expected["current_month"])
            self.assertEqual(actual["previous_month"], expected["previous_month"])
            growth = expected["growth"]
            if growth is not None:
                growth = growth.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            self.assertEqual(actual["growth"], growth)

    def test_duplicate_primary_key(self):

        insert_expense(self.expense)

        with self.assertRaises(IntegrityError):
            insert_expense(self.expense)


if __name__ == "__main__":
    unittest.main()