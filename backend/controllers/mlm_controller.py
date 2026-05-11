from fastapi import HTTPException, Depends
from typing import Dict, List, Optional
from datetime import datetime, timezone, timedelta
from config.config import db
from models.mlm_models import (
    MLMSubscriptionCreate, 
    MLMSubscriptionResponse,
    MLMDashboardResponse,
    MLMTeamMember,
    MLMReward
)
from services.mlm_service import (
    activate_mlm_subscription,
    get_rewards_table,
    calculate_team_size,
    calculate_team_business,
    get_all_downline_members,
    check_and_upgrade_level,
    count_active_direct_referrals
)
from utils.utils import get_current_user


async def create_mlm_subscription_controller(
    subscription_data: MLMSubscriptionCreate,
    current_user: Dict = Depends(get_current_user)
) -> MLMSubscriptionResponse:
    """
    Create MLM subscription for a user after deposit approval.
    Requires 5 direct active referrals.
    """
    user_id = current_user["id"]
    deposit_id = subscription_data.depositId
    
    # If no depositId provided, find any active deposit for this user
    if not deposit_id:
        deposit = await db.deposits.find_one({
            "userId": user_id,
            "status": "active"
        })
        if deposit:
            deposit_id = deposit.get("id")
    else:
        # Verify deposit exists and belongs to user
        deposit = await db.deposits.find_one({
            "id": deposit_id,
            "userId": user_id,
            "status": "active"
        })
    
    if not deposit:
        raise HTTPException(
            status_code=404,
            detail="You need an active deposit to activate MLM. Please make a deposit first."
        )
    
    # Check if MLM subscription already exists
    existing = await db.mlm_subscriptions.find_one({
        "userId": user_id,
        "depositId": deposit_id
    })
    
    if existing:
        raise HTTPException(
            status_code=400,
            detail="MLM subscription already exists for this deposit"
        )
    
    # Check active referrals count before attempting activation
    active_count = await count_active_direct_referrals(user_id)
    
    if active_count < 5:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot activate MLM. You have {active_count}/5 active direct referrals. You need {5 - active_count} more active referrals to activate MLM."
        )
    
    # Activate subscription
    mlm_sub = await activate_mlm_subscription(user_id, deposit_id)
    
    if not mlm_sub:
        raise HTTPException(
            status_code=500,
            detail="Failed to create MLM subscription. Please contact support."
        )
    
    # Get next level info
    next_level = None
    if mlm_sub["isActive"]:
        current_level = mlm_sub.get("currentLevel", 1)
        rewards = await get_rewards_table()
        if current_level < len(rewards):
            next_reward = rewards[current_level]
            next_level = {
                "level": next_reward["level"],
                "title": next_reward["title"],
                "requiredTeam": next_reward["requiredTeam"],
                "currentTeam": mlm_sub.get("totalTeamSize", 0)
            }
    
    return MLMSubscriptionResponse(
        id=mlm_sub["id"],
        userId=mlm_sub["userId"],
        depositId=mlm_sub["depositId"],
        currentLevel=mlm_sub["currentLevel"],
        currentTitle=mlm_sub["currentTitle"],
        profitSharePercent=mlm_sub["profitSharePercent"],
        totalDirectReferrals=mlm_sub["totalDirectReferrals"],
        totalTeamSize=mlm_sub["totalTeamSize"],
        totalTeamBusiness=mlm_sub["totalTeamBusiness"],
        isActive=mlm_sub["isActive"],
        nextLevel=next_level,
        activatedAt=mlm_sub.get("activatedAt") or mlm_sub["createdAt"]
    )


