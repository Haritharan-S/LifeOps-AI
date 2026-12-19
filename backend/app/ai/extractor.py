import re
from datetime import datetime
from decimal import Decimal

from app.ai.schemas import ExtractionResult


def extract_amount(text: str) -> Decimal | None:
    """
    Extract a simple INR amount such as:
    ₹1248
    ₹1,248.50
    Rs 1248
    Rs. 1,248.50
    """

    pattern = r"(?:₹|rs\.?\s*|inr\s*)([\d,]+(?:\.\d{1,2})?)|([\d,]+(?:\.\d{1,2})?)\s*rupees"
    match = re.search(pattern, text, re.IGNORECASE)

    if not match:
        return None

    amount_text = (match.group(1) or match.group(2)).replace(",", "")

    return Decimal(amount_text)


def extract_actions(text: str) -> ExtractionResult:
    """
    Temporary deterministic extraction engine.

    This imitates the contract that our future LLM
    will implement.
    """

    text_lower = text.lower()

    items = []

    # -------------------------
    # Payment detection
    # -------------------------

    if "bill" in text_lower or "payment" in text_lower:

        amount = extract_amount(text)

        items.append({
            "type": "payment",
            "title": "Pay bill",
            "description": text,
            "amount": amount,
            "currency": "INR" if amount else None,
            "priority": "high",
            "confidence": 0.90,
            "source_text": text,
        })

    # -------------------------
    # Event detection
    # -------------------------

    if "meeting" in text_lower or "appointment" in text_lower:

        items.append({
            "type": "event",
            "title": "Attend meeting or appointment",
            "description": text,
            "priority": "medium",
            "confidence": 0.85,
            "source_text": text,
        })

    # -------------------------
    # Task detection
    # -------------------------

    if any(word in text_lower for word in [
    "submit", "bring", "complete", "remind",
    "assignment", "homework", "finish"
]):

        items.append({
            "type": "task",
            "title": "Complete required task",
            "description": text,
            "priority": "high",
            "confidence": 0.80,
            "source_text": text,
        })

    # -------------------------
    # Fallback
    # -------------------------

    if not items:

        items.append({
            "type": "task",
            "title": "Review this information",
            "description": text,
            "priority": "medium",
            "confidence": 0.40,
            "source_text": text,
        })

    return ExtractionResult(items=items)