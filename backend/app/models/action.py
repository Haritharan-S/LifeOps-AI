from datetime import date, datetime
from decimal import Decimal
from typing import Literal, Optional

from pydantic import BaseModel


class ApproveAction(BaseModel):
    source_id: int

    type: Literal[
        "task",
        "event",
        "payment",
        "reminder"
    ]

    title: str
    description: Optional[str] = None

    deadline: Optional[date] = None

    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

    amount: Optional[Decimal] = None
    currency: Optional[str] = None

    priority: Literal[
        "low",
        "medium",
        "high"
    ] = "medium"
