from typing import Dict, List
from fastapi import APIRouter, Depends, HTTPException
from controllers.mlm_controller import get_rewards_table
from models.mlm_models import (
    MLMSubscriptionCreate,
    MLMSubscriptionResponse,
    MLMDashboardResponse
)
from controllers.mlm_controller import (
    create_mlm_subscription_controller,
    get_mlm_dashboard_controller,
    get_mlm_rewards_controller,
    get_mlm_team_controller
)
from services.mlm_service import count_active_direct_referrals
from utils.utils import get_current_user
from config.config import db

mlm_router = APIRouter(prefix="/api/mlm", tags=["MLM"])


@mlm_router.post("/subscribe", response_model=MLMSubscriptionResponse)
async def create_mlm_subscription(
    subscription_data: MLMSubscriptionCreate,
    current_user: Dict = Depends(get_current_user)
):
    """
    Create MLM subscription after deposit approval.
    Requires 5 active direct referrals.
    """
    return await create_mlm_subscription_controller(subscription_data, current_user)


@mlm_router.get("/dashboard", response_model=MLMDashboardResponse)
async def get_mlm_dashboard(
    current_user: Dict = Depends(get_current_user)
):
    """
    Get complete MLM dashboard with:
    - Current level and rewards
    - Team members
    - Earnings (monthly and total)
    - Next reward requirements
    """
    return await get_mlm_dashboard_controller(current_user)


@mlm_router.get("/rewards")
async def get_rewards_table():
    """Get MLM rewards table with all 10 levels"""
    return await get_mlm_rewards_controller()


@mlm_router.get("/team")
async def get_team_details(
    current_user: Dict = Depends(get_current_user)
):
    """
    Get detailed team information:
    - Direct referrals
    - Total team size
    - Team members with their stats
    """
    return await get_mlm_team_controller(current_user)


@mlm_router.get("/debug/referrals")
async def debug_referrals(
    current_user: Dict = Depends(get_current_user)
):
    """
    DEBUG ENDPOINT: Get detailed information about referrals and deposits
    """
    user_id = current_user["id"]
    
    # Get user to find both _id and id
    user_doc = await db.users.find_one({"id": user_id})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_object_id = str(user_doc.get("_id"))
    
    # Check current user's deposits
    user_deposits = await db.deposits.find({
        "userId": user_id
    }).to_list(length=None)
    
    user_active_deposits = [d for d in user_deposits if d.get("status") == "active"]
    
    # Get all direct referrals - search by both id and _id
    direct_referrals = await db.users.find({
        "$or": [
            {"referrerId": user_id},
            {"referrerId": user_object_id}
        ]
    }).to_list(length=None)
    
    referral_details = []
    for ref in direct_referrals:
        ref_id = ref.get("id") or str(ref.get("_id"))
        
        # Get deposits for this referral
        deposits = await db.deposits.find({
            "userId": ref_id
        }).to_list(length=None)
        
        # Get active deposits
        active_deposits = await db.deposits.find({
            "userId": ref_id,
            "status": "active"
        }).to_list(length=None)
        
        referral_details.append({
            "userId": ref_id,
            "name": ref.get("name"),
            "email": ref.get("email"),
            "phone": ref.get("phone"),
            "totalDeposits": len(deposits),
            "activeDeposits": len(active_deposits),
            "depositDetails": [
                {
                    "id": d.get("id"),
                    "amount": d.get("amount"),
                    "status": d.get("status"),
                    "createdAt": d.get("createdAt")
                }
                for d in deposits
            ]
        })
    
    # Count active referrals
    active_count = await count_active_direct_referrals(user_id)
    
    return {
        "userId": user_id,
        "userObjectId": user_object_id,
        "userName": user_doc.get("name"),
        "userDeposits": {
            "total": len(user_deposits),
            "active": len(user_active_deposits),
            "hasActiveDeposit": len(user_active_deposits) > 0,
            "deposits": [
                {
                    "id": d.get("id"),
                    "amount": d.get("amount"),
                    "status": d.get("status"),
                    "createdAt": d.get("createdAt")
                }
                for d in user_deposits
            ]
        },
        "totalDirectReferrals": len(direct_referrals),
        "activeDirectReferrals": active_count,
        "requiredForMLM": 5,
        "canActivateMLM": active_count >= 5 and len(user_active_deposits) > 0,
        "referrals": referral_details
    }


@mlm_router.get("/earnings/{user_id}")
async def get_user_mlm_earnings(
    user_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """Get MLM earnings history for a user"""
    # Only allow users to see their own earnings (or admin)
    if current_user["id"] != user_id and current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    earnings = await db.mlm_earnings.find(
        {"userId": user_id}
    ).sort("date", -1).to_list(length=100)
    
    # Calculate totals
    total = sum(e.get("mlmEarning", 0) for e in earnings)
    
    return {
        "success": True,
        "earnings": earnings,
        "total": round(total, 2)
    }