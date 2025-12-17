from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .store import PyObjectId


class Inventory(BaseModel):
    """Store-specific inventory (Product availability at each store)"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    store_id: PyObjectId
    product_id: PyObjectId
    sku: str  # Specific variant SKU
    quantity: int = Field(..., ge=0)
    price: float = Field(..., gt=0)  # Store-specific price (can differ from base price)
    reserved_quantity: int = Field(default=0, ge=0)  # Quantity in pending orders
    last_restocked: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class InventoryCreate(BaseModel):
    """Schema for adding inventory to a store"""
    store_id: str
    product_id: str
    sku: str
    quantity: int = Field(..., ge=0)
    price: float = Field(..., gt=0)


class InventoryUpdate(BaseModel):
    """Schema for updating inventory"""
    quantity: Optional[int] = Field(None, ge=0)
    price: Optional[float] = Field(None, gt=0)
    reserved_quantity: Optional[int] = Field(None, ge=0)
