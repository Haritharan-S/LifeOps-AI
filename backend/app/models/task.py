from pydantic import BaseModel
from datetime import date
from typing import Optional


class Task(BaseModel):
    id: Optional[int] = None
    title: str
    description: Optional[str] = None
    deadline: Optional[date] = None
    priority: str = "medium"
    status: str = "pending"
