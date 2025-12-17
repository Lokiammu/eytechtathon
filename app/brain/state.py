from typing import TypedDict, Optional, List, Dict, Any
from dataclasses import dataclass


class AgentState(TypedDict):
    """
    Central state for the LangGraph agent
    This is the "memory" that flows through all nodes
    """
    # User input
    user_message: str

    # Session context
    session_id: str
    user_id: Optional[str]

    # Location context
    user_pin_code: Optional[str]
    user_latitude: Optional[float]
    user_longitude: Optional[float]
    nearest_store_id: Optional[str]
    nearest_store_name: Optional[str]

    # Intent and routing
    current_intent: str  # "discovery", "tracking", "return", "support", "greeting"
    next_action: str  # Which node to execute next

    # Conversation memory
    context_memory: Dict[str, Any]  # Remembers things like "Nike Size 10"
    conversation_history: List[Dict[str, str]]

    # Shopping cart
    cart: List[Dict[str, Any]]

    # Node-specific data
    product_search_results: Optional[List[Dict]] = None
    selected_product: Optional[Dict] = None
    inventory_check_result: Optional[Dict] = None
    order_details: Optional[Dict] = None
    payment_link: Optional[str] = None

    # Output
    bot_response: str
    requires_user_input: bool  # If True, wait for user response


@dataclass
class NodeResponse:
    """Response from a node execution"""
    state_updates: Dict[str, Any]
    next_node: Optional[str] = None
    final_response: Optional[str] = None
