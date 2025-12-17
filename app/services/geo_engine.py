from typing import Optional, List, Tuple
from math import radians, sin, cos, sqrt, atan2
from geopy.geocoders import Nominatim
from bson import ObjectId
from ..config import settings
from ..services.database import database


class GeoSpatialEngine:
    """Handles all geospatial operations for location-based inventory"""

    def __init__(self):
        self.geolocator = Nominatim(user_agent=settings.APP_NAME)

    def haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate distance between two points using Haversine formula
        Returns distance in kilometers
        """
        R = 6371.0  # Earth's radius in kilometers

        lat1_rad = radians(lat1)
        lon1_rad = radians(lon1)
        lat2_rad = radians(lat2)
        lon2_rad = radians(lon2)

        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad

        a = sin(dlat / 2) ** 2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2) ** 2
        c = 2 * atan2(sqrt(a), sqrt(1 - a))

        distance = R * c
        return round(distance, 2)

    async def pin_to_coordinates(self, pin_code: str) -> Optional[Tuple[float, float]]:
        """
        Convert Indian PIN code to latitude/longitude
        Returns (latitude, longitude) or None
        """
        try:
            # For Indian PIN codes, add "India" for better accuracy
            location = self.geolocator.geocode(f"{pin_code}, India")
            if location:
                return (location.latitude, location.longitude)
            return None
        except Exception as e:
            print(f"Error geocoding PIN {pin_code}: {e}")
            return None

    async def find_nearest_stores(
        self,
        latitude: float,
        longitude: float,
        radius_km: Optional[float] = None
    ) -> List[dict]:
        """
        Find stores near a given location using MongoDB geospatial query
        Returns list of stores sorted by distance
        """
        radius_km = radius_km or settings.DEFAULT_SEARCH_RADIUS_KM
        radius_meters = radius_km * 1000

        stores_collection = database.get_collection("stores")

        # MongoDB geospatial query using $near
        pipeline = [
            {
                "$geoNear": {
                    "near": {
                        "type": "Point",
                        "coordinates": [longitude, latitude]  # [lng, lat]
                    },
                    "distanceField": "distance",
                    "maxDistance": radius_meters,
                    "spherical": True,
                    "query": {"is_active": True}
                }
            },
            {
                "$addFields": {
                    "distance_km": {"$divide": ["$distance", 1000]}
                }
            },
            {
                "$project": {
                    "_id": 1,
                    "store_name": 1,
                    "address": 1,
                    "pin_code": 1,
                    "distance_km": 1,
                    "location": 1
                }
            }
        ]

        stores = []
        async for store in stores_collection.aggregate(pipeline):
            stores.append(store)

        return stores

    async def find_nearest_store_with_product(
        self,
        latitude: float,
        longitude: float,
        product_id: str,
        sku: str,
        radius_km: Optional[float] = None
    ) -> Optional[dict]:
        """
        Find the nearest store that has a specific product in stock
        Returns store with inventory details or None
        """
        radius_km = radius_km or settings.DEFAULT_SEARCH_RADIUS_KM

        # Step 1: Find nearby stores
        nearby_stores = await self.find_nearest_stores(latitude, longitude, radius_km)

        if not nearby_stores:
            return None

        # Step 2: Check inventory at these stores
        store_ids = [store["_id"] for store in nearby_stores]
        inventory_collection = database.get_collection("inventory")

        # Find inventory that matches product and has stock
        inventory_cursor = inventory_collection.find({
            "store_id": {"$in": store_ids},
            "product_id": ObjectId(product_id),
            "sku": sku,
            "quantity": {"$gt": 0}
        })

        inventories = await inventory_cursor.to_list(length=100)

        if not inventories:
            return None

        # Step 3: Match inventory to nearest store
        for store in nearby_stores:
            for inv in inventories:
                if inv["store_id"] == store["_id"]:
                    # Found the nearest store with this product
                    return {
                        "store_id": str(store["_id"]),
                        "store_name": store["store_name"],
                        "address": store["address"],
                        "distance_km": store["distance_km"],
                        "quantity": inv["quantity"],
                        "price": inv["price"]
                    }

        return None


# Global geo engine instance
geo_engine = GeoSpatialEngine()
