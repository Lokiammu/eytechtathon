from fastapi import APIRouter, HTTPException
from typing import List, Optional
from bson import ObjectId
from datetime import datetime
from ...services.database import database
from ...models.order import OrderStatus


router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("/{order_id}")
async def get_order(order_id: str):
    """
    Get order details by order ID
    """
    orders_collection = database.get_collection("orders")

    order = await orders_collection.find_one({"order_id": order_id.upper()})

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Convert ObjectId to string
    order["_id"] = str(order["_id"])
    order["user_id"] = str(order["user_id"])
    order["store_id"] = str(order["store_id"])

    for item in order["items"]:
        item["product_id"] = str(item["product_id"])

    return order


@router.get("/user/{user_id}")
async def get_user_orders(user_id: str, limit: int = 10):
    """
    Get all orders for a user
    """
    orders_collection = database.get_collection("orders")

    cursor = orders_collection.find(
        {"user_id": ObjectId(user_id)}
    ).sort("created_at", -1).limit(limit)

    orders = await cursor.to_list(length=limit)

    # Convert ObjectIds
    for order in orders:
        order["_id"] = str(order["_id"])
        order["user_id"] = str(order["user_id"])
        order["store_id"] = str(order["store_id"])

    return {"user_id": user_id, "orders": orders}


@router.patch("/{order_id}/status")
async def update_order_status(order_id: str, status: OrderStatus):
    """
    Update order status (for admin/fulfillment)
    """
    orders_collection = database.get_collection("orders")

    order = await orders_collection.find_one({"order_id": order_id.upper()})

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Add to status history
    status_entry = {
        "status": status,
        "timestamp": datetime.utcnow(),
        "note": f"Status updated to {status}"
    }

    await orders_collection.update_one(
        {"_id": order["_id"]},
        {
            "$set": {"status": status, "updated_at": datetime.utcnow()},
            "$push": {"status_history": status_entry}
        }
    )

    return {
        "message": "Order status updated",
        "order_id": order_id,
        "new_status": status
    }


@router.post("/{order_id}/return")
async def initiate_return(order_id: str, reason: str):
    """
    Initiate a return for an order
    """
    orders_collection = database.get_collection("orders")

    order = await orders_collection.find_one({"order_id": order_id.upper()})

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Check if already returned
    if order["status"] in [OrderStatus.RETURN_INITIATED, OrderStatus.RETURN_COMPLETED]:
        raise HTTPException(status_code=400, detail="Return already initiated")

    # Check return window (7 days)
    days_since_order = (datetime.utcnow() - order["created_at"]).days
    if days_since_order > 7:
        raise HTTPException(
            status_code=400,
            detail=f"Return window expired. Order placed {days_since_order} days ago."
        )

    # Update order
    await orders_collection.update_one(
        {"_id": order["_id"]},
        {
            "$set": {
                "status": OrderStatus.RETURN_INITIATED,
                "return_reason": reason,
                "return_initiated_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            },
            "$push": {
                "status_history": {
                    "status": OrderStatus.RETURN_INITIATED,
                    "timestamp": datetime.utcnow(),
                    "note": f"Return requested: {reason}"
                }
            }
        }
    )

    return {
        "message": "Return initiated successfully",
        "order_id": order_id,
        "reason": reason,
        "pickup_scheduled": "Pickup agent will contact you within 24 hours"
    }
