import unittest
from unittest.mock import Mock

from src.listing_api import handle_create_listing


class TestListingAPI(unittest.TestCase):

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

        self.create_item = Mock(
            return_value=(
                201,
                {
                    "success": True,
                    "id": 1
                }
            )
        )

    def handle(self, payload):
        return handle_create_listing(
            payload,
            self.allowed_categories,
            self.create_item
        )

    def test_valid_listing_returns_201(self):
        status, response = self.handle(
            self.valid_item
        )

        self.assertEqual(status, 201)
        self.assertTrue(response["success"])

        self.create_item.assert_called_once_with(
            self.valid_item
        )

    def test_invalid_listing_returns_400(self):
        self.valid_item["price"] = -500

        status, response = self.handle(
            self.valid_item
        )

        self.assertEqual(status, 400)
        self.assertFalse(response["success"])

        self.assertEqual(
            response["error"]["code"],
            "VALIDATION_ERROR"
        )

        self.assertIn(
            "price",
            response["error"]["details"]
        )

        self.create_item.assert_not_called()

    def test_invalid_body_returns_400(self):
        status, response = self.handle([])

        self.assertEqual(status, 400)

        self.assertIn(
            "body",
            response["error"]["details"]
        )

        self.create_item.assert_not_called()

    def test_normalizes_validated_input(self):
        self.valid_item["title"] = " Keyboard "
        self.valid_item["category"] = " electronics "

        status, response = self.handle(
            self.valid_item
        )

        self.assertEqual(status, 201)

        self.create_item.assert_called_once_with({
            "title": "Keyboard",
            "price": 500,
            "category": "electronics"
        })

    def test_preserves_service_error(self):
        self.create_item.return_value = (
            409,
            {
                "success": False,
                "error": {
                    "code": "CONFLICT"
                }
            }
        )

        status, response = self.handle(
            self.valid_item
        )

        self.assertEqual(status, 409)

        self.assertEqual(
            response["error"]["code"],
            "CONFLICT"
        )


if __name__ == "__main__":
    unittest.main()
