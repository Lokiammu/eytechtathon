from typing import Dict, Any, List
from bson import ObjectId
from ...services.database import database
from ...services.llm_provider import llm_provider
from ...services.geo_engine import geo_engine
from ..state import AgentState
import os


class SalesNode:
    """Handles product discovery, search, and sales conversations"""

    async def execute(self, state: AgentState) -> Dict[str, Any]:
        """
        Handle product search and recommendations
        DATABASE-ONLY - NO LLM HALLUCINATIONS
        """
        updates = {}

        # Extract context memory for product details
        context_memory = state.get("context_memory", {})
        user_message_lower = state["user_message"].lower()

        # DEBUG: Print state
        print(f"\n=== SALES NODE DEBUG ===")
        print(f"User message: {state['user_message']}")
        print(f"PIN code: {state.get('user_pin_code')}")
        print(f"Latitude: {state.get('user_latitude')}")
        print(f"Longitude: {state.get('user_longitude')}")

        # Check if user wants to buy/checkout and we have product results
        checkout_keywords = ["buy", "purchase", "add to cart", "checkout", "yes buy", "i'll take it", "take"]
        has_products = state.get("product_search_results") and len(state.get("product_search_results", [])) > 0
        
        if any(keyword in user_message_lower for keyword in checkout_keywords) and has_products:
            # User wants to buy - route to transaction
            updates["next_action"] = "transaction"
            print("User wants to checkout - routing to transaction")
            return updates

        # Check if user has location
        if not state.get("user_latitude") or not state.get("user_longitude"):
            bot_response = (
                "I need to know your location first to check product availability. "
                "Please share your PIN code so I can find stores near you."
            )
            updates["bot_response"] = bot_response
            updates["next_action"] = "await_location"
            print("No location - asking for PIN")
            return updates

        # Search for products based on user's message
        print(f"Searching database for: {state['user_message']}")
        products = await self._search_products(state["user_message"])
        print(f"Found {len(products)} products in database")
        if products:
            print(f"Products: {[p.get('product_name') for p in products]}")

        bot_response = ""
        
        if products:
            print("Checking inventory at nearest store...")
            # Check inventory at user's nearest store
            products_with_inventory = await self._enrich_with_inventory(
                products,
                state["user_latitude"],
                state["user_longitude"]
            )
            print(f"Products with inventory: {len(products_with_inventory)}")
            
            if products_with_inventory:
                # We have products to show - format them nicely
                updates["product_search_results"] = products_with_inventory
                bot_response = self._format_product_results(products_with_inventory)
                print(f"✓ Showing {len(products_with_inventory)} products from database")
            else:
                # Products exist but not in stock nearby
                bot_response = (
                    f"I found some products matching '{state['user_message']}' in our catalog, "
                    f"but they're currently not available at {state.get('nearest_store_name', 'your nearest store')}. "
                    "\n\nWould you like to search for something else?"
                )
                print("Products found in catalog but not in stock nearby")
        else:
            # No products found in database
            bot_response = (
                f"I couldn't find any products matching '{state['user_message']}' in our database. "
                "\n\nWe have Nike, Adidas, Puma shoes and iPhones available. "
                "Try searching for:\n- Nike shoes\n- Adidas running\n- Puma sneakers\n- iPhone"
            )
            print("No products found in database for this search")

        # Save context memory (product mentions, sizes, etc)
        self._update_context_memory(context_memory, state["user_message"])
        updates["context_memory"] = context_memory
        updates["bot_response"] = bot_response
        updates["next_action"] = "await_user_choice"

        return updates

    async def _search_products(self, query: str) -> List[Dict]:
        """Search products using text search"""
        products_collection = database.get_collection("products")

        # MongoDB text search
        cursor = products_collection.find(
            {"$text": {"$search": query}, "is_active": True},
            {"score": {"$meta": "textScore"}}
        ).sort([("score", {"$meta": "textScore"})]).limit(5)

        products = await cursor.to_list(length=5)
        return products

    async def _enrich_with_inventory(
        self,
        products: List[Dict],
        lat: float,
        lng: float
    ) -> List[Dict]:
        """Check inventory availability at nearest stores"""
        enriched = []

        for product in products:
            # For each variant, check nearest store availability
            if product.get("variants"):
                for variant in product["variants"][:3]:  # Limit to 3 variants
                    inventory_info = await geo_engine.find_nearest_store_with_product(
                        lat, lng,
                        str(product["_id"]),
                        variant["sku"]
                    )

                    if inventory_info:
                        enriched.append({
                            "product_id": str(product["_id"]),
                            "product_name": product["product_name"],
                            "brand": product["brand"],
                            "variant": variant,
                            "base_price": product["base_price"],
                            "inventory": inventory_info
                        })

        return enriched

    def _format_product_results(self, products: List[Dict]) -> str:
        """Format product search results for display"""
        if not products:
            return ""

        result = "Here's what I found:\n"
        for idx, p in enumerate(products[:3], 1):  # Show top 3
            variant = p["variant"]
            inv = p["inventory"]
            result += f"\n{idx}. {p['product_name']}"
            if variant.get("size"):
                result += f" (Size: {variant['size']})"
            if variant.get("color"):
                result += f" - {variant['color']}"
            result += f"\n   Price: ₹{inv['price']}"
            result += f"\n   Available at: {inv['store_name']} ({inv['distance_km']} km away)"

        result += "\n\nWould you like to buy any of these?"
        return result

    def _format_cart(self, cart: List[Dict]) -> str:
        """Format cart items for prompt"""
        if not cart:
            return "Empty"
        return ", ".join([f"{item['product_name']} x{item['quantity']}" for item in cart])

    def _format_history(self, history: List[Dict]) -> str:
        """Format conversation history for prompt"""
        if not history:
            return "No previous messages"
        return "\n".join([f"{msg['role']}: {msg['content']}" for msg in history[-5:]])

    def _load_prompt_template(self) -> str:
        """Load the sales agent prompt template"""
        prompt_path = os.path.join(
            os.path.dirname(__file__),
            "..", "prompts", "sales_agent.txt"
        )
        try:
            with open(prompt_path, "r") as f:
                return f.read()
        except:
            return "You are a helpful sales assistant."

    def _update_context_memory(self, context_memory: Dict, user_message: str):
        """Extract and store context from user message"""
        msg_lower = user_message.lower()

        # Extract size mentions
        size_keywords = ["size", "sized"]
        for keyword in size_keywords:
            if keyword in msg_lower:
                # Simple extraction - can be improved with regex
                words = user_message.split()
                for i, word in enumerate(words):
                    if keyword in word.lower() and i + 1 < len(words):
                        context_memory["requested_size"] = words[i + 1]
                        break

        # Extract numbers that might be sizes
        import re
        numbers = re.findall(r'\b\d+\b', user_message)
        if numbers:
            context_memory["mentioned_number"] = numbers[0]

        # Track if user wants to buy/add to cart
        buy_keywords = ["buy", "purchase", "add to cart", "want", "need"]
        if any(keyword in msg_lower for keyword in buy_keywords):
            context_memory["intent"] = "purchase"


# Global instance
sales_node = SalesNode()
