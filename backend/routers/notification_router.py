from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query
from typing import Dict, Any, List
from pydantic import BaseModel
import jwt
from models.notification_models import NotificationResponse, UnreadCountResponse
from services.notification_service import notification_manager
from utils.utils import get_current_user
from config.config import db, JWT_SECRET, JWT_ALGORITHM
from datetime import datetime, timezone

notification_router = APIRouter(prefix="/notifications", tags=["Notifications"])
ws_router = APIRouter()

class FCMTokenRegister(BaseModel):
    fcm_token: str
    device_type: str = "unknown"

@notification_router.post("/register-token", summary="Register FCM Device Token")
async def register_device_token(
    payload: FCMTokenRegister,
    current_user: Dict = Depends(get_current_user)
):
    """Register or update device token for user"""
    user_id = current_user.get('id') or str(current_user.get('_id'))
    
    # Using fcm_token in the query ensures multiple tokens per user are supported
    await db.device_tokens.update_one(
        {"fcm_token": payload.fcm_token},
        {"$set": {
            "user_id": user_id, 
            "device_type": payload.device_type,
            "updated_at": datetime.now(timezone.utc)
        }},
        upsert=True
    )
    
    return {"message": "Token registered successfully", "status": "success"}

@notification_router.get("/", response_model=List[NotificationResponse])
async def get_notifications(
    limit: int = Query(50, ge=1, le=100),
    current_user: Dict = Depends(get_current_user)
):
    """Fetch user notifications"""
    user_id = current_user.get('id') or str(current_user.get('_id'))
    cursor = db.notifications.find({"user_id": user_id}).sort("created_at", -1).limit(limit)
    notifications = await cursor.to_list(limit)

    return [
        NotificationResponse(
            id=notif['id'] if 'id' in notif else str(notif['_id']),
            title=notif['title'],
            body=notif['body'],
            type=notif['type'],
            link=notif.get('link'),
            is_read=notif['is_read'],
            created_at=notif['created_at']
        )
        for notif in notifications
    ]

@notification_router.get("/unread-count", response_model=UnreadCountResponse)
async def get_unread_count(current_user: Dict = Depends(get_current_user)):
    """Get unread notification count"""
    user_id = current_user.get('id') or str(current_user.get('_id'))
    count = await db.notifications.count_documents({"user_id": user_id, "is_read": False})
    return UnreadCountResponse(unread_count=count)

@notification_router.post("/{notification_id}/read")
async def mark_as_read(
    notification_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Mark a notification as read"""
    user_id = current_user.get('id') or str(current_user.get('_id'))
    result = await db.notifications.update_one(
        {"id": notification_id, "user_id": user_id},
        {"$set": {"is_read": True}}
    )
    
    # Try finding by objectId if id didn't work
    if result.matched_count == 0:
        from bson import ObjectId
        try:
             result = await db.notifications.update_one(
                 {"_id": ObjectId(notification_id), "user_id": user_id},
                 {"$set": {"is_read": True}}
             )
        except Exception:
             pass

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
        
    return {"message": "Notification marked as read"}

@notification_router.post("/read-all")
async def mark_all_as_read(current_user: Dict = Depends(get_current_user)):
    user_id = current_user.get('id') or str(current_user.get('_id'))
    """Mark all notifications as read"""
    await db.notifications.update_many(
        {"user_id": user_id, "is_read": False},
        {"$set": {"is_read": True}}
    )
    return {"message": "All notifications marked as read"}

@notification_router.delete("/{notification_id}")
async def delete_notification(
    notification_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Delete a single notification"""
    user_id = current_user.get('id') or str(current_user.get('_id'))
    result = await db.notifications.delete_one(
        {"id": notification_id, "user_id": user_id}
    )
    
    if result.deleted_count == 0:
        # Try by ObjectId
        from bson import ObjectId
        try:
            result = await db.notifications.delete_one(
                {"_id": ObjectId(notification_id), "user_id": user_id}
            )
        except Exception:
            pass

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    return {"message": "Notification deleted"}

@notification_router.delete("/")
async def clear_all_notifications(current_user: Dict = Depends(get_current_user)):
    """Delete all notifications for user"""
    user_id = current_user.get('id') or str(current_user.get('_id'))
    result = await db.notifications.delete_many({"user_id": user_id})
    return {"message": f"{result.deleted_count} notifications cleared"}


# WebSocket Endpoint - Phase 4 (Secure Way)
@ws_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str = Query(...)):
    """Authenticated WebSocket for real-time notifications"""
    await websocket.accept()

    try:
        # Verify JWT token
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if not user_id:
             await websocket.close(code=1008, reason="Invalid token")
             return
             
        # Connect user to notification manager
        notification_manager.connect_websocket(user_id, websocket)
        
        # Keep connection alive
        while True:
            # We don't really expect messages from client, just heartbeats or simple generic data
            data = await websocket.receive_text()
            if data == "ping":
                 await websocket.send_text("pong")

    except jwt.PyJWTError:
        print(f"WebSocket auth failed: Invalid token")
        await websocket.close(code=1008, reason="Invalid token")
    except WebSocketDisconnect:
        # The user disconnected
        pass
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        if websocket.client_state != 3: # Not DISCONNECTED
             await websocket.close(code=1011, reason="Internal error")
    finally:
        # Clean up
        try:
             if 'user_id' in locals() and user_id:
                  notification_manager.disconnect_websocket(user_id)
        except Exception:
             pass
