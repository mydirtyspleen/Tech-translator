from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str = Field(..., min_length=1)
    email: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class User(UserBase):
    id: int
    is_active: bool = True

class UserCreate(UserBase):
    password: str
