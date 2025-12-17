from fastapi import APIRouter, HTTPException
from typing import List, Optional
from bson import ObjectId
from ...models.store import StoreCreate, Store, GeoLocation
from ...models.product import ProductCreate, Product
from ...models.inventory import InventoryCreate, Inventory
from ...services.database import database
from ...services.geo_engine import geo_engine


router = APIRouter(prefix="/inventory", tags=["Inventory Management"])


# STORE ENDPOINTS

@router.post("/stores/create")
async def create_store(store: StoreCreate):
    """
    Create a new physical store location
    Admin endpoint for registering stores in the network
    """
    stores_collection = database.get_collection("stores")

    # Create GeoJSON point
    location = GeoLocation(
        type="Point",
        coordinates=[store.longitude, store.latitude]  # [lng, lat]
    )

    store_doc = {
        "store_name": store.store_name,
        "address": store.address,
        "pin_code": store.pin_code,
        "location": location.model_dump(),
        "manager_name": store.manager_name,
        "manager_contact": store.manager_contact,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

    result = await stores_collection.insert_one(store_doc)

    return {
        "message": "Store created successfully",
        "store_id": str(result.inserted_id),
        "store_name": store.store_name
    }


@router.get("/stores/nearby")
async def get_nearby_stores(
    pin_code: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    radius_km: Optional[float] = 10.0
):
    """
    Find stores near a location (PIN code or coordinates)
    """
    if pin_code:
        coords = await geo_engine.pin_to_coordinates(pin_code)
        if not coords:
            raise HTTPException(status_code=400, detail="Invalid PIN code")
        latitude, longitude = coords

    if not latitude or not longitude:
        raise HTTPException(status_code=400, detail="Provide either PIN code or coordinates")

    stores = await geo_engine.find_nearest_stores(latitude, longitude, radius_km)

    return {
        "location": {"latitude": latitude, "longitude": longitude},
        "stores_found": len(stores),
        "stores": stores
    }


# PRODUCT ENDPOINTS

@router.post("/products/create")
async def create_product(product: ProductCreate):
    """
    Add a new product to the global catalog
    """
    products_collection = database.get_collection("products")

    from datetime import datetime

    product_doc = {
        **product.model_dump(),
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }

    result = await products_collection.insert_one(product_doc)

    return {
        "message": "Product created successfully",
        "product_id": str(result.inserted_id),
        "product_name": product.product_name
    }


@router.get("/products/search")
async def search_products(query: str, limit: int = 10):
    """
    Search products by name, brand, or tags
    """
    products_collection = database.get_collection("products")

    cursor = products_collection.find(
        {"$text": {"$search": query}, "is_active": True},
        {"score": {"$meta": "textScore"}}
    ).sort([("score", {"$meta": "textScore"})]).limit(limit)

    products = await cursor.to_list(length=limit)

    # Convert ObjectId to string
    for p in products:
        p["_id"] = str(p["_id"])

    return {"query": query, "results": len(products), "products": products}


# INVENTORY ENDPOINTS

@router.post("/inventory/add")
async def add_inventory(inventory: InventoryCreate):
    """
    Add or update inventory for a specific store
    Links a product to a store with quantity and price
    """
    inventory_collection = database.get_collection("inventory")

    from datetime import datetime

    # Check if inventory already exists for this store + product + SKU
    existing = await inventory_collection.find_one({
        "store_id": ObjectId(inventory.store_id),
        "product_id": ObjectId(inventory.product_id),
        "sku": inventory.sku
    })

    if existing:
        # Update existing inventory
        await inventory_collection.update_one(
            {"_id": existing["_id"]},
            {
                "$set": {
                    "quantity": inventory.quantity,
                    "price": inventory.price,
                    "last_restocked": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return {"message": "Inventory updated", "inventory_id": str(existing["_id"])}
    else:
        # Create new inventory entry
        inventory_doc = {
            "store_id": ObjectId(inventory.store_id),
            "product_id": ObjectId(inventory.product_id),
            "sku": inventory.sku,
            "quantity": inventory.quantity,
            "price": inventory.price,
            "reserved_quantity": 0,
            "last_restocked": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        result = await inventory_collection.insert_one(inventory_doc)
        return {"message": "Inventory added", "inventory_id": str(result.inserted_id)}


@router.get("/inventory/check-availability")
async def check_availability(
    product_id: str,
    sku: str,
    user_pin_code: Optional[str] = None,
    latitude: Optional[float] = None,
    longitude: Optional[float] = None
):
    """
    Core engine: Check if a product is available at nearby stores
    This is the key endpoint for location-based inventory
    """
    # Get coordinates
    if user_pin_code:
        coords = await geo_engine.pin_to_coordinates(user_pin_code)
        if not coords:
            raise HTTPException(status_code=400, detail="Invalid PIN code")
        latitude, longitude = coords

    if not latitude or not longitude:
        raise HTTPException(status_code=400, detail="Provide either PIN code or coordinates")

    # Find nearest store with this product
    result = await geo_engine.find_nearest_store_with_product(
        latitude, longitude, product_id, sku
    )

    if result:
        return {
            "available": True,
            "store": result
        }
    else:
        return {
            "available": False,
            "message": "Product not available at nearby stores"
        }
