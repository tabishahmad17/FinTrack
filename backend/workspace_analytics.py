from backend.workspace_expenses import execute_read


def sql_total_spending(user_id):

    query = """
        SELECT COALESCE(SUM(amount), 0) AS total
        FROM user_expenses
        WHERE user_id = %s
    """

    result = execute_read(query, (user_id,))

    return result[0]["total"]
def sql_category_spending(user_id):

    query = """
        SELECT category, SUM(amount) AS total
        FROM user_expenses
        WHERE user_id = %s
        GROUP BY category
        ORDER BY total DESC
    """

    results = execute_read(query, (user_id,))

    return {
        row["category"]: row["total"]
        for row in results
    }
def sql_monthly_spending(user_id):

    query = """
        SELECT
            DATE_FORMAT(expense_date, '%Y-%m') AS month,
            SUM(amount) AS total
        FROM user_expenses
        WHERE user_id = %s
        GROUP BY month
        ORDER BY month
    """

    results = execute_read(query, (user_id,))

    return {
        row["month"]: row["total"]
        for row in results
    }
def sql_expense_statistics(user_id):

    query = """
        SELECT
            COUNT(*) AS total_transactions,
            COALESCE(SUM(amount), 0) AS total_spending,
            AVG(amount) AS average_expense,
            MAX(amount) AS highest_expense,
            MIN(amount) AS lowest_expense,
            MAX(amount) - MIN(amount) AS spending_range
        FROM user_expenses
        WHERE user_id = %s
    """

    result = execute_read(query, (user_id,))

    return result[0]
def sql_median_expense(user_id):

    query = """
        WITH ranked_expenses AS (

            SELECT
                amount,

                ROW_NUMBER() OVER (
                    ORDER BY amount
                ) AS row_num,

                COUNT(*) OVER () AS total_rows

            FROM user_expenses

            WHERE user_id = %s
        )

        SELECT AVG(amount) AS median

        FROM ranked_expenses

        WHERE row_num IN (
            FLOOR((total_rows + 1) / 2),
            FLOOR((total_rows + 2) / 2)
        )
    """

    result = execute_read(query, (user_id,))

    return result[0]["median"]

def sql_mom_growth(user_id):

    query = """
        WITH monthly_spending AS (

            SELECT
                CAST(
                    DATE_FORMAT(expense_date, '%Y-%m-01')
                    AS DATE
                ) AS month_start,

                SUM(amount) AS total

            FROM user_expenses

            WHERE user_id = %s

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
            DATE_FORMAT(month_start, '%Y-%m') AS current_month,
            DATE_FORMAT(previous_month, '%Y-%m') AS previous_month,

            total AS current_spending,

            previous_total AS previous_spending,

            CASE

                WHEN previous_total = 0 THEN NULL

                WHEN TIMESTAMPDIFF(
                    MONTH, previous_month, month_start
                ) != 1 THEN NULL

                ELSE ROUND(
                    ((total - previous_total)
                    / previous_total) * 100, 2
                )

            END AS growth

        FROM previous_spending

        WHERE previous_month IS NOT NULL

        ORDER BY month_start
    """

    return execute_read(query, (user_id,))