from fastapi import APIRouter, Depends, Query
from typing import Dict, Literal, Any, Optional, List
from utils.utils import get_current_admin

from utils.utils import get_current_user
from models.withdrawal_models import (
    WithdrawalRequestCreate, 
    WithdrawalResponse, 
    WithdrawalApproval,
    AdminManualWithdrawalCreate
)
from controllers.withdrawal_controller import (
    create_withdrawal_request,
    can_user_withdraw_amount,
    list_admin_withdrawals,
    approve_or_reject_withdrawal,
    admin_create_manual_withdrawal_ctrl,
    delete_manual_withdrawal_ctrl
)

withdrawals_router = APIRouter(
    prefix="/api",
    tags=["WITHDRAWALS"],
)
admin_withdrawals_router = APIRouter(
    prefix="/api/admin",
    tags=["ADMIN WITHDRAWALS"],
)

@withdrawals_router.post("/withdrawals", response_model=WithdrawalResponse)
async def create_withdrawal_route(
    withdrawal_data: WithdrawalRequestCreate,
    current_user: Dict = Depends(get_current_user),
):
    """
    Create a withdrawal request.
    Uses full business logic from controller (KYC, wallet, lock-in, etc.).
    """
    return await create_withdrawal_request(withdrawal_data, current_user)


@withdrawals_router.get("/withdrawals/can-withdraw")
async def can_withdraw_route(
    balance_type: Literal["capital", "earnings", "networking"] = Query(..., alias="type"),
    amount: float = Query(...),
    current_user: Dict = Depends(get_current_user),
) -> Dict[str, Any]:
    """
    Check if the user CAN withdraw a given amount for a given type,
    without actually creating a withdrawal request.

    Example:
      GET /api/withdrawals/can-withdraw?type=capital&amount=5000
    """
    check = await can_user_withdraw_amount(
        user_id=current_user.get("id") or str(current_user.get("_id")),
        balance_type=balance_type,
        amount=amount,
    )

    return check


@admin_withdrawals_router.get("/withdrawals", response_model=List[WithdrawalResponse])
async def get_admin_withdrawals(
    status: Optional[str] = None,
    current_admin: Dict = Depends(get_current_admin),
):
    """
    Admin list of withdrawals:
    - Joins withdrawal_requests + users + beneficiaries
    - Returns frontend-friendly records
    """
    return await list_admin_withdrawals(status=status)


@admin_withdrawals_router.post("/withdrawals/{withdrawal_id}/approve")
async def approve_withdrawal_route(
    withdrawal_id: str,
    approval_data: WithdrawalApproval,
    current_admin: Dict = Depends(get_current_admin),
):
    """
    Admin approve / reject endpoint.
    Frontend uses:
      POST /api/admin/withdrawals/{withdrawalId}/approve
      body: { status: "approved" | "rejected", remarks?, paymentReference? }
    """
    return await approve_or_reject_withdrawal(
        withdrawal_id=withdrawal_id,
        approval_data=approval_data,
        current_admin=current_admin,
    )


@admin_withdrawals_router.post("/withdrawals/create-manual")
async def create_manual_withdrawal(
    data: AdminManualWithdrawalCreate,
    current_admin: Dict = Depends(get_current_admin)
):
    """Admin creates a manual withdrawal for any user"""
    return await admin_create_manual_withdrawal_ctrl(data, current_admin)


@admin_withdrawals_router.delete("/withdrawals/{withdrawal_id}")
async def delete_manual_withdrawal(
    withdrawal_id: str,
    current_admin: Dict = Depends(get_current_admin)
):
    """Delete a manual withdrawal entry and revert changes"""
    return await delete_manual_withdrawal_ctrl(withdrawal_id, current_admin)


