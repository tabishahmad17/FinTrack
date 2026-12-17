import uuid
from datetime import datetime
from decimal import Decimal, InvalidOperation

from backend.storage import save_csv, save_json


#amount validation
def validate_amount(value):

    try:
        amount = Decimal(value)

    except InvalidOperation:
        raise ValueError("Enter a valid numeric amount")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be a valid positive number")

    if amount > Decimal("9999999999.99"):
        raise ValueError("Amount exceeds the maximum limit")

    if amount != amount.quantize(Decimal("0.01")):
        raise ValueError("Amount must have maximum two decimal places")

    return float(amount)

#Category validation
def validate_category(category):
    category=category.strip().lower()
    if category == "":
        raise ValueError("Category Cannot be Empty")
    if len(category)> 100 :
        raise ValueError("Category Cannot Exceed 100 Characters")
    return category

#Description validation
def validate_description(description):
    description=description.strip()
    if len(description) > 255:
        raise ValueError("Description Can not Exceed 255 Characters")
    return description

#Date validation
def validate_date(date):
    try:
        converted_date=datetime.strptime(
            date.strip(),"%d-%m-%Y"
        )
    except ValueError:
        raise ValueError("Enetr a valid date (DD-MM-YYYY)")
    if converted_date.year <1000 :
        raise ValueError("Year must be 1000 or later")
    return converted_date.strftime("%d-%m-%Y")


# Assign missing IDs
def assign_missing_ids(expenses):



    updated = False

    for expense in expenses:

        if not expense.id:

            expense.id = str(uuid.uuid4())

            updated = True

    if updated:
        save_csv(expenses)
        save_json(expenses)


# Create composite expense key
def create_expense_key(expense):

    return (
        datetime.strptime(
            expense.date.strip(), "%d-%m-%Y"
        ).strftime("%d-%m-%Y"),

        expense.category.strip().lower(),
        expense.description.strip().lower(),
        expense.amount
    )


# Duplicate detection
def is_duplicate(expense, expenses):

    existing_keys = set()

    for record in expenses:

        try:
            key = create_expense_key(record)

            existing_keys.add(key)

        except ValueError:
            continue

    new_key = create_expense_key(expense)

    return new_key in existing_keys