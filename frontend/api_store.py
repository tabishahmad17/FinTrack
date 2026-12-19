from decimal import Decimal

from backend.models import Expense

from frontend.api_client import (
    api_request,
    APIError
)


class APIStore:

    def __init__(self, token):

        self.token = token


    def request(self, method, endpoint, payload=None):

        return api_request(
            method,
            endpoint,
            token=self.token,
            payload=payload
        )


    # Expense Management

    def load_expenses(self):

        records = self.request("GET", "/expenses")

        return [
            Expense.from_dict(record)
            for record in records
        ]


    def insert_expense(self, expense, allow_duplicate=False):

        payload = expense.to_dict()

        payload.pop("id", None)

        payload["amount"] = str(expense.amount)

        payload["allow_duplicate"] = allow_duplicate

        self.request("POST", "/expenses", payload)

        return 1


    def update_expense(self, expense_id, new_amount):

        try:

            result = self.request(
                "PUT",
                f"/expenses/{expense_id}/amount",
                {"amount": str(new_amount)}
            )

            if result["message"] == "Amount unchanged":
                return 0

            return 1

        except APIError as e:

            if e.status_code == 404:
                return 0

            raise


    def delete_expense(self, expense_id):

        try:

            self.request(
                "DELETE",
                f"/expenses/{expense_id}"
            )

            return 1

        except APIError as e:

            if e.status_code == 404:
                return 0

            raise


    # Budget Management

    def load_budget(self):

        result = self.request("GET", "/budgets")

        return {
            month: Decimal(str(amount))
            for month, amount in result.items()
        }


    def save_monthly_budget(self, month, amount):

        self.request(
            "PUT",
            f"/budgets/{month}",
            {"amount": str(amount)}
        )


    def delete_monthly_budget(self, month):

        try:

            self.request(
                "DELETE",
                f"/budgets/{month}"
            )

            return 1

        except APIError as e:

            if e.status_code == 404:
                return 0

            raise


    # Financial Analytics

    def expense_statistics(self):

        result = self.request(
            "GET",
            "/analytics/statistics"
        )

        return {
            key: (
                value
                if key == "total_transactions" or value is None
                else Decimal(str(value))
            )
            for key, value in result.items()
        }


    def category_spending(self):

        result = self.request(
            "GET",
            "/analytics/category"
        )

        return {
            category: Decimal(str(amount))
            for category, amount in result.items()
        }


    def monthly_spending(self):

        result = self.request(
            "GET",
            "/analytics/monthly"
        )

        return {
            month: Decimal(str(amount))
            for month, amount in result.items()
        }


    def median_expense(self):

        result = self.request(
            "GET",
            "/analytics/median"
        )

        value = result["median"]

        return (
            Decimal(str(value))
            if value is not None
            else None
        )


    def mom_growth(self):

        results = self.request(
            "GET",
            "/analytics/growth"
        )

        for row in results:

            for key in [
                "current_spending",
                "previous_spending",
                "growth"
            ]:

                if row[key] is not None:

                    row[key] = Decimal(str(row[key]))

        return results
