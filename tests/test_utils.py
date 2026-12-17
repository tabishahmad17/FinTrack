import unittest

from backend.utils import (
    validate_amount,
    validate_category,
    validate_description,
    validate_date
)


class TestValidation(unittest.TestCase):

    def test_valid_amount(self):
        self.assertEqual(validate_amount("500.25"), 500.25)

    def test_negative_amount(self):
        with self.assertRaises(ValueError):
            validate_amount("-500")

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            validate_amount("hello")

    def test_decimal_precision(self):
        with self.assertRaises(ValueError):
            validate_amount("500.123")

    def test_maximum_amount(self):
        with self.assertRaises(ValueError):
            validate_amount("10000000000")

    def test_category_standardization(self):
        self.assertEqual(validate_category(" FOOD "), "food")

    def test_empty_category(self):
        with self.assertRaises(ValueError):
            validate_category(" ")

    def test_valid_description(self):
        self.assertEqual(
            validate_description(" Pizza "), "Pizza"
        )

    def test_long_description(self):
        with self.assertRaises(ValueError):
            validate_description("a" * 256)

    def test_valid_date(self):
        self.assertEqual(
            validate_date("1-2-2026"), "01-02-2026"
        )

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            validate_date("31-02-2026")


if __name__ == "__main__":
    unittest.main()