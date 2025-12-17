from typing import Dict, Any
from bson import ObjectId
from datetime import datetime
import random
from ...services.database import database
from ...services.payment import payment_service
from ..state import AgentState
from ...models.order import OrderItem, OrderStatus


class TransactionNode:
    """Handles cart management, checkout, and payment"""

    async def execute(self, state: AgentState) -> Dict[str, Any]:
        """
        Handle transaction flow:
        1. Add to cart
        2. Apply offers
        3. Generate payment link
        4. Create order
        """
        updates = {}
        user_message = state["user_message"].lower()

        # Check if user wants to buy/checkout
        if any(word in user_message for word in ["buy", "purchase", "checkout", "yes"]):
            return await self._handle_checkout(state)
        elif "add to cart" in user_message:
            return await self._handle_add_to_cart(state)
        else:
            updates["bot_response"] = "I didn't understand that. Would you like to buy this product?"
            updates["next_action"] = "await_user_choice"

        return updates

    async def _handle_add_to_cart(self, state: AgentState) -> Dict[str, Any]:
        """Add selected product to cart"""
        updates = {}

        # Get the first product from search results
        products = state.get("product_search_results", [])
        if not products:
            updates["bot_response"] = "Please search for a product first."
            return updates

        product = products[0]
        cart = state.get("cart", []).copy()

        # Add to cart
        cart_item = {
            "product_id": product["product_id"],
            "product_name": product["product_name"],
            "brand": product["brand"],
            "sku": product["variant"]["sku"],
            "size": product["variant"].get("size"),
            "color": product["variant"].get("color"),
            "quantity": 1,
            "unit_price": product["inventory"]["price"],
            "store_id": product["inventory"]["store_id"],
            "store_name": product["inventory"]["store_name"]
        }

        cart.append(cart_item)
        updates["cart"] = cart
        updates["bot_response"] = (
            f"Added {product['product_name']} to your cart! "
            "Would you like to proceed to checkout or continue shopping?"
        )
        updates["next_action"] = "await_user_choice"

        return updates

    async def _handle_checkout(self, state: AgentState) -> Dict[str, Any]:
        """Process checkout and create payment link"""
        updates = {}

        # Determine what to buy (from cart or search results)
        cart = state.get("cart", [])
        if not cart:
            # If cart is empty, add the first product from search results
            products = state.get("product_search_results", [])
            if products:
                product = products[0]
                cart = [{
                    "product_id": product["product_id"],
                    "product_name": product["product_name"],
                    "brand": product["brand"],
                    "sku": product["variant"]["sku"],
                    "size": product["variant"].get("size"),
                    "color": product["variant"].get("color"),
                    "quantity": 1,
                    "unit_price": product["inventory"]["price"],
                    "store_id": product["inventory"]["store_id"],
                    "store_name": product["inventory"]["store_name"]
                }]
            else:
                updates["bot_response"] = "Your cart is empty. Please search for products first."
                return updates

        # Calculate totals
        subtotal = sum(item["unit_price"] * item["quantity"] for item in cart)

        # Check for offers (simple example: 10% off)
        discount = 0
        offer_applied = None
        if subtotal > 100:  # Example: discount on orders above ₹100
            discount = subtotal * 0.10
            offer_applied = "10% discount applied!"

        total_amount = subtotal - discount

        # Create order
        order_id = f"ORD-{random.randint(100, 999)}"

        # Get user details
        user_id = state.get("user_id")
        delivery_address = state.get("context_memory", {}).get("address", "Address to be confirmed")
        delivery_pin = state.get("user_pin_code", "000000")

        # Prepare order items
        order_items = []
        for item in cart:
            order_items.append({
                "product_id": ObjectId(item["product_id"]),
                "product_name": item["product_name"],
                "sku": item["sku"],
                "quantity": item["quantity"],
                "unit_price": item["unit_price"],
                "total_price": item["unit_price"] * item["quantity"]
            })

        # Create order in database
        order_data = {
            "order_id": order_id,
            "user_id": ObjectId(user_id) if user_id else ObjectId(),
            "store_id": ObjectId(cart[0]["store_id"]),
            "items": order_items,
            "subtotal": subtotal,
            "discount": discount,
            "total_amount": total_amount,
            "delivery_address": delivery_address,
            "delivery_pin_code": delivery_pin,
            "status": OrderStatus.PAYMENT_INITIATED,
            "status_history": [{
                "status": OrderStatus.PAYMENT_INITIATED,
                "timestamp": datetime.utcnow(),
                "note": "Order created, awaiting payment"
            }],
            "offer_applied": offer_applied,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        orders_collection = database.get_collection("orders")
        result = await orders_collection.insert_one(order_data)

        # Generate payment link
        payment_link_data = payment_service.create_payment_link(
            order_id=order_id,
            amount=total_amount,
            customer_phone=state.get("context_memory", {}).get("phone")
        )

        if payment_link_data:
            payment_link = payment_link_data["short_url"]

            # Update order with payment link
            await orders_collection.update_one(
                {"_id": result.inserted_id},
                {"$set": {"payment_link": payment_link}}
            )

            response = f"Order Confirmed! 🎉\n\n"
            response += f"Order ID: #{order_id}\n"
            response += f"Total Amount: ₹{total_amount:.2f}\n"
            if offer_applied:
                response += f"✨ {offer_applied}\n"
            response += f"\nPayment Link: {payment_link}\n\n"
            response += "Please complete the payment to proceed. "
            response += "You can ask me to 'Track order' anytime!"

            updates["bot_response"] = response
            updates["payment_link"] = payment_link
            updates["order_details"] = order_data
            updates["cart"] = []  # Clear cart
            updates["next_action"] = "completed"
        else:
            updates["bot_response"] = "Sorry, there was an error generating the payment link. Please try again."
            updates["next_action"] = "await_user_input"

        return updates


# Global instance
transaction_node = TransactionNode()
