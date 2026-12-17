import re

from app.ai.schemas import ExtractionResult
from app.ai.extractor import extract_amount


PAYMENT_KEYWORDS = re.compile(
    r"\b(pay|payment|bill|rent|fee|due|invoice|recharge|subscription)\b",
    re.IGNORECASE,
)


def normalize_extraction(
    result: ExtractionResult,
    original_text: str,
) -> ExtractionResult:
    """
    Apply deterministic business rules after LLM extraction.

    Preserve the LLM's classification unless the original
    message clearly indicates a payment obligation.
    """

    detected_amount = extract_amount(original_text)

    payment_intent = bool(
        PAYMENT_KEYWORDS.search(original_text)
    )

    for item in result.items:

        # Always preserve the original source text.
        item.source_text = original_text

        # Recover an amount if the LLM missed it.
        if item.amount is None and detected_amount is not None:
            item.amount = detected_amount
            item.currency = item.currency or "INR"

            # Extraction was incomplete.
            item.confidence = min(item.confidence, 0.85)

        # Only classify as a payment when payment intent exists.
        if item.amount is not None and payment_intent:
            item.type = "payment"

            if item.currency is None:
                item.currency = "INR"

            if item.priority == "low":
                item.priority = "high"

    return result