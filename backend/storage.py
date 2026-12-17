import csv
import json
import os
import shutil
import tempfile
import uuid
from decimal import Decimal
from pathlib import Path

from backend.models import Expense
from backend.utils import validate_amount


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

EXPENSE_CSV = DATA_DIR / "expense.csv"
EXPENSE_JSON = DATA_DIR / "expense.json"
BUDGET_JSON = DATA_DIR / "budget.json"
EXPENSE_FIELDS = ["id", "date", "category", "description", "amount"]


def _atomic_write(path, write):
    """Publish a complete file only after serialization succeeds."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=path.parent,
            delete=False
        ) as file:
            temp_path = Path(file.name)
            write(file)
        os.replace(temp_path, path)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def _json_default(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Cannot serialize {type(value).__name__}")


def _write_json(path, data):
    _atomic_write(
        path, lambda file: json.dump(
            data, file, indent=4, ensure_ascii=False, default=_json_default,
            allow_nan=False
        )
    )


def _write_csv(path, records, fieldnames):
    def write(file):
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    _atomic_write(path, write)


def save_csv(expenses):
    _write_csv(EXPENSE_CSV, [expense.to_dict() for expense in expenses],
               EXPENSE_FIELDS)


def save_json(expenses):
    _write_json(EXPENSE_JSON, [expense.to_dict() for expense in expenses])


def _read_records(path):
    if path.suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            return list(reader), list(reader.fieldnames or EXPENSE_FIELDS)

    with path.open("r", encoding="utf-8-sig") as file:
        records = json.load(file, parse_float=Decimal)
    if not isinstance(records, list):
        raise ValueError("Legacy expense data must be a list of records")
    return records, None


def _expenses_from_records(path, prepare_missing_ids=False):
    if not path.exists():
        return []

    records, fieldnames = _read_records(path)
    changed = False
    seen = set()
    expenses = []
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Each expense record must be a dictionary")
        expense_id = record.get("id")
        if expense_id is None or (isinstance(expense_id, str) and not expense_id.strip()):
            if not prepare_missing_ids:
                raise ValueError("Legacy record has no ID; run the migration script")
            expense_id = str(uuid.uuid4())
            record["id"] = expense_id
            changed = True
        if not isinstance(expense_id, str) or len(expense_id) > 36:
            raise ValueError("Invalid legacy expense ID")
        if expense_id in seen:
            raise ValueError(f"Duplicate ID in legacy source: {expense_id}")
        seen.add(expense_id)
        expenses.append(Expense.from_dict(record))

    if changed:
        # Persist generated IDs before any records can be inserted into MySQL.
        backup = path.with_name(f"{path.name}.pre-migration-{uuid.uuid4().hex}.bak")
        shutil.copy2(path, backup)
        if fieldnames is not None:
            if "id" not in fieldnames:
                fieldnames.insert(0, "id")
            _write_csv(path, records, fieldnames)
        else:
            _write_json(path, records)
        print(f"Legacy IDs saved; original source backed up to {backup}")

    return expenses


def load_csv(*, prepare_missing_ids=False):
    return _expenses_from_records(EXPENSE_CSV, prepare_missing_ids)


def load_json(*, prepare_missing_ids=False):
    return _expenses_from_records(EXPENSE_JSON, prepare_missing_ids)


def save_budget(budgets):
    valid_budgets = {month: validate_amount(amount)
                     for month, amount in budgets.items()}
    _write_json(BUDGET_JSON, valid_budgets)


def load_budget():
    if not BUDGET_JSON.exists():
        return {}
    with BUDGET_JSON.open("r", encoding="utf-8-sig") as file:
        budgets = json.load(file, parse_float=Decimal)
    if not isinstance(budgets, dict):
        raise ValueError("Saved budgets must be a dictionary")
    return {month: validate_amount(amount) for month, amount in budgets.items()}
