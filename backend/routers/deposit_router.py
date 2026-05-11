from fastapi import APIRouter, Depends, Query
from typing import Dict, Optional

from controllers.deposit_controller import (
    create_deposit_controller, 
    admin_create_manual_deposit,
    get_all_deposits_controller,
    send_deposit_notification_email,
    approve_deposit_ctrl,
    reject_deposit_ctrl,
    bulk_approve_deposits_ctrl,
    delete_manual_deposit_ctrl
)
from models.deposit_models import DepositCreate, DepositResponse, AdminManualDepositCreate, SendDepositEmailRequest, ApprovePayload, BulkApproval

from utils.utils import get_current_user, get_current_admin

deposit_router = APIRouter(prefix="/api", tags=["Deposits"])


@deposit_router.post("/deposits", response_model=DepositResponse)
async def create_deposit(
    deposit_data: DepositCreate,
    current_user: Dict = Depends(get_current_user)
):
    """
    Create a new deposit entry (Prime or Premium based on amount).
    """
    return await create_deposit_controller(deposit_data, current_user)


# ==================== ADMIN DEPOSIT ENDPOINTS ====================

@deposit_router.get("/admin/deposits")
async def get_all_deposits(
    status: Optional[str] = Query(None, description="Filter by status: pending, active, rejected, all"),
    search: Optional[str] = Query(None, description="Search by user name, TAI ID, or email"),
    current_admin: Dict = Depends(get_current_admin)
):
    """
    Get all deposits with optional status filter and search.
    Search works on user name, TAI ID, and email.
    """
    return await get_all_deposits_controller(status=status, search=search, current_admin=current_admin)


@deposit_router.post("/admin/deposits/create-manual")
async def admin_create_deposit(
    deposit_data: AdminManualDepositCreate,
    current_admin: Dict = Depends(get_current_admin)
):
    """
    Admin creates a manual deposit for a user.
    - Can use past or future dates
    - Auto-approve option
    - Admin remark for tracking
    """
    return await admin_create_manual_deposit(deposit_data, current_admin)


@deposit_router.delete("/admin/deposits/{deposit_id}")
async def delete_manual_deposit(
    deposit_id: str,
    current_admin: Dict = Depends(get_current_admin)
):
    """Delete a manual deposit and revert changes if it was approved"""
    return await delete_manual_deposit_ctrl(deposit_id, current_admin)


@deposit_router.post("/admin/deposits/{deposit_id}/approve")
async def approve_deposit(
    deposit_id: str,
    payload: ApprovePayload,
    current_admin: Dict = Depends(get_current_admin)
):
    """Approve a deposit"""
    return await approve_deposit_ctrl(deposit_id, payload, current_admin)


@deposit_router.post("/admin/deposits/{deposit_id}/reject")
async def reject_deposit(
    deposit_id: str,
    payload: ApprovePayload,
    current_admin: Dict = Depends(get_current_admin)
):
    """Reject a deposit"""
    return await reject_deposit_ctrl(deposit_id, payload, current_admin)


@deposit_router.post("/admin/deposits/bulk-approve")
async def bulk_approve_deposits(
    approval_data: BulkApproval,
    current_admin: Dict = Depends(get_current_admin)
):
    """Bulk approve or reject deposits"""
    return await bulk_approve_deposits_ctrl(approval_data, current_admin)


@deposit_router.post("/admin/deposits/{deposit_id}/send-email")
async def send_deposit_email(
    deposit_id: str,
    request: SendDepositEmailRequest = None,
    current_admin: Dict = Depends(get_current_admin)
):
    """
    Send email notification for a specific deposit.
    Can include a custom message.
    """
    custom_message = request.customMessage if request else None
    return await send_deposit_notification_email(deposit_id, custom_message)

