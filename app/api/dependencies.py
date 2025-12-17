from typing import Optional
from fastapi import Header, HTTPException
from datetime import datetime, timedelta
from bson import ObjectId
import uuid
from ..services.database import database
from ..models.session import Session, ConversationMessage
from ..config import settings


async def get_or_create_session(
    session_id: Optional[str] = Header(None, alias="X-Session-ID")
) -> dict:
    """
    Get existing session or create a new one
    Session management using MongoDB
    """
    sessions_collection = database.get_collection("sessions")

    if session_id:
        # Try to fetch existing session
        session = await sessions_collection.find_one({"session_id": session_id})

        if session:
            # Update last_active timestamp
            await sessions_collection.update_one(
                {"_id": session["_id"]},
                {
                    "$set": {
                        "last_active": datetime.utcnow(),
                        "expires_at": datetime.utcnow() + timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
                    }
                }
            )
            return session

    # Create new session
    new_session_id = str(uuid.uuid4())
    new_session = {
        "session_id": new_session_id,
        "user_id": None,
        "user_pin_code": None,
        "user_latitude": None,
        "user_longitude": None,
        "nearest_store_id": None,
        "nearest_store_name": None,
        "current_intent": None,
        "conversation_history": [],
        "cart": [],
        "context_memory": {},
        "created_at": datetime.utcnow(),
        "last_active": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
    }

    result = await sessions_collection.insert_one(new_session)
    new_session["_id"] = result.inserted_id

    return new_session


async def update_session(session_id: str, updates: dict):
    """Update session with new data"""
    sessions_collection = database.get_collection("sessions")

    await sessions_collection.update_one(
        {"session_id": session_id},
        {
            "$set": {
                **updates,
                "last_active": datetime.utcnow(),
                "expires_at": datetime.utcnow() + timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
            }
        }
    )


async def add_message_to_history(session_id: str, role: str, content: str):
    """Add a message to conversation history"""
    sessions_collection = database.get_collection("sessions")

    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow()
    }

    await sessions_collection.update_one(
        {"session_id": session_id},
        {
            "$push": {"conversation_history": message},
            "$set": {"last_active": datetime.utcnow()}
        }
    )
