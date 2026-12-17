import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend import storage
from backend.models import Expense
from scripts import migrate_data


class TestMigration(unittest.TestCase):
    def test_repeat_migration_skips_persisted_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "expense.json"
            source.write_text(json.dumps([
                {"date": "01-01-2026", "category": "Food",
                 "description": "Lunch", "amount": "10.10"}
            ]), encoding="utf-8")
            inserted = []
            with patch.object(migrate_data, "EXPENSE_JSON", source), \
                 patch.object(storage, "EXPENSE_JSON", source), \
                 patch.object(migrate_data, "load_expenses", side_effect=lambda: list(inserted)), \
                 patch.object(migrate_data, "insert_expense", side_effect=inserted.append):
                migrate_data.migrate()
                migrate_data.migrate()
            self.assertEqual(len(inserted), 1)
            self.assertEqual(Expense.from_dict(
                json.loads(source.read_text())[0]).id, inserted[0].id)

    def test_no_source_does_not_connect_to_database(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(migrate_data, "EXPENSE_JSON", Path(directory) / "a.json"), \
                 patch.object(migrate_data, "EXPENSE_CSV", Path(directory) / "a.csv"), \
                 patch.object(migrate_data, "load_expenses") as load:
                migrate_data.migrate()
            load.assert_not_called()


if __name__ == "__main__":
    unittest.main()
