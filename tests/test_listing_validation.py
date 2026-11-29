import unittest

from src.listing_validation import validate_listing


class TestListingValidation(unittest.TestCase):

    def setUp(self):
        self.allowed_categories = {
            "electronics",
            "books",
            "clothing",
            "other"
        }

        self.valid_item = {
            "title": "Second-hand keyboard",
            "price": 500,
            "category": "electronics"
        }

    def validate(self, payload):
        return validate_listing(
            payload,
            self.allowed_categories
        )

    def test_valid_listing(self):
        errors = self.validate(self.valid_item)
        self.assertEqual(errors, {})

    def test_empty_title(self):
        self.valid_item["title"] = ""
        errors = self.validate(self.valid_item)
        self.assertIn("title", errors)

    def test_whitespace_title(self):
        self.valid_item["title"] = "   "
        errors = self.validate(self.valid_item)
        self.assertIn("title", errors)

    def test_title_too_long(self):
        self.valid_item["title"] = "A" * 101
        errors = self.validate(self.valid_item)
        self.assertIn("title", errors)

    def test_title_maximum_length(self):
        self.valid_item["title"] = "A" * 100
        errors = self.validate(self.valid_item)
        self.assertEqual(errors, {})

    def test_missing_title(self):
        del self.valid_item["title"]
        errors = self.validate(self.valid_item)
        self.assertIn("title", errors)

    def test_negative_price(self):
        self.valid_item["price"] = -100
        errors = self.validate(self.valid_item)
        self.assertIn("price", errors)

    def test_zero_price(self):
        self.valid_item["price"] = 0
        errors = self.validate(self.valid_item)
        self.assertEqual(errors, {})

    def test_non_numeric_price(self):
        self.valid_item["price"] = "invalid"
        errors = self.validate(self.valid_item)
        self.assertIn("price", errors)

    def test_boolean_price(self):
        self.valid_item["price"] = True
        errors = self.validate(self.valid_item)
        self.assertIn("price", errors)

    def test_infinite_price(self):
        self.valid_item["price"] = float("inf")
        errors = self.validate(self.valid_item)
        self.assertIn("price", errors)

    def test_nan_price(self):
        self.valid_item["price"] = float("nan")
        errors = self.validate(self.valid_item)
        self.assertIn("price", errors)

    def test_missing_price(self):
        del self.valid_item["price"]
        errors = self.validate(self.valid_item)
        self.assertIn("price", errors)

    def test_missing_category(self):
        del self.valid_item["category"]
        errors = self.validate(self.valid_item)
        self.assertIn("category", errors)

    def test_invalid_category(self):
        self.valid_item["category"] = "invalid"
        errors = self.validate(self.valid_item)
        self.assertIn("category", errors)

    def test_invalid_request_body(self):
        errors = self.validate([])
        self.assertIn("body", errors)

    def test_multiple_invalid_fields(self):
        errors = self.validate({
            "title": "",
            "price": -100,
            "category": "invalid"
        })

        self.assertIn("title", errors)
        self.assertIn("price", errors)
        self.assertIn("category", errors)


if __name__ == "__main__":
    unittest.main()
