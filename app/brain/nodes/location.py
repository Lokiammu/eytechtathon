from typing import Dict, Any
from bson import ObjectId
from ...services.geo_engine import geo_engine
from ...services.database import database
from ..state import AgentState


class LocationNode:
    """Handles location capture and nearest store finding"""

    async def execute(self, state: AgentState) -> Dict[str, Any]:
        """
        Process user's location (PIN code or coordinates)
        Updates state with nearest store information
        """
        user_message = state["user_message"].strip()
        updates = {}

        # Extract PIN code from natural language
        # Supports: "500081", "my pin code is 500081", "pin: 500081", etc.
        import re
        pin_match = re.search(r'\b(\d{6})\b', user_message)
        
        if pin_match:
            pin_code = pin_match.group(1)
            coordinates = await geo_engine.pin_to_coordinates(pin_code)

            if coordinates:
                lat, lng = coordinates
                updates["user_pin_code"] = pin_code
                updates["user_latitude"] = lat
                updates["user_longitude"] = lng

                # Find nearest store - try with larger radius for metro areas
                stores = await geo_engine.find_nearest_stores(lat, lng, radius_km=25)
                
                # If no stores found, try with even larger radius
                if not stores:
                    stores = await geo_engine.find_nearest_stores(lat, lng, radius_km=50)

                if stores:
                    nearest = stores[0]
                    updates["nearest_store_id"] = str(nearest["_id"])
                    updates["nearest_store_name"] = nearest["store_name"]

                    # Build friendly response
                    response = f"Perfect! 📍 I've located you near PIN code {pin_code}.\n\n"
                    response += f"**Nearest Store:** {nearest['store_name']}\n"
                    response += f"**Address:** {nearest['address']}\n"
                    response += f"**Distance:** {nearest['distance_km']:.1f} km away\n\n"

                    if len(stores) > 1:
                        response += f"I also found {len(stores) - 1} other store(s) nearby.\n\n"

                    response += "Now, what product are you looking for? 🛍️"

                    updates["bot_response"] = response
                    updates["next_action"] = "await_product_query"
                else:
                    updates["bot_response"] = (
                        f"I've noted your location (PIN: {pin_code}), but we don't have stores very close by yet. "
                        "Don't worry though - I can still help you explore our products! What are you looking for?"
                    )
                    updates["next_action"] = "await_product_query"
            else:
                updates["bot_response"] = (
                    "Hmm, I couldn't find that PIN code. 🤔\n\n"
                    "Could you please double-check and enter it again? "
                    "It should be a 6-digit number like 500033."
                )
                updates["next_action"] = "await_location"

        else:
            # User didn't provide valid PIN code
            updates["bot_response"] = (
                "To show you products available near you, I'll need your PIN code."
                "Please enter your 6-digit PIN code (like 500033)."
            )
            updates["next_action"] = "await_location"

        return updates


# Global instance
location_node = LocationNode()
