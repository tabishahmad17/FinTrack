from datetime import datetime
from decimal import Decimal, InvalidOperation



#amount validation
def validate_amount(value):

    try:
        amount = Decimal(str(value))

    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Enter a valid numeric amount")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be a valid positive number")

    if amount > Decimal("9999999999.99"):
        raise ValueError("Amount exceeds the maximum limit")

    if amount != amount.quantize(Decimal("0.01")):
        raise ValueError("Amount must have maximum two decimal places")

    return amount.quantize(Decimal("0.01"))

#Category validation
def validate_category(category):
    if not isinstance(category, str):
        raise ValueError("Category must be text")
    category = category.strip().lower()
    if category == "":
        raise ValueError("Category Cannot be Empty")
    if len(category)> 100 :
        raise ValueError("Category Cannot Exceed 100 Characters")
    return category

#Description validation
def validate_description(description):
    if not isinstance(description, str):
        raise ValueError("Description must be text")
    description = description.strip()
    if len(description) > 255:
        raise ValueError("Description Can not Exceed 255 Characters")
    return description

#Date validation
def parse_expense_date(value):
    """Return a Python date without Pandas timestamp range limits."""
    if not isinstance(value, str):
        raise ValueError("Date must be text")
    return datetime.strptime(value.strip(), "%d-%m-%Y").date()


def validate_date(date):
    try:
        converted_date = parse_expense_date(date)
    except ValueError:
        raise ValueError("Enter a valid date (DD-MM-YYYY)")
    if converted_date.year <1000 :
        raise ValueError("Year must be 1000 or later")
    return converted_date.strftime("%d-%m-%Y")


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