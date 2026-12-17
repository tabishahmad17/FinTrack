from datetime import datetime
from math import isfinite

from backend.storage import save_budget
from backend.analytics import monthly_spending


# Set Monthly Budget
def set_monthly_budget(budgets):

    month = input("Enter month (YYYY-MM): ").strip()

    try:
        converted_month = datetime.strptime(month, "%Y-%m")

        month = converted_month.strftime("%Y-%m")

        budget = float(input("Enter monthly budget: "))

        if not isfinite(budget) or budget <= 0:
            raise ValueError("Budget must be a valid positive number")

        budgets[month] = budget

        save_budget(budgets)

        print("Monthly budget saved successfully")

    except ValueError as e:
        print(f"Invalid input: {e}")


# View Budget Report
def view_budget_report(expenses, budgets):

    month = input("Enter month (YYYY-MM): ").strip()

    try:
        converted_month = datetime.strptime(month, "%Y-%m")

        month = converted_month.strftime("%Y-%m")

    except ValueError:
        print("Invalid month")
        return

    if month not in budgets:
        print("No budget available for this month")
        return

    budget = budgets[month]

    if not isfinite(budget) or budget <= 0:
        print("Invalid saved budget")
        return

    monthly_total = monthly_spending(expenses)

    actual = monthly_total.get(month, 0)

    remaining = budget - actual

    utilization = (actual / budget) * 100

    print("==== Monthly Budget Report ====")

    print(f"Month: {month}")
    print(f"Allocated Budget: Rs.{budget:.2f}")
    print(f"Actual Spending: Rs.{actual:.2f}")
    print(f"Budget Variance: Rs.{remaining:.2f}")
    print(f"Budget Utilization: {utilization:.2f}%")

    if actual > budget:
        print("Alert: Over Budget")

    elif actual == budget:
        print("Budget Fully Utilized")

    elif utilization >= 80:
        print("Warning: Approaching Budget Limit")

    else:
        print("Within Budget")