async def get_mlm_dashboard_controller(
    current_user: Dict = Depends(get_current_user)
) -> MLMDashboardResponse:
    """Get complete MLM dashboard for user"""
    user_id = current_user["id"]
    
    # Get active MLM subscription
    mlm_sub = await db.mlm_subscriptions.find_one({
        "userId": user_id,
        "isActive": True
    })
    
    if not mlm_sub:
        raise HTTPException(
            status_code=404,
            detail="No active MLM subscription found. You need 5 active direct referrals."
        )
    
    # Recalculate team stats
    team_size = await calculate_team_size(user_id)
    team_business = await calculate_team_business(user_id)
    
    # Update stats in database
    await db.mlm_subscriptions.update_one(
        {"id": mlm_sub["id"]},
        {
            "$set": {
                "totalTeamSize": team_size,
                "totalTeamBusiness": team_business,
                "updatedAt": datetime.now(timezone.utc)
            }
        }
    )
    
    # Check for level upgrade
    await check_and_upgrade_level(user_id, mlm_sub["id"])
    
    # Reload subscription
    mlm_sub = await db.mlm_subscriptions.find_one({"id": mlm_sub["id"]})
    
    # Get team members
    team_member_ids = await get_all_downline_members(user_id)
    team_members = []
    
    for member_id in team_member_ids[:100]:  # Limit to first 100 for performance
        user = await db.users.find_one({"id": member_id})
        if not user:
            continue
        
        # Get member's MLM info
        member_mlm = await db.mlm_subscriptions.find_one({
            "userId": member_id,
            "isActive": True
        })
        
        # Get member's total business
        member_deposits = await db.deposits.find({
            "userId": member_id,
            "status": "active"
        }).to_list(length=None)
        
        member_business = sum(d.get("amount", 0) for d in member_deposits)
        
        team_members.append(MLMTeamMember(
            userId=member_id,
            name=user.get("name", "Unknown"),
            email=user.get("email", ""),
            phone=user.get("phone", ""),
            level=1,  # Simplified, would need depth calculation
            joinedAt=user.get("createdAt"),
            totalBusiness=member_business,
            isActive=bool(member_mlm),
            currentMLMLevel=member_mlm.get("currentLevel", 0) if member_mlm else 0,
            currentMLMTitle=member_mlm.get("currentTitle", "Pending") if member_mlm else "Pending"
        ))
    
    # Get earnings
    month_start = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    monthly_earnings_pipeline = [
        {
            "$match": {
                "userId": user_id,
                "date": {"$gte": month_start}
            }
        },
        {
            "$group": {
                "_id": None,
                "total": {"$sum": "$mlmEarning"}
            }
        }
    ]
    
    monthly_result = await db.mlm_earnings.aggregate(monthly_earnings_pipeline).to_list(length=1)
    monthly_earnings = monthly_result[0]["total"] if monthly_result else 0.0
    
    total_earnings_pipeline = [
        {
            "$match": {"userId": user_id}
        },
        {
            "$group": {
                "_id": None,
                "total": {"$sum": "$mlmEarning"}
            }
        }
    ]
    
    total_result = await db.mlm_earnings.aggregate(total_earnings_pipeline).to_list(length=1)
    total_earnings = total_result[0]["total"] if total_result else 0.0
    
    # Get rewards earned
    rewards = await db.mlm_rewards.find({
        "userId": user_id
    }).sort("level", 1).to_list(length=None)
    
    rewards_list = [MLMReward(**r) for r in rewards]
    
    # Get next reward
    next_reward = None
    current_level = mlm_sub.get("currentLevel", 1)
    rewards_table = await get_rewards_table()
    
    if current_level < len(rewards_table):
        next_reward_data = rewards_table[current_level]
        next_reward = {
            "level": next_reward_data["level"],
            "title": next_reward_data["title"],
            "requiredTeam": next_reward_data["requiredTeam"],
            "currentTeam": team_size,
            "physicalReward": next_reward_data["physicalReward"],
            "profitSharePercent": next_reward_data["profitSharePercent"]
        }
    
    # Build response
    subscription_response = MLMSubscriptionResponse(
        id=mlm_sub["id"],
        userId=mlm_sub["userId"],
        depositId=mlm_sub["depositId"],
        currentLevel=mlm_sub["currentLevel"],
        currentTitle=mlm_sub["currentTitle"],
        profitSharePercent=mlm_sub["profitSharePercent"],
        totalDirectReferrals=mlm_sub["totalDirectReferrals"],
        totalTeamSize=team_size,
        totalTeamBusiness=team_business,
        isActive=mlm_sub["isActive"],
        nextLevel=next_reward,
        activatedAt=mlm_sub.get("activatedAt") or mlm_sub["createdAt"]
    )
    
    return MLMDashboardResponse(
        subscription=subscription_response,
        teamMembers=team_members,
        monthlyEarnings=round(monthly_earnings, 2),
        totalEarnings=round(total_earnings, 2),
        rewardsEarned=rewards_list,
        nextReward=next_reward
    )


async def get_mlm_rewards_controller() -> List[Dict]:
    """Get MLM rewards table"""
    return await get_rewards_table()


async def get_mlm_team_controller(
    current_user: Dict = Depends(get_current_user)
) -> Dict:
    """Get detailed team information"""
    user_id = current_user["id"]
    
    # Get user to find both _id and id
    user_doc = await db.users.find_one({"id": user_id})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_object_id = str(user_doc.get("_id"))
    
    # Get all team members
    team_member_ids = await get_all_downline_members(user_id)
    
    # Get direct referrals - search by both id and _id
    direct_refs = await db.users.find({
        "$or": [
            {"referrerId": user_id},
            {"referrerId": user_object_id}
        ]
    }).to_list(length=None)
    active_direct_count = await count_active_direct_referrals(user_id)
    
    team_details = []
    for member_id in team_member_ids:
        user = await db.users.find_one({"id": member_id})
        if not user:
            continue
        
        member_mlm = await db.mlm_subscriptions.find_one({
            "userId": member_id,
            "isActive": True
        })
        
        deposits = await db.deposits.find({
            "userId": member_id,
            "status": "active"
        }).to_list(length=None)
        
        team_details.append({
            "userId": member_id,
            "name": user.get("name"),
            "email": user.get("email"),
            "phone": user.get("phone"),
            "isDirect": member_id in [r.get("id") or str(r.get("_id")) for r in direct_refs],
            "totalBusiness": sum(d.get("amount", 0) for d in deposits),
            "mlmLevel": member_mlm.get("currentLevel", 0) if member_mlm else 0,
            "mlmTitle": member_mlm.get("currentTitle", "Pending") if member_mlm else "Pending",
            "joinedAt": user.get("createdAt")
        })
    
    return {
        "success": True,
        "totalTeam": len(team_member_ids),
        "directReferrals": len(direct_refs),
        "activeDirectReferrals": active_direct_count,
        "teamMembers": team_details
    }