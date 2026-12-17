from datetime import datetime
from decimal import Decimal


# Total Spending
def total_spending(expenses):

    total = Decimal("0.00")

    for expense in expenses:
        total = total + expense.amount

    return total


# Category-wise Spending
def category_spending(expenses):

    category_total = {}

    for expense in expenses:

        category = expense.category.strip().lower()
        amount = expense.amount

        category_total[category] = category_total.get(category, 0) + amount

    return category_total


# Monthly Spending
def monthly_spending(expenses):

    monthly_total = {}

    for expense in expenses:

        date = expense.date
        amount = expense.amount

        try:
            converted_date = datetime.strptime(date, "%d-%m-%Y")

        except ValueError:
            print(f"Invalid saved date: {date}")
            continue

        month = converted_date.strftime("%Y-%m")

        monthly_total[month] = monthly_total.get(month, 0) + amount

    return monthly_total


# Expense Statistics
def expense_statistics(expenses):

    if len(expenses) == 0:
        return None

    amounts = [expense.amount for expense in expenses]

    highest = max(expenses, key=lambda x: x.amount)
    lowest = min(expenses, key=lambda x: x.amount)

    total = sum(amounts, Decimal("0.00"))
    count = len(amounts)
    average = total / count

    sorted_amounts = sorted(amounts)
    middle = count // 2

    if count % 2 == 0:
        median = (sorted_amounts[middle-1] + sorted_amounts[middle]) / 2

    else:
        median = sorted_amounts[middle]

    spending_range = highest.amount - lowest.amount

    return {
        "total": total,
        "count": count,
        "highest": highest,
        "lowest": lowest,
        "average": average,
        "median": median,
        "spending_range": spending_range
    }


# Month Over Month Growth
def mom_growth(expenses):

    monthly_total = monthly_spending(expenses)

    months = sorted(monthly_total.keys())

    results = []

    for i in range(1, len(months)):

        current_month = months[i]
        previous_month = months[i-1]

        current = monthly_total[current_month]
        previous = monthly_total[previous_month]

        current_date = datetime.strptime(current_month, "%Y-%m")
        previous_date = datetime.strptime(previous_month, "%Y-%m")

        month_gap = (
            (current_date.year - previous_date.year) * 12
            + current_date.month - previous_date.month
        )

        if month_gap != 1:
            growth = None
            status = "Previous calendar month unavailable"

        elif previous == 0:
            growth = None
            status = "Growth Not Available"

        else:
            growth = ((current - previous) / previous) * 100

            if growth > 0:
                status = "Spending Increased"

            elif growth < 0:
                status = "Spending Decreased"

            else:
                status = "No Change"

        results.append({
            "previous_month": previous_month,
            "current_month": current_month,
            "previous": previous,
            "current": current,
            "growth": growth,
            "status": status
        })

    return results