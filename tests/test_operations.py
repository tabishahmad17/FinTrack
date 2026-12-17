import unittest
from unittest.mock import patch

from backend.models import Expense

from backend.operations import (
    add_expense,
    edit_expense,
    delete_expense
)


class TestOperations(unittest.TestCase):

    def setUp(self):

        self.expenses = [
            Expense("17-12-2026", "food", "Pizza", 500)
        ]

    def test_add_expense(self):

        with patch("builtins.input", side_effect=[
            "17-12-2026", "Travel", "Bus", "300"
        ]):
            with patch(
                "backend.operations.insert_expense"
            ) as mock_insert:

                add_expense(self.expenses)

                self.assertEqual(len(self.expenses), 2)

                self.assertEqual(
                    self.expenses[-1].amount, 300
                )

                mock_insert.assert_called_once()

    def test_add_invalid_amount(self):

        with patch("builtins.input", side_effect=[
            "17-12-2026", "Travel", "Bus", "-300"
        ]):
            with patch(
                "backend.operations.insert_expense"
            ) as mock_insert:

                add_expense(self.expenses)

                self.assertEqual(len(self.expenses), 1)

                mock_insert.assert_not_called()

    def test_edit_expense(self):

        with patch("builtins.input", side_effect=["1", "900"]):

            with patch(
                "backend.operations.db_update_expense",
                return_value=1
            ) as mock_update:

                edit_expense(self.expenses)

                self.assertEqual(
                    self.expenses[0].amount, 900
                )

                mock_update.assert_called_once_with(
                    self.expenses[0].id, 900
                )

    def test_delete_expense(self):

        expense_id = self.expenses[0].id

        with patch("builtins.input", return_value="1"):

            with patch(
                "backend.operations.db_delete_expense",
                return_value=1
            ) as mock_delete:

                delete_expense(self.expenses)

                self.assertEqual(len(self.expenses), 0)

                mock_delete.assert_called_once_with(expense_id)

    def test_delete_missing_expense(self):

        with patch("builtins.input", return_value="1"):

            with patch(
                "backend.operations.db_delete_expense",
                return_value=0
            ):

                delete_expense(self.expenses)

                self.assertEqual(len(self.expenses), 1)


if __name__ == "__main__":
    unittest.main()