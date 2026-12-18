from datetime import date

from backend.models import Expense

from backend.workspace_expenses import (
    insert_user_expense,
    load_user_expenses,
    update_user_expense,
    delete_user_expense
)

# Replace these IDs if your test user IDs are different.
user_a = 1
user_b = 2

expense = Expense(
    date.today().strftime("%d-%m-%Y"),
    "testing",
    "Isolation test",
    500
)

try:

    insert_user_expense(user_a, expense)

    # Test 1: User A can see their own expense
    assert any(
        item.id == expense.id
        for item in load_user_expenses(user_a)
    )

    print("PASS: Owner can view expense")

    # Test 2: User B cannot see User A's expense
    assert not any(
        item.id == expense.id
        for item in load_user_expenses(user_b)
    )

    print("PASS: Other user cannot view expense")

    # Test 3: User B cannot update User A's expense
    assert update_user_expense(
        user_b, expense.id, 900
    ) == 0

    print("PASS: Other user cannot update expense")

    # Test 4: User B cannot delete User A's expense
    assert delete_user_expense(
        user_b, expense.id
    ) == 0

    print("PASS: Other user cannot delete expense")

    # Test 5: User A can update their own expense
    assert update_user_expense(
        user_a, expense.id, 800
    ) == 1

    print("PASS: Owner can update expense")

    # Test 6: User A can delete their own expense
    assert delete_user_expense(
        user_a, expense.id
    ) == 1

    print("PASS: Owner can delete expense")

finally:

    # Remove only the expense created by this test.
    delete_user_expense(user_a, expense.id)