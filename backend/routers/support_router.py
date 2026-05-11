from fastapi import APIRouter, Depends
from typing import Dict, Optional
from pydantic import BaseModel

from controllers.support_controller import (
    create_ticket,
    get_user_tickets,
    get_ticket_by_id,
    user_add_message,
    admin_get_tickets,
    admin_reply,
    admin_update_status,
)
from utils.utils import get_current_user, get_current_admin

support_router = APIRouter(prefix="/api", tags=["Support"])


# ── Pydantic Models ───────────────────────────────────────────
class TicketCreate(BaseModel):
    category: str
    title: str
    message: str


class MessageCreate(BaseModel):
    message: str


# ── User endpoints ────────────────────────────────────────────

@support_router.post("/support/tickets")
async def create_support_ticket(
    data: TicketCreate,
    current_user: Dict = Depends(get_current_user),
):
    """Create a new support ticket"""
    return await create_ticket(data.dict(), current_user)


@support_router.get("/support/tickets")
async def get_my_tickets(current_user: Dict = Depends(get_current_user)):
    """Get current user's tickets"""
    return await get_user_tickets(current_user)


@support_router.get("/support/tickets/{ticket_id}")
async def get_ticket(
    ticket_id: str,
    current_user: Dict = Depends(get_current_user),
):
    """Get a single ticket with message thread"""
    return await get_ticket_by_id(ticket_id, current_user)


@support_router.post("/support/tickets/{ticket_id}/messages")
async def add_user_message(
    ticket_id: str,
    data: MessageCreate,
    current_user: Dict = Depends(get_current_user),
):
    """User adds a message to ticket thread"""
    return await user_add_message(ticket_id, data.message, current_user)


# ── Admin endpoints ───────────────────────────────────────────

@support_router.get("/admin/support/tickets")
async def admin_list_tickets(
    status: Optional[str] = None,
    current_admin: Dict = Depends(get_current_admin),
):
    """Get all support tickets (admin)"""
    return await admin_get_tickets(status)


@support_router.get("/admin/support/tickets/{ticket_id}")
async def admin_get_ticket(
    ticket_id: str,
    current_admin: Dict = Depends(get_current_admin),
):
    """Get a single ticket with messages (admin)"""
    return await get_ticket_by_id(ticket_id, current_admin)


@support_router.post("/admin/support/tickets/{ticket_id}/reply")
async def admin_reply_ticket(
    ticket_id: str,
    data: MessageCreate,
    current_admin: Dict = Depends(get_current_admin),
):
    """Admin replies to a ticket"""
    return await admin_reply(ticket_id, data.message, current_admin)


@support_router.post("/admin/support/tickets/{ticket_id}/status")
async def admin_change_status(
    ticket_id: str,
    status: str,
    current_admin: Dict = Depends(get_current_admin),
):
    """Admin updates ticket status"""
    return await admin_update_status(ticket_id, status, current_admin)
