from config.config import db
from datetime import datetime, timezone
from fastapi import HTTPException
from typing import Dict, Optional, List
from services.notification_service import notification_manager
import uuid


# ── Create Ticket ─────────────────────────────────────────────
async def create_ticket(ticket_data: dict, current_user: Dict):
    """Create a new support ticket"""
    ticket = {
        "id": str(uuid.uuid4()),
        "userId": current_user["id"],
        "userName": current_user["name"],
        "userEmail": current_user.get("email", ""),
        "category": ticket_data["category"],
        "title": ticket_data["title"],
        "message": ticket_data["message"],
        "status": "open",
        "messages": [
            {
                "id": str(uuid.uuid4()),
                "sender": "user",
                "senderName": current_user["name"],
                "message": ticket_data["message"],
                "createdAt": datetime.now(timezone.utc).isoformat(),
            }
        ],
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc),
    }

    await db.support_tickets.insert_one(ticket)
    ticket.pop("_id", None)  # MongoDB adds _id (ObjectId) — strip before return

    # Notify admins
    try:
        admins = await db.users.find({"role": "admin"}).to_list(50)
        for admin in admins:
            admin_id = admin.get("id") or str(admin.get("_id"))
            await notification_manager.notify_user(
                user_id=admin_id,
                title="New Support Ticket",
                body=f"{current_user['name']}: {ticket_data['title']}",
                type="system",
                link="/admin/support",
            )
    except Exception:
        pass

    return ticket


# ── Get User's Tickets ────────────────────────────────────────
async def get_user_tickets(current_user: Dict):
    """Get all tickets for the logged-in user"""
    tickets = (
        await db.support_tickets.find({"userId": current_user["id"]})
        .sort("updatedAt", -1)
        .to_list(100)
    )
    for t in tickets:
        t.pop("_id", None)
    return tickets


# ── Get Single Ticket ─────────────────────────────────────────
async def get_ticket_by_id(ticket_id: str, current_user: Dict):
    """Get a single ticket with messages"""
    ticket = await db.support_tickets.find_one({"id": ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    # Users can only see their own tickets
    if current_user.get("role") != "admin" and ticket["userId"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    ticket.pop("_id", None)
    return ticket


# ── User Adds Message ─────────────────────────────────────────
async def user_add_message(ticket_id: str, message: str, current_user: Dict):
    """User adds a message to their ticket thread"""
    ticket = await db.support_tickets.find_one(
        {"id": ticket_id, "userId": current_user["id"]}
    )
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    new_msg = {
        "id": str(uuid.uuid4()),
        "sender": "user",
        "senderName": current_user["name"],
        "message": message,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }

    now = datetime.now(timezone.utc)
    await db.support_tickets.update_one(
        {"id": ticket_id},
        {
            "$push": {"messages": new_msg},
            "$set": {"updatedAt": now, "status": "open"},
        },
    )

    return {"message": "Message sent", "data": new_msg}


# ── Admin: Get All Tickets ────────────────────────────────────
async def admin_get_tickets(status: Optional[str] = None):
    """Get all tickets (admin view)"""
    query = {}
    if status and status != "all":
        query["status"] = status

    tickets = await db.support_tickets.find(query).sort("updatedAt", -1).to_list(200)
    for t in tickets:
        t.pop("_id", None)
        t["messageCount"] = len(t.get("messages", []))
    return tickets


# ── Admin: Reply to Ticket ────────────────────────────────────
async def admin_reply(ticket_id: str, message: str, current_admin: Dict):
    """Admin posts a reply to a ticket"""
    ticket = await db.support_tickets.find_one({"id": ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    new_msg = {
        "id": str(uuid.uuid4()),
        "sender": "admin",
        "senderName": current_admin.get("name", "Admin"),
        "message": message,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }

    now = datetime.now(timezone.utc)
    await db.support_tickets.update_one(
        {"id": ticket_id},
        {
            "$push": {"messages": new_msg},
            "$set": {"updatedAt": now, "status": "pending"},
        },
    )

    # Notify the user
    try:
        await notification_manager.notify_user(
            user_id=ticket["userId"],
            title="Support Reply",
            body=f"Admin replied to: {ticket['title']}",
            type="system",
            link="/support",
        )
    except Exception:
        pass

    return {"message": "Reply sent", "data": new_msg}


# ── Admin: Update Status ──────────────────────────────────────
async def admin_update_status(ticket_id: str, status: str, current_admin: Dict):
    """Admin updates ticket status"""
    valid = ["open", "pending", "resolved", "closed"]
    if status not in valid:
        raise HTTPException(
            status_code=400, detail=f"Invalid status. Must be one of: {valid}"
        )

    ticket = await db.support_tickets.find_one({"id": ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    await db.support_tickets.update_one(
        {"id": ticket_id},
        {"$set": {"status": status, "updatedAt": datetime.now(timezone.utc)}},
    )

    # Notify user of status change
    try:
        await notification_manager.notify_user(
            user_id=ticket["userId"],
            title=f"Ticket {status.capitalize()}",
            body=f"Your ticket '{ticket['title']}' has been marked as {status}",
            type="system",
            link="/support",
        )
    except Exception:
        pass

    return {"message": f"Ticket status updated to {status}"}
