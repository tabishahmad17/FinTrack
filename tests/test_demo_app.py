"""Headless Streamlit smoke tests for the public demo; no database needed."""
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class TestDemoApp(unittest.TestCase):
    def test_all_pages_and_session_reset(self):
        entrypoint = Path(__file__).resolve().parent.parent / "demo_app.py"
        at = AppTest.from_file(str(entrypoint), default_timeout=30).run()
        self.assertFalse(at.exception, str(at.exception))

        next(
           el for el in at.button
           if el.label == "Explore Demo"
        ).click().run()

        self.assertFalse(at.exception, str(at.exception))
        self.assertTrue(at.metric)
        pages = ("Add Expense", "View Expenses", "Edit Expense", "Delete Expense",
                 "Budget Management", "Advanced Analytics", "Dashboard")
        for page in pages:
            with self.subTest(page=page):
                at.sidebar.radio[0].set_value(page).run()
                self.assertFalse(at.exception, str(at.exception))
                self.assertFalse(at.error, str(at.error))

        at.sidebar.radio[0].set_value("Add Expense").run()
        next(el for el in at.text_input if el.label == "Category").input("demo test")
        next(el for el in at.text_input if el.label == "Amount (₹)").input("12.50")
        at.text_area[0].input("Fictional transaction")
        next(el for el in at.button if el.label == "Save Expense").click().run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertTrue(any("Expense added" in el.value for el in at.success))
        self.assertEqual(len(at.session_state["fintrack_demo_store"].load_expenses()), 33)
        next(el for el in at.sidebar.button if el.label == "Reset sample data").click().run()
        self.assertFalse(at.exception, str(at.exception))
        self.assertEqual(len(at.session_state["fintrack_demo_store"].load_expenses()), 32)


if __name__ == "__main__":
    unittest.main()
