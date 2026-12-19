import mysql.connector

from backend.workspace_database import get_workspace_connection
from backend.models import Expense
from backend.utils import (
    validate_amount,
    validate_category,
    validate_description,
    validate_date,
    parse_expense_date
)


def execute_write(query, values):

    connection = None
    cursor = None

    try:

        connection = get_workspace_connection()
        cursor = connection.cursor()

        cursor.execute(query, values)

        affected_rows = cursor.rowcount

        connection.commit()

        return affected_rows

    except mysql.connector.Error:

        if connection is not None:
            connection.rollback()

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def execute_read(query, values):

    connection = None
    cursor = None

    try:

        connection = get_workspace_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(query, values)

        return cursor.fetchall()

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

def is_user_expense_duplicate(user_id, expense):

    query = """
        SELECT EXISTS (
            SELECT 1
            FROM user_expenses
            WHERE user_id = %s
              AND expense_date = %s
              AND LOWER(TRIM(category)) = %s
              AND LOWER(TRIM(description)) = %s
              AND amount = %s
        ) AS is_duplicate
    """

    values = (
        user_id,
        parse_expense_date(validate_date(expense.date)),
        validate_category(expense.category),
        validate_description(expense.description).lower(),
        validate_amount(expense.amount)
    )

    rows = execute_read(query, values)

    return bool(rows[0]["is_duplicate"])
def insert_user_expense(user_id, expense):

    query = """
        INSERT INTO user_expenses
        (id, user_id, expense_date, category, description, amount)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    values = (
        expense.id,
        user_id,
        parse_expense_date(validate_date(expense.date)),
        validate_category(expense.category),
        validate_description(expense.description),
        validate_amount(expense.amount)
    )

    return execute_write(query, values)
def load_user_expenses(user_id):

    query = """
        SELECT id, expense_date, category, description, amount
        FROM user_expenses
        WHERE user_id = %s
        ORDER BY expense_date DESC, id
    """

    rows = execute_read(query, (user_id,))

    return [
        Expense.from_dict({
            "id": row["id"],
            "date": row["expense_date"].strftime("%d-%m-%Y"),
            "category": row["category"],
            "description": row["description"],
            "amount": row["amount"]
        })
        for row in rows
    ]
def update_user_expense(user_id, expense_id, new_amount):

    new_amount = validate_amount(new_amount)

    query = """
        UPDATE user_expenses
        SET amount = %s
        WHERE id = %s AND user_id = %s
    """

    values = (new_amount, expense_id, user_id)

    return execute_write(query, values)
def delete_user_expense(user_id, expense_id):

    query = """
        DELETE FROM user_expenses
        WHERE id = %s AND user_id = %s
    """

    values = (expense_id, user_id)

    return execute_write(query, values)