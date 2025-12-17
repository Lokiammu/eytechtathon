from typing import Dict, Any, List
from bson import ObjectId
from datetime import datetime, timedelta
from ...services.database import database
from ...services.llm_provider import llm_provider
from ..state import AgentState
import os


class SupportNode:
    """Handles order tracking, returns, and customer support"""

    async def execute(self, state: AgentState) -> Dict[str, Any]:
        """
        Handle support queries including:
        - Order tracking
        - Return requests
        - General questions
        """
        updates = {}
        intent = state.get("current_intent")

        if intent == "tracking":
            return await self._handle_tracking(state)
        elif intent == "return":
            return await self._handle_return(state)
        else:
            return await self._handle_general_support(state)

    async def _handle_tracking(self, state: AgentState) -> Dict[str, Any]:
        """Handle order tracking queries"""
        user_message = state["user_message"]
        updates = {}

        # Extract order ID if present (format: #ORD-XXX or ORD-XXX)
        order_id = self._extract_order_id(user_message)

        if order_id:
            # Fetch order details
            orders_collection = database.get_collection("orders")
            order = await orders_collection.find_one({"order_id": order_id})

            if order:
                status_msg = self._format_order_status(order)
                updates["bot_response"] = status_msg
                updates["order_details"] = order
            else:
                updates["bot_response"] = (
                    f"I couldn't find order {order_id}. "
                    "Please check the order ID and try again."
                )
        else:
            # No order ID found, ask for it or show recent orders
            if state.get("user_id"):
                recent_orders = await self._get_recent_orders(state["user_id"])
                if recent_orders:
                    orders_list = "\n".join([
                        f"• {o['order_id']} - {o['status']} (₹{o['total_amount']})"
                        for o in recent_orders[:3]
                    ])
                    updates["bot_response"] = (
                        f"Here are your recent orders:\n{orders_list}\n\n"
                        "Which one would you like to track?"
                    )
                else:
                    updates["bot_response"] = "You don't have any orders yet."
            else:
                updates["bot_response"] = (
                    "Please provide your order ID (e.g., #ORD-998) to track your order."
                )

        updates["next_action"] = "await_user_input"
        return updates

    async def _handle_return(self, state: AgentState) -> Dict[str, Any]:
        """Handle return/exchange requests"""
        updates = {}
        user_message = state["user_message"]

        # Extract order ID
        order_id = self._extract_order_id(user_message)

        if order_id:
            orders_collection = database.get_collection("orders")
            order = await orders_collection.find_one({"order_id": order_id})

            if order:
                # Check if within return window (7 days)
                order_date = order["created_at"]
                days_since_order = (datetime.utcnow() - order_date).days

                if days_since_order <= 7:
                    # Eligible for return
                    updates["bot_response"] = (
                        f"I can help you return order {order_id}. "
                        "May I know the reason? (Size issue / Defect / Change of mind)"
                    )
                    updates["next_action"] = "await_return_reason"
                    updates["order_details"] = order
                else:
                    updates["bot_response"] = (
                        f"Sorry, order {order_id} was placed {days_since_order} days ago. "
                        "Our return window is 7 days from delivery. "
                        "Please contact support for assistance."
                    )
            else:
                updates["bot_response"] = f"I couldn't find order {order_id}."
        else:
            updates["bot_response"] = (
                "To process a return, please provide your order ID (e.g., #ORD-998)."
            )
            updates["next_action"] = "await_order_id"

        return updates

    async def _handle_general_support(self, state: AgentState) -> Dict[str, Any]:
        """Handle general support questions - NO LLM"""
        
        # Provide helpful message instead of LLM response
        bot_response = (
            "I can help you with:\n\n"
            "📦 **Order Tracking**: Share your order ID (e.g., #ORD-123)\n"
            "↩️ **Returns**: Tell me your order ID to process a return\n"
            "❓ **Questions**: Ask me about our policies\n\n"
            "What do you need help with?"
        )

        return {
            "bot_response": bot_response,
            "next_action": "await_user_input"
        }

    def _extract_order_id(self, text: str) -> str:
        """Extract order ID from text"""
        import re
        match = re.search(r'#?ORD-\d+', text, re.IGNORECASE)
        if match:
            order_id = match.group().upper()
            return order_id.lstrip('#')
        return None

    def _format_order_status(self, order: Dict) -> str:
        """Format order status for user-friendly display"""
        status_map = {
            "pending": "Order Placed",
            "payment_completed": "Payment Confirmed",
            "confirmed": "Order Confirmed",
            "packaging": "Being Packed",
            "shipped": "Shipped",
            "out_for_delivery": "Out for Delivery",
            "delivered": "Delivered"
        }

        status = status_map.get(order["status"], order["status"])
        response = f"Order {order['order_id']} - {status}\n"
        response += f"Total: ₹{order['total_amount']}\n"
        response += f"Delivery to: {order['delivery_address']}"

        if order["status"] == "out_for_delivery":
            response += "\n\nYour order will be delivered today!"
        elif order["status"] == "shipped":
            response += "\n\nExpected delivery: 2-3 days"

        return response

    async def _get_recent_orders(self, user_id: str) -> List[Dict]:
        """Get user's recent orders"""
        orders_collection = database.get_collection("orders")
        cursor = orders_collection.find(
            {"user_id": ObjectId(user_id)}
        ).sort("created_at", -1).limit(5)

        return await cursor.to_list(length=5)

    def _format_orders_list(self, orders: List[Dict]) -> str:
        """Format orders list for prompt"""
        if not orders:
            return "No recent orders"
        return ", ".join([f"{o['order_id']} ({o['status']})" for o in orders])

    def _format_history(self, history: List[Dict]) -> str:
        """Format conversation history"""
        if not history:
            return "No previous messages"
        return "\n".join([f"{msg['role']}: {msg['content']}" for msg in history[-5:]])

    def _load_support_prompt(self) -> str:
        """Load support agent prompt template"""
        prompt_path = os.path.join(
            os.path.dirname(__file__),
            "..", "prompts", "support_agent.txt"
        )
        try:
            with open(prompt_path, "r") as f:
                return f.read()
        except:
            return "You are a helpful customer support agent."


# Global instance
support_node = SupportNode()
