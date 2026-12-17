import mysql.connector

from backend.models import Expense

from backend.database import (
    insert_expense,
    update_expense as db_update_expense,
    delete_expense as db_delete_expense
)

from backend.utils import (
    is_duplicate,
    validate_amount,
    validate_category,
    validate_description,
    validate_date
)

# Add Expense
def add_expense(expenses):

    try:

        date = validate_date(
            input("Enter date (DD-MM-YYYY): ")
        )

        category = validate_category(
            input("Enter category: ")
        )

        description = validate_description(
            input("Enter description: ")
        )

        amount = validate_amount(
            input("Enter amount: ")
        )

    except ValueError as e:
        print(e)
        return

    expense = Expense(date, category, description, amount)

    if is_duplicate(expense, expenses):

        print("Warning: Possible duplicate expense detected")

        confirm = input("Save anyway? (yes/no): ").strip().lower()

        if confirm != "yes":
            print("Expense not saved")
            return

    try:

        insert_expense(expense)

        expenses.append(expense)

        print("Expense added successfully")

    except mysql.connector.Error as e:
        print(f"Unable to add expense: {e}")


# View Expenses
def view_expenses(expenses):

    if len(expenses) == 0:
        print("No expense available")
        return

    print("=== Your Expenses ===")

    count = 1

    for expense in expenses:

        print(f"Expense Number: {count}")
        print(f"Expense ID: {expense.id}")
        print(f"Date: {expense.date}")
        print(f"Category: {expense.category}")
        print(f"Description: {expense.description}")
        print(f"Amount: Rs.{expense.amount:.2f}")
        print("------------------------")

        count = count + 1


# Delete Expense
def delete_expense(expenses):

    if len(expenses) == 0:
        print("No expense available")
        return

    count = 1

    for expense in expenses:

        print(f"{count}. {expense.category} - Rs.{expense.amount:.2f}")

        count = count + 1

    try:
        number = int(input("Enter expense number to delete: "))

        if number < 1 or number > len(expenses):
            raise ValueError("Invalid expense number")

        expense = expenses[number - 1]

        affected_rows = db_delete_expense(expense.id)

        if affected_rows == 0:
             print("Expense not found in database")
             return

        expenses.pop(number - 1)

        print("Expense deleted successfully")

    except ValueError as e:
      print(e)

    except mysql.connector.Error as e:
        print(f"Unable to delete expense: {e}")


# Edit Expense
def edit_expense(expenses):

    if len(expenses) == 0:
        print("No expense available")
        return

    count = 1

    for expense in expenses:

        print(f"{count}. {expense.category} - Rs.{expense.amount:.2f}")

        count = count + 1

    try:
        number = int(input("Enter expense number to edit: "))

        if number < 1 or number > len(expenses):
            raise ValueError("Invalid expense number")

        expense = expenses[number - 1]

        new_amount = validate_amount(
               input("Enter new amount: ")
       
            )
        
        
        affected_rows = db_update_expense(expense.id, new_amount)

        if affected_rows == 0:
             print("No record changed. Expense may be missing or amount unchanged.")
             return

        expense.amount = new_amount

        print("Expense updated successfully")

    except ValueError as e:
        print(e)

    except mysql.connector.Error as e:
        print(f"Unable to update expense: {e}")


# Search Expense
def search_expense(expenses):

    if len(expenses) == 0:
        print("No expense available")
        return

    search = input("Enter category or description: ").strip().lower()

    if search == "":
        print("Please enter a search value")
        return

    found = False

    for expense in expenses:

        if search in expense.category.lower() or search in expense.description.lower():

            print(f"{expense.date} - {expense.category} - {expense.description} - Rs.{expense.amount:.2f}")

            found = True

    if found == False:
        print("No matching expense found")