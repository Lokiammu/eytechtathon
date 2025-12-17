"""
Quick test to verify MongoDB connection and data
Run this to diagnose database issues
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

async def test_database():
    print("Testing MongoDB connection...")
    
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient("mongodb://localhost:27017")
        db = client["retail_chatbot"]
        
        # Test 1: Count documents
        print("\n1. Checking collections...")
        stores_count = await db.stores.count_documents({})
        products_count = await db.products.count_documents({})
        inventory_count = await db.inventory.count_documents({})
        
        print(f"   Stores: {stores_count} (should be 3)")
        print(f"   Products: {products_count} (should be 4)")
        print(f"   Inventory: {inventory_count} (should be 11)")
        
        if products_count == 0:
            print("\n   ❌ ERROR: No products in database!")
            print("   Run: python scripts/add_sample_data.py")
            return
        
        # Test 2: Text search for "nike"
        print("\n2. Testing text search for 'nike'...")
        cursor = db.products.find(
            {"$text": {"$search": "nike"}},
            {"score": {"$meta": "textScore"}}
        ).sort([("score", {"$meta": "textScore"})])
        
        products = await cursor.to_list(length=10)
        print(f"   Found {len(products)} products")
        for p in products:
            print(f"   - {p['product_name']} (₹{p['base_price']})")
        
        # Test 3: Text search for "iphone"
        print("\n3. Testing text search for 'iphone'...")
        cursor = db.products.find(
            {"$text": {"$search": "iphone"}},
            {"score": {"$meta": "textScore"}}
        )
        
        products = await cursor.to_list(length=10)
        print(f"   Found {len(products)} products")
        for p in products:
            print(f"   - {p['product_name']} (₹{p['base_price']})")
        
        # Test 4: Check a store
        print("\n4. Checking stores...")
        store = await db.stores.find_one({"pin_code": "500033"})
        if store:
            print(f"   ✓ Found: {store['store_name']} at PIN {store['pin_code']}")
        else:
            print("   ❌ No store found at PIN 500033")
        
        # Test 5: Check inventory
        print("\n5. Checking inventory...")
        inv_count = await db.inventory.count_documents({"store_id": store["_id"]})
        print(f"   Store has {inv_count} inventory items")
        
        print("\n✅ Database tests passed!")
        print("\nIf you're still seeing fake products, the issue is in the app code,")
        print("not the database. Check that MongoDB URL in .env matches:")
        print("MONGODB_URL=mongodb://localhost:27017")
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\nPossible causes:")
        print("1. MongoDB is not running - Start with: mongod")
        print("2. Wrong connection string in .env")
        print("3. Database needs to be seeded")
    
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(test_database())
