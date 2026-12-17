from backend.storage import (
    load_csv,
    load_json,
    EXPENSE_JSON,
    EXPENSE_CSV
)

from backend.database import (
    insert_expense,
    load_expenses
)

if EXPENSE_JSON.exists():
    expenses = load_json()

elif EXPENSE_CSV.exists():
    expenses = load_csv()

else:
    print("No existing expense file found")
    expenses = []


existing_expenses = load_expenses()

existing_ids = {
    expense.id for expense in existing_expenses
}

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