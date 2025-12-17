from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId
from .store import PyObjectId


class ProductVariant(BaseModel):
    """Product variant (Size, Color, etc.)"""
    size: Optional[str] = None
    color: Optional[str] = None
    sku: str = Field(..., description="Stock Keeping Unit")
    additional_price: float = 0.0


class Product(BaseModel):
    """Global product catalog model"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    product_name: str = Field(..., min_length=1, max_length=300)
    brand: str
    category: str
    description: Optional[str] = None
    base_price: float = Field(..., gt=0)
    variants: List[ProductVariant] = []
    image_urls: List[str] = []
    tags: List[str] = []
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class ProductCreate(BaseModel):
    """Schema for creating a new product"""
    product_name: str
    brand: str
    category: str
    description: Optional[str] = None
    base_price: float
    variants: List[ProductVariant] = []
    image_urls: List[str] = []
    tags: List[str] = []
