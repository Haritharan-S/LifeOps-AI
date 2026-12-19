import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.ai.schemas import ExtractionResult
from app.ai.extractor import extract_amount


INDIA_TZ = ZoneInfo("Asia/Kolkata")

PAYMENT_KEYWORDS = re.compile(
    r"\b(pay|payment|bill|rent|fee|due|invoice|recharge|subscription)\b",
    re.IGNORECASE,
)

REMINDER_KEYWORDS = re.compile(
    r"\b(remind me|reminder|don't forget|do not forget)\b",
    re.IGNORECASE,
)

DATE_INTENTION_PATTERN = re.compile(
    r"\b("
    r"today|tomorrow|tonight|"
    r"monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
    r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|"
    r"nov(?:ember)?|dec(?:ember)?|"
    r"next\s+(?:week|month|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|"
    r"this\s+(?:week|weekend|month|evening|afternoon|morning)|"
    r"due|deadline"
    r")\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b",
    re.IGNORECASE,
)


def extract_relative_date(text: str):
    """Extract simple today/tomorrow dates in IST."""

    text_lower = text.lower()

    if "tomorrow" in text_lower:
        return datetime.now(INDIA_TZ).date() + timedelta(days=1)
    if "today" in text_lower:
        return datetime.now(INDIA_TZ).date()
    return None


def extract_reminder_time(text: str):
    """Extract simple today/tomorrow reminder times in IST."""

    text_lower = text.lower()

    if "tomorrow" in text_lower:
        target_date = datetime.now(INDIA_TZ).date() + timedelta(days=1)
    elif "today" in text_lower:
        target_date = datetime.now(INDIA_TZ).date()
    else:
        return None

    match = re.search(
        r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b",
        text_lower,
    )

    if not match:
        return None

    hour = int(match.group(1))
    minute = int(match.group(2) or 0)
    period = match.group(3)

    if period == "pm" and hour != 12:
        hour += 12
    elif period == "am" and hour == 12:
        hour = 0

    if hour > 23 or minute > 59:
        return None

    return datetime(
        target_date.year,
        target_date.month,
        target_date.day,
        hour,
        minute,
    )


def normalize_extraction(
    result: ExtractionResult,
    original_text: str,
) -> ExtractionResult:

    is_reminder_request = bool(REMINDER_KEYWORDS.search(original_text))
    reminder_time = (
        extract_reminder_time(original_text)
        if is_reminder_request
        else None
    )

    for item in result.items:
        item.source_text = original_text

        item_text = f"{item.title} {item.description or ''}"

        is_payment = (
            item.type == "payment"
            or bool(PAYMENT_KEYWORDS.search(item_text))
        )

        if is_payment:
            item.type = "payment"

            if item.amount is None:
                amount = extract_amount(original_text)

                if amount is not None:
                    item.amount = amount
                    item.confidence = max(item.confidence, 0.5)

            if item.amount is not None:
                item.currency = item.currency or "INR"

            if item.priority == "low":
                item.priority = "high"

        elif is_reminder_request:
            item.type = "reminder"

            if reminder_time is not None:
                item.start_time = reminder_time

            item.amount = None
            item.currency = None

        else:
            if item.type == "reminder":
                item.type = "task"

                if item.deadline is None and DATE_INTENTION_PATTERN.search(
                    original_text
                ):
                    if item.start_time is not None:
                        item.deadline = item.start_time.date()
                    else:
                        item.deadline = extract_relative_date(original_text)

                item.start_time = None
                item.end_time = None

            item.amount = None
            item.currency = None

    return result