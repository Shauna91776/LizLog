from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class IssueCreate(BaseModel):
    reference_number: str
    title: str
    description: str
    location: str
    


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