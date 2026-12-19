from datetime import datetime

from backend.workspace_expenses import (
    execute_read,
    execute_write
)

from backend.utils import validate_amount


def save_user_budget(user_id, month, amount):

    budget_month = datetime.strptime(
        month, "%Y-%m"
    ).date()

    amount = validate_amount(amount)

    query = """
        INSERT INTO user_budgets
        (user_id, budget_month, amount)
        VALUES (%s, %s, %s)

        ON DUPLICATE KEY UPDATE amount = %s
    """

    values = (
        user_id,
        budget_month,
        amount,
        amount
    )

    return execute_write(query, values)


def load_user_budgets(user_id):

    query = """
        SELECT budget_month, amount
        FROM user_budgets
        WHERE user_id = %s
    """

    rows = execute_read(query, (user_id,))

    return {
        row["budget_month"].strftime("%Y-%m"): row["amount"]
        for row in rows
    }
def delete_user_budget(user_id, month):

    budget_month = datetime.strptime(
        month, "%Y-%m"
    ).date()

    query = """
        DELETE FROM user_budgets
        WHERE user_id = %s
          AND budget_month = %s
    """

    values = (user_id, budget_month)

    return execute_write(query, values)