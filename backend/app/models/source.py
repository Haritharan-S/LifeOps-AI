from pydantic import BaseModel, Field


class CreateSourceRequest(BaseModel):
    text: str = Field(min_length=1)
