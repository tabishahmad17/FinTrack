from backend.database import get_connection
    
def execute_query(query):

    connection = None
    cursor = None

    try:

        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

def sql_total_spending():

    query = """
        SELECT COALESCE(SUM(amount), 0) AS total
        FROM expenses
    """

    result = execute_query(query)

    return result[0]["total"]

def sql_category_spending():

    query = """
        SELECT
            LOWER(TRIM(category)) AS category,
            SUM(amount) AS total
        FROM expenses
        GROUP BY LOWER(TRIM(category))
        ORDER BY total DESC
    """

    results = execute_query(query)

    return {
        row["category"]: row["total"]
        for row in results
    }

def sql_monthly_spending():

    query = """
        SELECT
            DATE_FORMAT(expense_date, '%Y-%m') AS month,
            SUM(amount) AS total
        FROM expenses
        GROUP BY DATE_FORMAT(expense_date, '%Y-%m')
        ORDER BY month
    """

    results = execute_query(query)

    return {
        row["month"]: row["total"]
        for row in results
    }
def sql_expense_statistics():

    query = """
        SELECT
            COUNT(*) AS total_transactions,
            COALESCE(SUM(amount), 0) AS total_spending,
            AVG(amount) AS average_expense,
            MAX(amount) AS highest_expense,
            MIN(amount) AS lowest_expense,
            MAX(amount) - MIN(amount) AS spending_range
        FROM expenses
    """

    result = execute_query(query)

    return result[0]

def sql_median_expense():

    query = """
        WITH ranked_expenses AS (

            SELECT
                amount,
                ROW_NUMBER() OVER (
                    ORDER BY amount
                ) AS row_num,

                COUNT(*) OVER () AS total_rows

            FROM expenses
        )

        SELECT AVG(amount) AS median

        FROM ranked_expenses

        WHERE row_num IN (
            FLOOR((total_rows + 1) / 2),
            FLOOR((total_rows + 2) / 2)
        )
    """

    result = execute_query(query)

    return result[0]["median"]

def sql_mom_growth():

    query = """
        WITH monthly_spending AS (

            SELECT
                CAST(
                    DATE_FORMAT(expense_date, '%Y-%m-01')
                    AS DATE
                ) AS month_start,

                SUM(amount) AS total

            FROM expenses

            GROUP BY month_start
        ),

        previous_spending AS (

            SELECT
                month_start,
                total,

                LAG(month_start) OVER (
                    ORDER BY month_start
                ) AS previous_month,

                LAG(total) OVER (
                    ORDER BY month_start
                ) AS previous_total

            FROM monthly_spending
        )

        SELECT
            DATE_FORMAT(month_start, '%Y-%m')
                AS current_month,

            DATE_FORMAT(previous_month, '%Y-%m')
                AS previous_month,

            total AS current_spending,

            previous_total AS previous_spending,

            CASE

                WHEN previous_total IS NULL THEN NULL

                WHEN previous_total = 0 THEN NULL

                WHEN TIMESTAMPDIFF(
                    MONTH, previous_month, month_start
                ) != 1 THEN NULL

                ELSE ROUND(
                    (CAST(total - previous_total AS DECIMAL(38, 16))
                    * 100 / previous_total), 2
                )

            END AS growth

        FROM previous_spending

        WHERE previous_month IS NOT NULL

        ORDER BY month_start
    """

    return execute_query(query)