import unittest
from unittest.mock import patch

from frontend.api_store import APIStore
from frontend.api_client import APIError


class TestAPIStoreBudgetDeletion(unittest.TestCase):
    @patch("frontend.api_store.api_request")
    def test_delete_uses_authenticated_month_endpoint(self, request):
        self.assertEqual(APIStore("test-token").delete_monthly_budget("2026-12"), 1)
        request.assert_called_once_with(
            "DELETE", "/budgets/2026-12", token="test-token", payload=None
        )

    @patch("frontend.api_store.api_request")
    def test_missing_budget_returns_zero(self, request):
        request.side_effect = APIError("Budget not found", 404)
        self.assertEqual(APIStore("test-token").delete_monthly_budget("2026-12"), 0)

    @patch("frontend.api_store.api_request")
    def test_auth_and_server_errors_propagate(self, request):
        for status in (401, 503):
            with self.subTest(status=status):
                request.side_effect = APIError("Request failed", status)
                with self.assertRaises(APIError) as exc:
                    APIStore("test-token").delete_monthly_budget("2026-12")
                self.assertEqual(exc.exception.status_code, status)
