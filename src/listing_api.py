import logging

from src.listing_validation import validate_listing


logger = logging.getLogger(__name__)


def handle_create_listing(
    payload,
    allowed_categories,
    create_item
):
    """Validate a listing request before creation.

    Authentication and authorization must be
    enforced by the calling API endpoint.

    Returns:
        A tuple containing HTTP status and response body.
    """

    errors = validate_listing(
        payload,
        allowed_categories
    )

    if errors:
        return 400, {
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid listing data.",
                "details": errors
            }
        }

    validated_item = {
        "title": payload["title"].strip(),
        "price": payload["price"],
        "category": payload["category"].strip()
    }

    # Handle unexpected item creation service failures
    try:
        return create_item(validated_item)

    except Exception:
        logger.error("Item creation service failed.")

        return 500, {
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "Unable to create item listing."
            }
        }
