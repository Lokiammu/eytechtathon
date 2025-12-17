from fastapi import APIRouter, Depends, Header
from pydantic import BaseModel
from typing import Optional
from ...brain.graph import orchestrator
from ...brain.state import AgentState
from ..dependencies import get_or_create_session, update_session, add_message_to_history


router = APIRouter(prefix="/chat", tags=["Chat"])


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str
    user_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    session_id: str
    bot_response: str
    requires_location: bool = False
    cart_items: int = 0


@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    session: dict = Depends(get_or_create_session)
):
    """
    Main chat endpoint - processes user messages
    """
    # Save user message to history
    await add_message_to_history(
        session["session_id"],
        "user",
        request.message
    )

    # Prepare state for orchestrator
    state: AgentState = {
        "user_message": request.message,
        "session_id": session["session_id"],
        "user_id": request.user_id or session.get("user_id"),
        "user_pin_code": session.get("user_pin_code"),
        "user_latitude": session.get("user_latitude"),
        "user_longitude": session.get("user_longitude"),
        "nearest_store_id": session.get("nearest_store_id"),
        "nearest_store_name": session.get("nearest_store_name"),
        "current_intent": session.get("current_intent"),
        "next_action": session.get("next_action", "router"),
        "context_memory": session.get("context_memory", {}),
        "conversation_history": session.get("conversation_history", []),
        "cart": session.get("cart", []),
        "bot_response": "",
        "requires_user_input": True
    }
    
    # DEBUG: Print session data
    print(f"\n=== CHAT ENDPOINT DEBUG ===")
    print(f"Session ID: {session['session_id']}")
    print(f"User message: {request.message}")
    print(f"Session PIN: {session.get('user_pin_code')}")
    print(f"State PIN: {state.get('user_pin_code')}")
    print(f"Session Lat/Lng: {session.get('user_latitude')}, {session.get('user_longitude')}")

    # Process through orchestrator
    result_state = await orchestrator.process_message(state)

    # Update session with new state
    session_updates = {
        "user_pin_code": result_state.get("user_pin_code"),
        "user_latitude": result_state.get("user_latitude"),
        "user_longitude": result_state.get("user_longitude"),
        "nearest_store_id": result_state.get("nearest_store_id"),
        "nearest_store_name": result_state.get("nearest_store_name"),
        "current_intent": result_state.get("current_intent"),
        "next_action": result_state.get("next_action"),
        "context_memory": result_state.get("context_memory", {}),
        "cart": result_state.get("cart", [])
    }
    
    print(f"Updating session with PIN: {session_updates.get('user_pin_code')}")

    await update_session(session["session_id"], session_updates)

    # Save bot response to history
    await add_message_to_history(
        session["session_id"],
        "assistant",
        result_state["bot_response"]
    )

    # Return response
    return ChatResponse(
        session_id=session["session_id"],
        bot_response=result_state["bot_response"],
        requires_location=not bool(result_state.get("user_pin_code")),
        cart_items=len(result_state.get("cart", []))
    )


@router.get("/history")
async def get_chat_history(session: dict = Depends(get_or_create_session)):
    """Get conversation history for current session"""
    return {
        "session_id": session["session_id"],
        "history": session.get("conversation_history", []),
        "cart": session.get("cart", []),
        "location": {
            "pin_code": session.get("user_pin_code"),
            "store": session.get("nearest_store_name")
        }
    }


@router.delete("/session")
async def clear_session(session: dict = Depends(get_or_create_session)):
    """Clear current session"""
    from ...services.database import database
    sessions_collection = database.get_collection("sessions")

    await sessions_collection.delete_one({"session_id": session["session_id"]})

    return {"message": "Session cleared"}
