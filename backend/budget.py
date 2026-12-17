from datetime import datetime
from decimal import Decimal

from backend.storage import save_budget
from backend.utils import validate_amount
from backend.analytics import monthly_spending


# Set Monthly Budget
def set_monthly_budget(budgets):

    month = input("Enter month (YYYY-MM): ").strip()

    try:
        converted_month = datetime.strptime(month, "%Y-%m")

        month = converted_month.strftime("%Y-%m")

        budget = validate_amount(input("Enter monthly budget: "))

        updated_budgets = {**budgets, month: budget}
        save_budget(updated_budgets)
        budgets.update(updated_budgets)

        print("Monthly budget saved successfully")

    except (ValueError, OSError) as e:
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

    if not budget.is_finite() or budget <= 0:
        print("Invalid saved budget")
        return

    monthly_total = monthly_spending(expenses)

    actual = monthly_total.get(month, Decimal("0.00"))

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