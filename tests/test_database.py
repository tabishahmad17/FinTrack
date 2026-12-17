import os
import unittest

from unittest.mock import patch
from mysql.connector import IntegrityError

from backend.models import Expense

from backend.database import (
    insert_expense,
    load_expenses,
    update_expense,
    delete_expense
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

    def test_duplicate_primary_key(self):

        insert_expense(self.expense)

        with self.assertRaises(IntegrityError):
            insert_expense(self.expense)


if __name__ == "__main__":
    unittest.main()