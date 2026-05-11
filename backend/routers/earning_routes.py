from fastapi import APIRouter, HTTPException, Query, Depends
from typing import Optional, Dict
from datetime import datetime, timezone

from controllers.earning_controller import (
    process_daily_earnings_controller,
    get_user_earnings_controller,
    get_earnings_summary_controller,
    get_current_user_earnings_controller,
    get_admin_platform_stats_controller,
    send_daily_earnings_emails_controller,
    get_active_users_controller,
    update_user_earning_percentage,
    get_admin_user_details_controller,
    backfill_earnings_controller
)
from pydantic import BaseModel
from controllers.withdrawal_controller import (
    request_earnings_lockin_change,
    get_user_lockin_info,
    admin_update_user_lockin_period,
    admin_process_lockin_request
)
from utils.utils import get_current_user, get_current_admin

earning_router = APIRouter(prefix="", tags=["earnings"])


class UpdateEarningPeriodRequest(BaseModel):
    requestedPeriod: str

class BackfillRequest(BaseModel):
    userId: str
    depositId: str
    startDate: str
    endDate: str


@earning_router.get("/admin/users/{user_id}/details")
async def get_user_details_admin(
    user_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    [ADMIN] Get full details for a user (Deposits, Withdrawals, Earnings)
    """
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Access denied. Admin only.")
        
    return await get_admin_user_details_controller(user_id)


@earning_router.post("/process-daily")
async def process_daily():
    """
    Process daily earnings for all active deposits.
    Call this via cron job once per day.
    """
    result = await process_daily_earnings_controller()
    return {"success": True, "data": result}


@earning_router.get("/my-earnings")
async def get_my_earnings(
    from_date: Optional[str] = Query(None),
    to_date: Optional[str] = Query(None),
    current_user: Dict = Depends(get_current_user)
):
    """Get earnings for current logged in user"""
    return await get_current_user_earnings_controller(
        current_user,
        from_date,
        to_date
    )


@earning_router.get("/user/{user_id}")
async def get_user_earnings(
    user_id: str,
    from_date: Optional[str] = Query(None),
    to_date: Optional[str] = Query(None)
):
    """Get earnings for a specific user (admin use)"""
    return await get_user_earnings_controller(user_id, from_date, to_date)


@earning_router.get("/summary")
async def get_my_summary(
    current_user: Dict = Depends(get_current_user)
):
    """Get earnings summary for current user"""
    return await get_earnings_summary_controller(current_user["id"])


@earning_router.get("/summary/{user_id}")
async def get_user_summary(user_id: str):
    """Get earnings summary for a specific user (admin use)"""
    return await get_earnings_summary_controller(user_id)

@earning_router.get("/admin/stats")
async def get_platform_stats(
    from_date: Optional[str] = Query(None),
    to_date: Optional[str] = Query(None),
    current_admin: Dict = Depends(get_current_admin)
):
    """
    [ADMIN] Platform-wide earnings stats
    """
    return await get_admin_platform_stats_controller(
        from_date=from_date,
        to_date=to_date
    )


@earning_router.post("/send-daily-emails")
async def trigger_daily_earnings_emails():
    """
    Manually trigger daily earnings emails.
    This endpoint is also called by cron job at 6 PM daily.
    """
    result = await send_daily_earnings_emails_controller()
    return result


# In your router file
@earning_router.get("/admin/active-users")
async def get_active_users(
    from_date: Optional[str] = Query(None),
    to_date: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """
    [ADMIN] Get active users within a date range
    """
    
    return await get_active_users_controller(from_date, to_date)


@earning_router.put("/admin/users/{user_id}/earning-percentage")
async def update_user_percentage(
    user_id: str,
    request_body: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    [ADMIN] Update earning percentage for a specific user
    
    Request body:
    {
        "earningPercentage": 8.0
    }
    """
    # Admin validation
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Admin only."
        )
    
    earning_percentage = request_body.get("earningPercentage")
    
    if earning_percentage is None:
        raise HTTPException(
            status_code=400,
            detail="earningPercentage is required in request body"
        )
    
    return await update_user_earning_percentage(user_id, earning_percentage)


@earning_router.get("/earnings/lockin-info")
async def get_lockin_info(
    current_user: dict = Depends(get_current_user)
):
    """
    Get lock-in period information for current user
    """
    return await get_user_lockin_info(current_user["id"])



# ✅ FIXED: Correct endpoint with request body
@earning_router.post("/earnings/request-lockin-change")
async def request_lockin_change(
    request_body: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    Request a change in lock-in period for the user
    
    Request body:
    {
        "requestedPeriod": "monthly"  # weekly, biweekly, monthly, quarterly
    }
    """
    requested_period = request_body.get("requestedPeriod")
    
    if not requested_period:
        raise HTTPException(
            status_code=400,
            detail="requestedPeriod is required in request body"
        )
    
    valid_periods = ["weekly", "monthly", "bimonthly", "quarterly", "halfyearly", "yearly"]
    if requested_period not in valid_periods:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid period. Must be one of: {', '.join(valid_periods)}"
        )
    
    return await request_earnings_lockin_change(
        user_id=current_user["id"],
        requested_period=requested_period,
        current_user=current_user
    )

# ✅ NEW: Add endpoint to get pending lock-in requests (admin only)
@earning_router.get("/earnings/admin/lockin-requests")
async def get_lockin_requests(
    status: Optional[str] = Query(None, description="Filter by status: pending, approved, rejected"),
    current_user: dict = Depends(get_current_user)
):
    """
    [ADMIN] Get all lock-in period change requests
    """
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Admin only."
        )
    
    from controllers.withdrawal_controller import list_admin_lockin_requests
    return await list_admin_lockin_requests(status)


# ✅ NEW: Add endpoint to process lock-in request (admin only)
@earning_router.post("/earnings/admin/lockin-requests/{request_id}/process")
async def process_lockin_request(
    request_id: str,
    request_body: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    [ADMIN] Approve or reject lock-in period change request
    
    Request body:
    {
        "approved": true/false,
        "remarks": "Optional remarks"
    }
    """
    if current_user.get("role") != "admin":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Admin only."
        )
    
    approved = request_body.get("approved")
    remarks = request_body.get("remarks")
    
    if approved is None:
        raise HTTPException(
            status_code=400,
            detail="approved (true/false) is required in request body"
        )
    
    return await admin_process_lockin_request(
        request_id=request_id,
        approved=approved,
        remarks=remarks,
        current_admin=current_user
    )


@earning_router.put("/admin/users/{user_id}/earning-period")
async def admin_update_period(
    user_id: str,
    request_data: UpdateEarningPeriodRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    [ADMIN] Directly update earning lock-in period for a specific user
    """
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Access denied. Admin only.")
    
    requested_period = request_data.requestedPeriod
    if not requested_period:
        raise HTTPException(status_code=400, detail="requestedPeriod is required")
        
    return await admin_update_user_lockin_period(
        user_id=user_id,
        requested_period=requested_period,
        current_admin=current_user
    )


@earning_router.post("/admin/backfill-earnings")
async def backfill_earnings(
    request: BackfillRequest,
    current_admin: dict = Depends(get_current_admin)
):
    """
    [ADMIN] Backfill earnings for a user between two dates
    """
    return await backfill_earnings_controller(
        user_id=request.userId,
        deposit_id=request.depositId,
        start_date_str=request.startDate,
        end_date_str=request.endDate
    )

