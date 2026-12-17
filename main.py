import mysql.connector

from backend.database import load_expenses

from backend.storage import load_budget

from backend.sql_analytics import (
    sql_total_spending,
    sql_category_spending,
    sql_monthly_spending,
    sql_expense_statistics,
    sql_median_expense,
    sql_mom_growth
)

from backend.operations import (
    add_expense,
    view_expenses,
    delete_expense,
    edit_expense,
    search_expense
)

from backend.budget import (
    set_monthly_budget,
    view_budget_report
)
def show_sql_analytics(choice):

    try:

        if choice == 3:

            total = sql_total_spending()

            print(f"Total Spending: Rs.{total:.2f}")

        elif choice == 7:

            results = sql_category_spending()

            if not results:
                print("No expense available")
                return

            print("=== Category-wise Spending ===")

            for category, total in results.items():

                print(f"{category:<15} Rs.{total:.2f}")

        elif choice == 8:

            results = sql_monthly_spending()

            if not results:
                print("No expense available")
                return

            print("=== Monthly Spending ===")

            for month, total in results.items():

                print(f"{month:<15} Rs.{total:.2f}")

        elif choice == 9:

            stats = sql_expense_statistics()

            if stats["total_transactions"] == 0:
                print("No expense available")
                return

            median = sql_median_expense()

            print("=== Expense Statistics ===")

            print(f"Total Spending: Rs.{stats['total_spending']:.2f}")

            print(f"Total Transactions: {stats['total_transactions']}")

            print(f"Highest Expense: Rs.{stats['highest_expense']:.2f}")

            print(f"Lowest Expense: Rs.{stats['lowest_expense']:.2f}")

            print(f"Average Expense: Rs.{stats['average_expense']:.2f}")

            print(f"Median Expense: Rs.{median:.2f}")

            print(f"Spending Range: Rs.{stats['spending_range']:.2f}")

        elif choice == 10:

            results = sql_mom_growth()

            if not results:
                print("At least two months required")
                return

            print("=== Month Over Month Growth ===")

            for result in results:

                print(
                    f"{result['previous_month']} "
                    f"-> {result['current_month']}"
                )

                print(
                    f"Previous Spending: "
                    f"Rs.{result['previous_spending']:.2f}"
                )

                print(
                    f"Current Spending: "
                    f"Rs.{result['current_spending']:.2f}"
                )

                growth = result["growth"]

                if growth is None:
                    print("Growth Not Available")

                else:

                    print(f"Growth: {growth:.2f}%")

                    if growth > 0:
                        print("Spending Increased")

                    elif growth < 0:
                        print("Spending Decreased")

                    else:
                        print("No Change")

                print("------------------------")

    except mysql.connector.Error as e:
        print(f"Unable to generate analytics: {e}")


def main():

    print("Welcome to Expense Tracker: Spend Less enjoy bless")

    while True:

        print("\n" + "=" * 42)
        print("         EXPENSE MANAGEMENT SYSTEM")
        print("=" * 42)

        print(" 1. Add Expense")
        print(" 2. View All Expenses")
        print(" 3. Total Spending")
        print(" 4. Delete Expense")
        print(" 5. Edit Expense")
        print(" 6. Search Expense")

        print("-" * 42)
        print("             ANALYTICS")
        print("-" * 42)

        print(" 7. Category-wise Spending")
        print(" 8. Monthly Spending")
        print(" 9. Expense Statistics")
        print("10. Month Over Month Growth")

        print("-" * 42)
        print("          BUDGET MANAGEMENT")
        print("-" * 42)

        print("11. Set Monthly Budget")
        print("12. View Budget Report")
        print("13. Exit")

        print("=" * 42)

        try:
            choice = int(input("Please enter the choice: "))

        except ValueError:
            print("Enter a valid number")
            continue

        # Read shared data again so changes from Streamlit are visible.
        try:
            if choice in (1, 2, 4, 5, 6, 12):
                expenses = load_expenses()
            if choice in (11, 12):
                budgets = load_budget()
        except (mysql.connector.Error, ValueError, OSError) as e:
            print(f"Unable to load records: {e}")
            continue

        if choice == 1:
            add_expense(expenses)

        elif choice == 2:
            view_expenses(expenses)

        elif choice == 4:
            delete_expense(expenses)

        elif choice == 5:
            edit_expense(expenses)

        elif choice == 6:
            search_expense(expenses)

        elif choice in (3, 7, 8, 9, 10):
            show_sql_analytics(choice)

        elif choice == 11:
            set_monthly_budget(budgets)

        elif choice == 12:
            view_budget_report(expenses, budgets)

        elif choice == 13:
            print("Thank you for using my system")
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()

