from datetime import date, datetime
from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel, Field

from pydantic import BaseModel, Field, field_validator

ActionType = Literal[
    "task",
    "event",
    "payment",
    "reminder"
]

Priority = Literal[
    "low",
    "medium",
    "high"
]


class ExtractedItem(BaseModel):
    type: ActionType

    title: str = Field(min_length=1)

    description: Optional[str] = None

    deadline: Optional[date] = None

    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

    amount: Optional[Decimal] = None

    currency: Optional[str] = None

    priority: Priority = "medium"

    confidence: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0
    )

    source_text: Optional[str] = None

    @field_validator(
        "deadline",
        "start_time",
        "end_time",
        "amount",
        mode="before",
    )
    @classmethod
    def convert_null_string(cls, value):
        if isinstance(value, str) and value.strip().lower() == "null":
            return None

        return value

class ExtractionResult(BaseModel):
    items: list[ExtractedItem]