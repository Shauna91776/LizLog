from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime


class IssueCreate(BaseModel):
    reference_number: str
    title: str
    description: str
    location: str

    @field_validator("reference_number", "title", "description", "location")
    @classmethod
    def validate_required_fields(cls, value):
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty")

        return value


class IssueResponse(BaseModel):
    id: int
    reference_number: str
    title: str
    description: str
    location: str
    status: str
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class IssueUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    status: Optional[str] = None

    @field_validator("title", "description", "location", "status")
    @classmethod
    def validate_optional_fields(cls, value):
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty")

        return value
