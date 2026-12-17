import mysql.connector

from backend.storage import (
    load_csv, load_json, EXPENSE_JSON, EXPENSE_CSV
)
from backend.database import insert_expense, load_expenses
from backend.utils import (
    validate_amount, validate_category, validate_date, validate_description
)


def migrate():
    if EXPENSE_JSON.exists():
        expenses = load_json(prepare_missing_ids=True)
    elif EXPENSE_CSV.exists():
        expenses = load_csv(prepare_missing_ids=True)
    else:
        print("No existing expense file found")
        return

    # Validate every source record before inserting any records.
    for expense in expenses:
        expense.date = validate_date(expense.date)
        expense.category = validate_category(expense.category)
        expense.description = validate_description(expense.description or "")
        expense.amount = validate_amount(expense.amount)

    existing_ids = {expense.id for expense in load_expenses()}
    migrated = 0
    skipped = 0
    for expense in expenses:
        if expense.id in existing_ids:
            skipped += 1
            continue
        insert_expense(expense)
        existing_ids.add(expense.id)
        migrated += 1

    print("=== Migration Report ===")
    print(f"Total Source Expenses: {len(expenses)}")
    print(f"Successfully Migrated: {migrated}")
    print(f"Existing IDs Skipped: {skipped}")


if __name__ == "__main__":
    try:
        migrate()
    except (ValueError, TypeError, KeyError, OSError, mysql.connector.Error) as error:
        print(f"Migration stopped: {error}")
        raise SystemExit(1)
