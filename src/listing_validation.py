import math

MAX_TITLE_LENGTH = 100


def validate_listing(
    payload,
    allowed_categories,
    max_title_length=MAX_TITLE_LENGTH
):
    """Validate input for a new item listing.

    Returns a dictionary of validation errors.
    An empty dictionary indicates valid input.
    """

    errors = {}

    # Validate request body
    if not isinstance(payload, dict):
        return {
            "body": "Request body must be a JSON object."
        }

    # Validate title
    title = payload.get("title")

    if not isinstance(title, str) or not title.strip():
        errors["title"] = (
            "Title must be a non-empty string."
        )

    elif len(title.strip()) > max_title_length:
        errors["title"] = (
            f"Title must not exceed "
            f"{max_title_length} characters."
        )

    # Validate price
    price = payload.get("price")

    if isinstance(price, bool) or not isinstance(
        price, (int, float)
    ):
        errors["price"] = (
            "Price must be a valid number."
        )

    elif isinstance(price, float) and not math.isfinite(
        price
    ):
        errors["price"] = (
            "Price must be a finite number."
        )

    elif price < 0:
        errors["price"] = (
            "Price must not be negative."
        )

    # Validate category
    category = payload.get("category")

    if not isinstance(category, str) or not category.strip():
        errors["category"] = (
            "Category is required."
        )

    elif category.strip() not in allowed_categories:
        errors["category"] = (
            "Invalid item category."
        )

    return errors
