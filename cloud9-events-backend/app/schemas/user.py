from pydantic import BaseModel, EmailStr
from datetime import datetime
from uuid import UUID
from typing import Optional
from app.schemas.enums import UserRole

class UserBase(BaseModel):
    name: Optional[str] = None
    email: EmailStr
    role: UserRole = UserRole.CLIENT

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None

class UserResponse(UserBase):
    user_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "user_id": "a0eebc99-9c0b-4ef6-bb6d-6bb9bd380a11",
                "name": "Mayank Sahu",
                "email": "admin@cloud9.events",
                "role": "client",
                "created_at": "2026-06-03T09:40:47"
            }
        }
