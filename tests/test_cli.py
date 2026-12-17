import unittest
from unittest.mock import patch

import main
from backend.models import Expense


class TestCLI(unittest.TestCase):
    def test_refreshes_expenses_on_each_view(self):
        first = [Expense("01-01-2026", "food", "Lunch", "10.00")]
        second = first + [Expense("01-01-2026", "food", "Dinner", "20.00")]
        with patch("builtins.input", side_effect=["2", "2", "13"]), \
             patch("main.load_expenses", side_effect=[first, second]) as load, \
             patch("main.view_expenses") as view, patch("builtins.print"):
            main.main()
        self.assertEqual(load.call_count, 2)
        self.assertEqual(view.call_args_list[0].args[0], first)
        self.assertEqual(view.call_args_list[1].args[0], second)


if __name__ == "__main__":
    unittest.main()
