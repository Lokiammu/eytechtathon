from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime, timedelta
from bson import ObjectId
from .store import PyObjectId
from ..config import settings


class CartItem(BaseModel):
    """Item in the user's cart during conversation"""
    product_id: str
    product_name: str
    brand: str
    sku: str
    size: Optional[str] = None
    color: Optional[str] = None
    quantity: int = 1
    unit_price: float
    store_id: str
    store_name: str


class ConversationMessage(BaseModel):
    """Single message in the conversation history"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Session(BaseModel):
    """Session model for maintaining conversation state (MongoDB-based)"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    session_id: str = Field(..., description="Unique session identifier")
    user_id: Optional[PyObjectId] = None

    # Location context
    user_pin_code: Optional[str] = None
    user_latitude: Optional[float] = None
    user_longitude: Optional[float] = None
    nearest_store_id: Optional[PyObjectId] = None
    nearest_store_name: Optional[str] = None

    # Conversation context
    current_intent: Optional[str] = None  # "discovery", "tracking", "return", etc.
    conversation_history: List[ConversationMessage] = []

    # Shopping cart
    cart: List[CartItem] = []

    # Contextual memory (for remembering things like "Nike Size 10")
    context_memory: Dict[str, Any] = {}

    # Session metadata
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_active: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime = Field(
        default_factory=lambda: datetime.utcnow() + timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
    )

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class SessionCreate(BaseModel):
    """Schema for creating a new session"""
    session_id: str
    user_id: Optional[str] = None


class SessionUpdate(BaseModel):
    """Schema for updating session state"""
    user_pin_code: Optional[str] = None
    user_latitude: Optional[float] = None
    user_longitude: Optional[float] = None
    nearest_store_id: Optional[str] = None
    nearest_store_name: Optional[str] = None
    current_intent: Optional[str] = None
    cart: Optional[List[CartItem]] = None
    context_memory: Optional[Dict[str, Any]] = None
