from src.listing_validation import validate_listing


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

    # Reject invalid input before item creation
    if errors:
        return 400, {
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid listing data.",
                "details": errors
            }
        }

    # Normalize validated input
    validated_item = {
        "title": payload["title"].strip(),
        "price": payload["price"],
        "category": payload["category"].strip()
    }

    # Delegate creation to the existing service
    return create_item(validated_item)
