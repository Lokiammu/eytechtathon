"""
Script to add sample data to the database for testing
Run this after starting MongoDB
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime


async def add_sample_data():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["retail_chatbot"]

    print("Adding sample data to MongoDB...")

    # 1. Create Stores
    print("\n1. Creating stores...")
    stores = [
        {
            "store_name": "Hitech City Branch",
            "address": "Road No 36, Jubilee Hills, Hyderabad",
            "pin_code": "500033",
            "location": {
                "type": "Point",
                "coordinates": [78.3867, 17.4239]  # [longitude, latitude]
            },
            "manager_name": "Rajesh Kumar",
            "manager_contact": "+91-9876543210",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "store_name": "Banjara Hills Store",
            "address": "Banjara Hills Road, Hyderabad",
            "pin_code": "500034",
            "location": {
                "type": "Point",
                "coordinates": [78.4382, 17.4126]
            },
            "manager_name": "Priya Sharma",
            "manager_contact": "+91-9876543211",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "store_name": "Madhapur Outlet",
            "address": "Madhapur Main Road, Hyderabad",
            "pin_code": "500081",
            "location": {
                "type": "Point",
                "coordinates": [78.3907, 17.4485]
            },
            "manager_name": "Amit Verma",
            "manager_contact": "+91-9876543212",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]

    # Clear existing stores
    await db.stores.delete_many({})
    result = await db.stores.insert_many(stores)
    store_ids = result.inserted_ids
    print(f"   Created {len(store_ids)} stores")

    # 2. Create Products
    print("\n2. Creating products...")
    products = [
        {
            "product_name": "Nike Air Zoom Pegasus 40",
            "brand": "Nike",
            "category": "Running Shoes",
            "description": "Premium running shoes with responsive cushioning for long distances",
            "base_price": 8999.0,
            "variants": [
                {"size": "8", "color": "Black", "sku": "NIKE-ZOOM-BLK-8", "additional_price": 0},
                {"size": "9", "color": "Black", "sku": "NIKE-ZOOM-BLK-9", "additional_price": 0},
                {"size": "10", "color": "Black", "sku": "NIKE-ZOOM-BLK-10", "additional_price": 0},
                {"size": "9", "color": "White", "sku": "NIKE-ZOOM-WHT-9", "additional_price": 500},
            ],
            "image_urls": [],
            "tags": ["running", "sports", "nike", "athletic", "shoes"],
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "product_name": "Adidas Ultraboost 23",
            "brand": "Adidas",
            "category": "Running Shoes",
            "description": "Energy-returning running shoes with Boost technology",
            "base_price": 12999.0,
            "variants": [
                {"size": "8", "color": "Grey", "sku": "ADIDAS-ULTRA-GRY-8", "additional_price": 0},
                {"size": "9", "color": "Grey", "sku": "ADIDAS-ULTRA-GRY-9", "additional_price": 0},
                {"size": "10", "color": "Grey", "sku": "ADIDAS-ULTRA-GRY-10", "additional_price": 0},
            ],
            "image_urls": [],
            "tags": ["running", "sports", "adidas", "boost", "shoes"],
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "product_name": "Puma RS-X Sneakers",
            "brand": "Puma",
            "category": "Casual Shoes",
            "description": "Retro-inspired sneakers with bold design",
            "base_price": 6499.0,
            "variants": [
                {"size": "8", "color": "Red", "sku": "PUMA-RSX-RED-8", "additional_price": 0},
                {"size": "9", "color": "Red", "sku": "PUMA-RSX-RED-9", "additional_price": 0},
                {"size": "9", "color": "Blue", "sku": "PUMA-RSX-BLU-9", "additional_price": 0},
            ],
            "image_urls": [],
            "tags": ["casual", "sneakers", "puma", "lifestyle"],
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "product_name": "Apple iPhone 15 Pro",
            "brand": "Apple",
            "category": "Smartphones",
            "description": "Latest iPhone with A17 Pro chip and titanium design",
            "base_price": 134900.0,
            "variants": [
                {"size": "128GB", "color": "Natural Titanium", "sku": "IPHONE15-NAT-128", "additional_price": 0},
                {"size": "256GB", "color": "Natural Titanium", "sku": "IPHONE15-NAT-256", "additional_price": 10000},
                {"size": "128GB", "color": "Blue Titanium", "sku": "IPHONE15-BLU-128", "additional_price": 0},
            ],
            "image_urls": [],
            "tags": ["smartphone", "apple", "iphone", "mobile", "electronics"],
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]

    await db.products.delete_many({})
    result = await db.products.insert_many(products)
    product_ids = result.inserted_ids
    print(f"   Created {len(product_ids)} products")

    # 3. Create Inventory (Link products to stores)
    print("\n3. Creating inventory...")
    inventory_items = []

    # Nike shoes - available at all stores
    inventory_items.extend([
        # Hitech City
        {"store_id": store_ids[0], "product_id": product_ids[0], "sku": "NIKE-ZOOM-BLK-9", "quantity": 10, "price": 8999.0},
        {"store_id": store_ids[0], "product_id": product_ids[0], "sku": "NIKE-ZOOM-BLK-10", "quantity": 5, "price": 8999.0},
        # Banjara Hills
        {"store_id": store_ids[1], "product_id": product_ids[0], "sku": "NIKE-ZOOM-BLK-8", "quantity": 8, "price": 8999.0},
        {"store_id": store_ids[1], "product_id": product_ids[0], "sku": "NIKE-ZOOM-WHT-9", "quantity": 3, "price": 9499.0},
        # Madhapur
        {"store_id": store_ids[2], "product_id": product_ids[0], "sku": "NIKE-ZOOM-BLK-9", "quantity": 15, "price": 8799.0},
    ])

    # Adidas shoes
    inventory_items.extend([
        {"store_id": store_ids[0], "product_id": product_ids[1], "sku": "ADIDAS-ULTRA-GRY-9", "quantity": 7, "price": 12999.0},
        {"store_id": store_ids[2], "product_id": product_ids[1], "sku": "ADIDAS-ULTRA-GRY-10", "quantity": 4, "price": 12799.0},
    ])

    # Puma shoes
    inventory_items.extend([
        {"store_id": store_ids[1], "product_id": product_ids[2], "sku": "PUMA-RSX-RED-9", "quantity": 12, "price": 6499.0},
        {"store_id": store_ids[2], "product_id": product_ids[2], "sku": "PUMA-RSX-BLU-9", "quantity": 6, "price": 6299.0},
    ])

    # iPhone - limited stores
    inventory_items.extend([
        {"store_id": store_ids[0], "product_id": product_ids[3], "sku": "IPHONE15-NAT-128", "quantity": 2, "price": 134900.0},
        {"store_id": store_ids[1], "product_id": product_ids[3], "sku": "IPHONE15-BLU-128", "quantity": 1, "price": 134900.0},
    ])

    # Add timestamps
    for item in inventory_items:
        item.update({
            "reserved_quantity": 0,
            "last_restocked": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        })

    await db.inventory.delete_many({})
    await db.inventory.insert_many(inventory_items)
    print(f"   Created {len(inventory_items)} inventory items")

    # 4. Create indexes
    print("\n4. Creating indexes...")
    await db.stores.create_index([("location", "2dsphere")])
    await db.stores.create_index([("pin_code", 1)])
    await db.products.create_index([("product_name", "text"), ("brand", "text"), ("tags", "text")])
    await db.inventory.create_index([("store_id", 1), ("product_id", 1)])
    print("   Indexes created")

    print("\n=== Sample data added successfully! ===")
    print("\nSummary:")
    print(f"  - {len(stores)} stores")
    print(f"  - {len(products)} products")
    print(f"  - {len(inventory_items)} inventory items")
    print("\nStores created:")
    for store in stores:
        print(f"  - {store['store_name']} (PIN: {store['pin_code']})")

    client.close()


if __name__ == "__main__":
    asyncio.run(add_sample_data())
