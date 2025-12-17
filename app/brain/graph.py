from typing import Dict, Any
from langgraph.graph import StateGraph, END
from .state import AgentState
from .nodes.location import location_node
from .nodes.sales import sales_node
from .nodes.support import support_node
from .nodes.transaction import transaction_node
from ..services.llm_provider import llm_provider


class ChatbotOrchestrator:
    """
    The central brain - LangGraph state machine
    Routes conversations through specialized nodes
    """

    def __init__(self):
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph state machine"""

        # Create the graph
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("router", self._router_node)
        workflow.add_node("location", self._location_wrapper)
        workflow.add_node("sales", self._sales_wrapper)
        workflow.add_node("support", self._support_wrapper)
        workflow.add_node("transaction", self._transaction_wrapper)
        workflow.add_node("greeting", self._greeting_node)

        # Set entry point
        workflow.set_entry_point("router")

        # Add conditional edges from router
        workflow.add_conditional_edges(
            "router",
            self._route_decision,
            {
                "location": "location",
                "sales": "sales",
                "support": "support",
                "transaction": "transaction",
                "greeting": "greeting",
                "end": END
            }
        )

        # All nodes return to END
        workflow.add_edge("location", END)
        workflow.add_edge("sales", END)
        workflow.add_edge("support", END)
        workflow.add_edge("transaction", END)
        workflow.add_edge("greeting", END)

        return workflow.compile()
    async def _router_node(self, state: AgentState) -> AgentState:
        """
        Router node - decides which specialized node to call
        """
        user_message = state["user_message"].lower().strip()
        
        # DEBUG: Print router state
        print(f"\n=== ROUTER DEBUG ===")
        print(f"User message: {state['user_message']}")
        print(f"PIN from state: {state.get('user_pin_code')}")
        print(f"Lat from state: {state.get('user_latitude')}")
        print(f"Current intent: {state.get('current_intent')}")
        print(f"Next action: {state.get('next_action')}")
        
        # First, classify intent to understand what user wants
        intent = await llm_provider.classify_intent(state["user_message"])
        state["current_intent"] = intent
        print(f"Classified intent: {intent}")

        # Handle greetings immediately without location check
        if intent == "greeting":
            state["next_action"] = "greeting"
            print("→ Routing to: greeting")
            return state

        # For support queries (tracking, returns), location is optional
        if intent in ["tracking", "return", "support"]:
            state["next_action"] = "support"
            print("→ Routing to: support")
            return state

        # For product discovery/shopping, check if we have location
        # Only ask for location if user is trying to shop/discover products
        if intent == "discovery":
            if not state.get("user_pin_code"):
                # Need location for product discovery
                state["next_action"] = "location"
                print("→ Routing to: location (no PIN)")
                return state
            else:
                # Have location, proceed to sales
                state["next_action"] = "sales"
                print(f"→ Routing to: sales (has PIN: {state.get('user_pin_code')})")
                return state

        # Check if user is providing a PIN code (6 digits)
        if user_message.isdigit() and len(user_message) == 6:
            state["next_action"] = "location"
            print("→ Routing to: location (PIN detected)")
            return state

        # Default: if no location and not a greeting, ask for location
        if not state.get("user_pin_code"):
            state["next_action"] = "location"
            print("→ Routing to: location (default - no PIN)")
        else:
            state["next_action"] = "sales"
            print(f"→ Routing to: sales (default - has PIN: {state.get('user_pin_code')})")

        return state

    def _route_decision(self, state: AgentState) -> str:
        """Decide which node to execute next"""
        next_action = state.get("next_action", "sales")
        
        # Don't override with keyword check - let intent classification handle it
        # Transaction node should only be reached after products are selected
        
        return next_action

    async def _location_wrapper(self, state: AgentState) -> AgentState:
        """Execute location node"""
        updates = await location_node.execute(state)
        state.update(updates)
        return state

    async def _sales_wrapper(self, state: AgentState) -> AgentState:
        """Execute sales node"""
        updates = await sales_node.execute(state)
        state.update(updates)
        return state

    async def _support_wrapper(self, state: AgentState) -> AgentState:
        """Execute support node"""
        updates = await support_node.execute(state)
        state.update(updates)
        return state

    async def _transaction_wrapper(self, state: AgentState) -> AgentState:
        """Execute transaction node"""
        updates = await transaction_node.execute(state)
        state.update(updates)
        return state

    async def _greeting_node(self, state: AgentState) -> AgentState:
        """Handle greetings"""
        greetings = [
            "Hey there! 👋 How can I help you today?",
            "Hi! Looking for something specific? I'm here to help! 😊",
            "Hello! What brings you here today?",
            "Hey! Ready to find something awesome? Let me know what you need!",
            "Hi there! What can I help you find today? 🛍️"
        ]

        import random
        state["bot_response"] = random.choice(greetings)
        state["next_action"] = "await_user_input"
        return state

    async def process_message(self, state: AgentState) -> AgentState:
        """
        Main entry point - process a user message through the graph
        """
        result = await self.graph.ainvoke(state)
        return result


# Global orchestrator instance
orchestrator = ChatbotOrchestrator()
