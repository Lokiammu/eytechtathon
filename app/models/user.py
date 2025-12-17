from typing import Optional
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from bson import ObjectId
from .store import PyObjectId


class User(BaseModel):
    """User/Customer model"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    phone_number: str = Field(..., pattern=r"^\+?[1-9]\d{9,14}$")
    email: Optional[EmailStr] = None
    name: Optional[str] = None

    # Location preferences
    default_pin_code: Optional[str] = None
    default_address: Optional[str] = None

    # Preferences
    preferred_language: str = "en"

    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class UserCreate(BaseModel):
    """Schema for creating/registering a user"""
    phone_number: str
    email: Optional[EmailStr] = None
    name: Optional[str] = None
