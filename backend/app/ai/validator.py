from app.ai.schemas import ExtractedItem


def validate_item(item: ExtractedItem) -> list[str]:
    errors = []

    # Title validation
    if not item.title.strip():
        errors.append("Title is required")

    # Event validation
    if item.type == "event":
        if item.start_time is None:
            errors.append("Event requires start_time")

    # Reminder validation
    if item.type == "reminder":
        if item.start_time is None:
            errors.append("Reminder requires start_time")

    # Payment validation
    if item.type == "payment":
        if item.amount is None:
            errors.append("Payment requires an amount")
        elif item.amount <= 0:
            errors.append("Payment amount must be greater than zero")

    # Time consistency
    if (
        item.start_time is not None
        and item.end_time is not None
        and item.end_time < item.start_time
    ):
        errors.append("End time cannot be earlier than start time")

    return errors