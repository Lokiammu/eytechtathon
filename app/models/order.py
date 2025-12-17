from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum
from bson import ObjectId
from .store import PyObjectId


class OrderStatus(str, Enum):
    """Order lifecycle stages"""
    PENDING = "pending"
    PAYMENT_INITIATED = "payment_initiated"
    PAYMENT_COMPLETED = "payment_completed"
    CONFIRMED = "confirmed"
    PACKAGING = "packaging"
    SHIPPED = "shipped"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    RETURN_INITIATED = "return_initiated"
    RETURN_COMPLETED = "return_completed"
    CANCELLED = "cancelled"


class OrderItem(BaseModel):
    """Individual item in an order"""
    product_id: PyObjectId
    product_name: str
    sku: str
    quantity: int = Field(..., gt=0)
    unit_price: float
    total_price: float


class Order(BaseModel):
    """Customer order model"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    order_id: str = Field(..., description="Human-readable order ID like #ORD-998")
    user_id: PyObjectId
    store_id: PyObjectId

    items: List[OrderItem]
    subtotal: float
    discount: float = 0.0
    total_amount: float

    # Payment
    payment_method: Optional[str] = None  # "razorpay", "card", "upi"
    payment_id: Optional[str] = None
    payment_link: Optional[str] = None
    offer_applied: Optional[str] = None  # e.g., "10% HDFC discount"

    # Delivery
    delivery_address: str
    delivery_pin_code: str

    # Status tracking
    status: OrderStatus = OrderStatus.PENDING
    status_history: List[dict] = []

    # Return handling
    return_reason: Optional[str] = None
    return_initiated_at: Optional[datetime] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        use_enum_values = True


class OrderCreate(BaseModel):
    """Schema for creating an order"""
    user_id: str
    store_id: str
    items: List[OrderItem]
    delivery_address: str
    delivery_pin_code: str
    offer_applied: Optional[str] = None
