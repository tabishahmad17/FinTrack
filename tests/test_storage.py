import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from backend import storage
from backend.models import Expense


class TestStorage(unittest.TestCase):
    def setUp(self):
        temporary_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_dir.cleanup)
        self.path = Path(temporary_dir.name)
        self.json_path = self.path / "expense.json"
        self.csv_path = self.path / "expense.csv"
        self.budget_path = self.path / "budget.json"
        patcher = patch.multiple(
            storage, EXPENSE_JSON=self.json_path, EXPENSE_CSV=self.csv_path,
            BUDGET_JSON=self.budget_path
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_expenses_round_trip_exact_amount(self):
        expense = Expense("01-01-2026", "food", "Lunch", "0.10")
        storage.save_csv([expense])
        storage.save_json([expense])
        for loaded in (storage.load_csv(), storage.load_json()):
            self.assertEqual(loaded[0].id, expense.id)
            self.assertEqual(loaded[0].amount, Decimal("0.10"))

    def test_json_missing_ids_persisted_before_migration(self):
        original = [{"date": "01-01-2026", "category": "food",
                     "description": "Lunch", "amount": 0.1}]
        self.json_path.write_text(json.dumps(original), encoding="utf-8")
        with self.assertRaises(ValueError):
            storage.load_json()
        first = storage.load_json(prepare_missing_ids=True)
        second = storage.load_json(prepare_missing_ids=True)
        self.assertEqual(first[0].id, second[0].id)
        backups = list(self.path.glob("expense.json.pre-migration-*.bak"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(json.loads(backups[0].read_text()), original)

    def test_csv_missing_ids_persisted_before_migration(self):
        self.csv_path.write_text(
            "date,category,description,amount\n01-01-2026,food,Lunch,0.10\n",
            encoding="utf-8"
        )
        first = storage.load_csv(prepare_missing_ids=True)
        second = storage.load_csv(prepare_missing_ids=True)
        self.assertEqual(first[0].id, second[0].id)
        self.assertEqual(second[0].amount, Decimal("0.10"))
        self.assertEqual(len(list(self.path.glob("expense.csv.pre-migration-*.bak"))), 1)

    def test_duplicate_source_ids_rejected(self):
        expense = Expense("01-01-2026", "food", "Lunch", "0.10")
        storage.save_json([expense, expense])
        with self.assertRaisesRegex(ValueError, "Duplicate ID"):
            storage.load_json(prepare_missing_ids=True)

    def test_budget_legacy_and_precise_round_trip(self):
        self.budget_path.write_text('{"2026-01": 0.3}', encoding="utf-8")
        self.assertEqual(storage.load_budget()["2026-01"], Decimal("0.30"))
        storage.save_budget({"2026-01": Decimal("0.30")})
        self.assertEqual(storage.load_budget()["2026-01"], Decimal("0.30"))

    def test_invalid_budget_does_not_overwrite_existing_data(self):
        storage.save_budget({"2026-01": "500.00"})
        old_content = self.budget_path.read_text()
        with self.assertRaises(ValueError):
            storage.save_budget({"2026-01": "-1.00"})
        self.assertEqual(self.budget_path.read_text(), old_content)

    def test_atomic_write_keeps_old_file_when_serialization_fails(self):
        self.json_path.write_text("old contents", encoding="utf-8")
        def fail(file):
            file.write("partial contents")
            raise OSError("simulated disk failure")
        with self.assertRaises(OSError):
            storage._atomic_write(self.json_path, fail)
        self.assertEqual(self.json_path.read_text(), "old contents")
        self.assertEqual(list(self.path.iterdir()), [self.json_path])


if __name__ == "__main__":
    unittest.main()
