from pydantic import BaseModel
from typing import Optional
from datetime import datetime



# what you SEND when creating a user
class UserCreate(BaseModel):
    name: str
    email: str
    password: str


# what you RETURN to frontend
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime
    role: str

    class Config:
        from_attributes = True