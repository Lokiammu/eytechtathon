from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from bson import ObjectId


class PyObjectId(ObjectId):
    """Custom ObjectId type for Pydantic"""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")


class GeoLocation(BaseModel):
    """GeoJSON Point for MongoDB geospatial queries"""
    type: str = "Point"
    coordinates: List[float]  # [longitude, latitude]

    class Config:
        json_schema_extra = {
            "example": {
                "type": "Point",
                "coordinates": [78.4867, 17.3850]
            }
        }


class Store(BaseModel):
    """Physical store location model"""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    store_name: str = Field(..., min_length=1, max_length=200)
    address: str
    pin_code: str = Field(..., pattern=r"^\d{6}$")
    location: GeoLocation
    manager_name: Optional[str] = None
    manager_contact: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


class StoreCreate(BaseModel):
    """Schema for creating a new store"""
    store_name: str
    address: str
    pin_code: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    manager_name: Optional[str] = None
    manager_contact: Optional[str] = None
