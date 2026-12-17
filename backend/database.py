import os
from datetime import datetime
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv

from backend.models import Expense

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def get_connection():

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    return connection


def insert_expense(expense):

    connection = None
    cursor = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO expenses
            (id, expense_date, category, description, amount)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            expense.id,
            datetime.strptime(expense.date, "%d-%m-%Y").date(),
            expense.category,
            expense.description,
            expense.amount
        )

        cursor.execute(query, values)

        connection.commit()

    except mysql.connector.Error as e:

        if connection is not None:
            connection.rollback()

        print(f"Database error: {e}")

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

def load_expenses():

    connection = None
    cursor = None

    try:

        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM expenses")

        rows = cursor.fetchall()

        expenses = []

        for row in rows:

            expense = Expense.from_dict({
                "id": row["id"],
                "date": row["expense_date"].strftime("%d-%m-%Y"),
                "category": row["category"],
                "description": row["description"] or "",
                "amount": row["amount"]
            })

            expenses.append(expense)

        return expenses

    except mysql.connector.Error as e:

        print(f"Database error: {e}")

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()


def update_expense(expense_id, new_amount):

    connection = None
    cursor = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        query = """
            UPDATE expenses
            SET amount = %s
            WHERE id = %s
        """

        values = (new_amount, expense_id)

        cursor.execute(query, values)

        affected_rows = cursor.rowcount

        connection.commit()
        
        return affected_rows

    except mysql.connector.Error as e:

        if connection is not None:
            connection.rollback()

        print(f"Database error: {e}")

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()
def delete_expense(expense_id):

    connection = None
    cursor = None

    try:

        connection = get_connection()
        cursor = connection.cursor()

        query = """
            DELETE FROM expenses
            WHERE id = %s
        """

        values = (expense_id,)
       
        cursor.execute(query, values)

        affected_rows = cursor.rowcount

        connection.commit()

        return affected_rows

    except mysql.connector.Error as e:

        if connection is not None:
            connection.rollback()

        print(f"Database error: {e}")

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()