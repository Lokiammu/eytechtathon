from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import GEOSPHERE, ASCENDING
from ..config import settings


class Database:
    """MongoDB database connection and management"""

    client: AsyncIOMotorClient = None
    db: AsyncIOMotorDatabase = None

    async def connect_db(self):
        """Connect to MongoDB and create indexes"""
        self.client = AsyncIOMotorClient(settings.MONGODB_URL)
        self.db = self.client[settings.MONGODB_DB_NAME]

        # Create indexes for optimal performance
        await self._create_indexes()

        print(f"Connected to MongoDB: {settings.MONGODB_DB_NAME}")

    async def close_db(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            print("MongoDB connection closed")

    async def _create_indexes(self):
        """Create necessary indexes for collections"""

        # Stores: Geospatial index for location-based queries
        await self.db.stores.create_index([("location", GEOSPHERE)])
        await self.db.stores.create_index([("pin_code", ASCENDING)])

        # Products: Text index for search
        await self.db.products.create_index([("product_name", "text"), ("brand", "text"), ("tags", "text")])
        await self.db.products.create_index([("brand", ASCENDING), ("category", ASCENDING)])

        # Inventory: Compound index for store + product lookup
        await self.db.inventory.create_index([("store_id", ASCENDING), ("product_id", ASCENDING)])
        await self.db.inventory.create_index([("sku", ASCENDING)])

        # Orders: User and status indexes
        await self.db.orders.create_index([("user_id", ASCENDING)])
        await self.db.orders.create_index([("order_id", ASCENDING)], unique=True)
        await self.db.orders.create_index([("status", ASCENDING)])

        # Users: Phone number unique index
        await self.db.users.create_index([("phone_number", ASCENDING)], unique=True)

        # Sessions: Session ID and expiration
        await self.db.sessions.create_index([("session_id", ASCENDING)], unique=True)
        await self.db.sessions.create_index([("expires_at", ASCENDING)], expireAfterSeconds=0)  # TTL index
        await self.db.sessions.create_index([("user_id", ASCENDING)])

    def get_collection(self, collection_name: str):
        """Get a specific collection"""
        return self.db[collection_name]


# Global database instance
database = Database()
