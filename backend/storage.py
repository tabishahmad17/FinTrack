import csv
import json
import os
from pathlib import Path

from backend.models import Expense


# Centralized File Paths

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

EXPENSE_CSV = DATA_DIR / "expense.csv"
EXPENSE_JSON = DATA_DIR / "expense.json"
BUDGET_JSON = DATA_DIR / "budget.json"


# CSV Write Function

def save_csv(expenses):

    data = [expense.to_dict() for expense in expenses]

    with open(EXPENSE_CSV, "w", newline="") as file:

        writer = csv.DictWriter(file, fieldnames=[
            "id", "date", "category", "description", "amount"
        ])

        writer.writeheader()
        writer.writerows(data)


# CSV Read Function

def load_csv():

    expenses = []

    if os.path.exists(EXPENSE_CSV):

        with open(EXPENSE_CSV, "r", newline="") as file:

            reader = csv.DictReader(file)

            for row in reader:

                row["amount"] = float(row["amount"])

                expense = Expense.from_dict(row)

                expenses.append(expense)

    return expenses


# JSON Write Function

def save_json(expenses):

    data = [expense.to_dict() for expense in expenses]

    with open(EXPENSE_JSON, "w") as file:

        json.dump(data, file, indent=4)


# JSON Read Function

def load_json():

    if os.path.exists(EXPENSE_JSON):

        with open(EXPENSE_JSON, "r") as file:

            data = json.load(file)

            expenses = [
                Expense.from_dict(record)
                for record in data
            ]

            return expenses

    return []


# Budget Save Function

def save_budget(budgets):

    with open(BUDGET_JSON, "w") as file:

        json.dump(budgets, file, indent=4)


# Budget Load Function

def load_budget():

    if os.path.exists(BUDGET_JSON):

        with open(BUDGET_JSON, "r") as file:

            return json.load(file)

    return {}