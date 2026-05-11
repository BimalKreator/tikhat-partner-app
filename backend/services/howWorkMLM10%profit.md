
##mlm.services.py

from typing import Dict, List, Optional
from datetime import datetime, timezone
from config.config import db
import uuid


def generate_unique_id() -> str:
    """Generate a unique ID using UUID4"""
    return str(uuid.uuid4())


async def get_rewards_table() -> List[Dict]:
    """
    Get milestone rewards table with all 10 levels.
    Each level has team size requirements for progression.
    """
    rewards = [
        {
            "level": 1,
            "title": "Associate",
            "profitSharePercent": 10.0,
            "requiredTeam": 5,
            "cashRewardUsd": 0,
            "physicalReward": "Smart Watch",
            "imageUrl": "https://images.unsplash.com/photo-1617043983671-adaadcaa2460?q=80&w=1170&auto=format&fit=crop",
            "isActive": True
        },
        {
            "level": 2,
            "title": "Bronze",
            "profitSharePercent": 9.0,
            "requiredTeam": 25,
            "cashRewardUsd": 0,
            "physicalReward": "Lenovo Tab + 3N Bangkok Trip",
            "imageUrl": "https://images.unsplash.com/photo-1542751110-97427bbecf20?q=80&w=1084&auto=format&fit=crop",
            "isActive": True
        },
        {
            "level": 3,
            "title": "Silver",
            "profitSharePercent": 8.0,
            "requiredTeam": 125,
            "cashRewardUsd": 0,
            "physicalReward": "HP Laptop + 3N Malaysia Trip",
            "imageUrl": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8",
            "isActive": True
        },
        {
            "level": 4,
            "title": "Gold",
            "profitSharePercent": 7.0,
            "requiredTeam": 625,
            "cashRewardUsd": 0,
            "physicalReward": "TVS iQube + 3N Singapore Trip",
            "imageUrl": "https://www.tvsmotor.com/electric-scooters/tvs-iqube/-/media/Vehicles/Feature/Iqube/Variant/TVS-iQube-O9/Color_Images/Pearl-White/pearl_white02.webp",
            "isActive": True
        },
        {
            "level": 5,
            "title": "Platinum",
            "profitSharePercent": 6.0,
            "requiredTeam": 3125,
            "cashRewardUsd": 0,
            "physicalReward": "Royal Enfield Super Meteor 650 + 5N Dubai Trip",
            "imageUrl": "https://images.unsplash.com/photo-1663543454316-b5f8917b0278",
            "isActive": True
        },
        {
            "level": 6,
            "title": "Diamond",
            "profitSharePercent": 5.0,
            "requiredTeam": 15625,
            "cashRewardUsd": 0,
            "physicalReward": "Tata Punch EV + 5N Italy Trip",
            "imageUrl": "https://s7ap1.scene7.com/is/image/tatapassenger/punch-ev-empowered-oxide-1?$L-396-222-D$&fit=crop&fmt=webp",
            "isActive": True
        },
        {
            "level": 7,
            "title": "Elite",
            "profitSharePercent": 4.0,
            "requiredTeam": 78125,
            "cashRewardUsd": 0,
            "physicalReward": "Mahindra BE6 + 5N UK Trip",
            "imageUrl": "https://static.caronphone.com/public/brands/20/612/2527/2527_1732954076.webp",
            "isActive": True
        },
        {
            "level": 8,
            "title": "Legend",
            "profitSharePercent": 3.0,
            "requiredTeam": 390625,
            "cashRewardUsd": 0,
            "physicalReward": "BMW 5 Series + 7N Russia Trip (Family)",
            "imageUrl": "https://www.evoindia.com/evoindia/2021-10/24e65d75-ad74-455c-988b-f24321d8bc31/P90441182_highRes_bmw_530i_m_sport_car__1_.jpg",
            "isActive": True
        },
        {
            "level": 9,
            "title": "Crown",
            "profitSharePercent": 2.0,
            "requiredTeam": 1953125,
            "cashRewardUsd": 0,
            "physicalReward": "₹2.5 Cr Villa (Hometown) + 7N Australia Trip (Family)",
            "imageUrl": "https://images.unsplash.com/photo-1564013799919-ab600027ffc6",
            "isActive": True
        },
        {
            "level": 10,
            "title": "Emperor",
            "profitSharePercent": 1.0,
            "requiredTeam": 9765625,
            "cashRewardUsd": 0,
            "physicalReward": "₹5 Cr Luxury Villa (Dubai) + 7N USA Trip (Family)",
            "imageUrl": "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2",
            "isActive": True
        }
    ]
    
    return rewards


async def count_active_direct_referrals(user_id: str) -> int:
    """
    Count direct referrals who have active deposits.
    This is a helper function used by multiple parts of the system.
    """
    # Get user to find both _id and id
    current_user = await db.users.find_one({"id": user_id})
    if not current_user:
        print(f"ERROR: User {user_id} not found")
        return 0
    
    user_object_id = str(current_user.get("_id"))
    
    # Get all direct referrals - search by both id and _id
    direct_referrals = await db.users.find({
        "$or": [
            {"referrerId": user_id},
            {"referrerId": user_object_id}
        ]
    }).to_list(length=None)
    
    print(f"DEBUG: Found {len(direct_referrals)} total direct referrals for user {user_id} (or {user_object_id})")
    
    active_count = 0
    for referral in direct_referrals:
        # Check multiple possible ID fields
        ref_user_id = referral.get("id") or referral.get("_id")
        
        if not ref_user_id:
            print(f"WARNING: Referral has no ID field: {referral}")
            continue
        
        # Convert ObjectId to string if necessary
        ref_user_id = str(ref_user_id)
        
        # Check for active deposit
        has_active_deposit = await db.deposits.find_one({
            "userId": ref_user_id,
            "status": "active"
        })
        
        if has_active_deposit:
            active_count += 1
            print(f"DEBUG: Referral {referral.get('name')} ({ref_user_id}) has active deposit")
        else:
            print(f"DEBUG: Referral {referral.get('name')} ({ref_user_id}) has NO active deposit")
    
    print(f"DEBUG: Total active referrals: {active_count}")
    return active_count


async def activate_mlm_subscription(user_id: str, deposit_id: str) -> Optional[Dict]:
    """
    Activate MLM subscription for a user.
    Requires 5 direct active referrals.
    """
    # Count direct referrals with active deposits
    active_count = await count_active_direct_referrals(user_id)
    
    if active_count < 5:
        print(f"ERROR: User {user_id} has only {active_count}/5 active referrals")
        return None
    
    # Get deposit to link planId
    deposit = await db.deposits.find_one({"id": deposit_id})
    plan_id = deposit.get("planId") if deposit else None
    
    # Create MLM subscription
    mlm_subscription = {
        "id": generate_unique_id(),
        "userId": user_id,
        "depositId": deposit_id,
        "planId": plan_id,
        "currentLevel": 1,
        "currentTitle": "Associate",
        "profitSharePercent": 10.0,
        "totalDirectReferrals": active_count,
        "totalTeamSize": active_count,
        "totalTeamBusiness": 0.0,
        "isActive": True,
        "activatedAt": datetime.now(timezone.utc),
        "createdAt": datetime.now(timezone.utc),
        "updatedAt": datetime.now(timezone.utc)
    }
    
    await db.mlm_subscriptions.insert_one(mlm_subscription)
    
    print(f"SUCCESS: MLM subscription created for user {user_id}")
    return mlm_subscription


async def calculate_team_size(user_id: str) -> int:
    """Calculate total team size (all downline members)"""
    downline = await get_all_downline_members(user_id)
    return len(downline)


async def calculate_team_business(user_id: str) -> float:
    """Calculate total business volume of entire team"""
    downline = await get_all_downline_members(user_id)
    
    total_business = 0.0
    for member_id in downline:
        deposits = await db.deposits.find({
            "userId": member_id,
            "status": "active"
        }).to_list(length=None)
        
        total_business += sum(d.get("amount", 0) for d in deposits)
    
    return total_business


async def get_all_downline_members(user_id: str, visited: set = None) -> List[str]:
    """
    Recursively get all downline members (DFS approach).
    Returns list of user IDs in the downline.
    """
    if visited is None:
        visited = set()
    
    if user_id in visited:
        return []
    
    visited.add(user_id)
    downline = []
    
    # Get user to find both _id and id
    current_user = await db.users.find_one({"id": user_id})
    if not current_user:
        return []
    
    user_object_id = str(current_user.get("_id"))
    
    # Get direct referrals - search by both id and _id
    direct_refs = await db.users.find({
        "$or": [
            {"referrerId": user_id},
            {"referrerId": user_object_id}
        ]
    }).to_list(length=None)
    
    for ref in direct_refs:
        # Handle both 'id' and '_id' fields
        ref_id = ref.get("id") or str(ref.get("_id"))
        
        if ref_id and ref_id not in visited:
            downline.append(ref_id)
            # Recursively get their downline
            sub_downline = await get_all_downline_members(ref_id, visited)
            downline.extend(sub_downline)
    
    return downline


async def check_and_upgrade_level(user_id: str, mlm_subscription_id: str) -> bool:
    """
    Check if user qualifies for level upgrade based on team size.
    Automatically upgrades and creates reward record if eligible.
    """
    mlm_sub = await db.mlm_subscriptions.find_one({"id": mlm_subscription_id})
    if not mlm_sub:
        return False
    
    current_level = mlm_sub.get("currentLevel", 1)
    team_size = mlm_sub.get("totalTeamSize", 0)
    
    rewards_table = await get_rewards_table()
    
    # Check if eligible for next level
    upgraded = False
    for reward in rewards_table:
        if reward["level"] > current_level and team_size >= reward["requiredTeam"]:
            # Upgrade to this level
            await db.mlm_subscriptions.update_one(
                {"id": mlm_subscription_id},
                {
                    "$set": {
                        "currentLevel": reward["level"],
                        "currentTitle": reward["title"],
                        "profitSharePercent": reward["profitSharePercent"],
                        "updatedAt": datetime.now(timezone.utc)
                    }
                }
            )
            
            # Create reward record
            reward_record = {
                "id": generate_unique_id(),
                "userId": user_id,
                "level": reward["level"],
                "title": reward["title"],
                "profitSharePercent": reward["profitSharePercent"],
                "physicalReward": reward["physicalReward"],
                "cashRewardUsd": reward.get("cashRewardUsd", 0),
                "imageUrl": reward["imageUrl"],
                "earnedAt": datetime.now(timezone.utc),
                "claimed": False,
                "createdAt": datetime.now(timezone.utc)
            }
            
            # Check if reward already exists
            existing_reward = await db.mlm_rewards.find_one({
                "userId": user_id,
                "level": reward["level"]
            })
            
            if not existing_reward:
                await db.mlm_rewards.insert_one(reward_record)
            
            upgraded = True
            current_level = reward["level"]
    
    return upgraded


async def distribute_mlm_earnings(
    from_user_id: str,
    from_deposit_id: str,
    net_profit: float,
    date: datetime
) -> Dict:
    """
    ✅ NEW FUNCTION: Distribute 10% of user's daily earning to their sponsor's networkBalance.
    Called from process_daily_earnings_controller after each earning is credited.
    
    Args:
        from_user_id: User who earned the profit
        from_deposit_id: Deposit that generated the profit
        net_profit: Net profit earned by the user
        date: Date of earning
    
    Returns:
        Dict with distribution status
    """
    try:
        # 1. Get the user who earned
        earning_user = await db.users.find_one({"id": from_user_id})
        if not earning_user:
            print(f"MLM: User {from_user_id} not found")
            return {"success": False, "reason": "user_not_found"}
        
        # 2. Get their referrer (sponsor)
        referrer_id = earning_user.get("referrerId")
        if not referrer_id:
            print(f"MLM: User {from_user_id} has no referrer")
            return {"success": False, "reason": "no_referrer"}
        
        # 3. Find referrer by id or _id
        referrer = await db.users.find_one({
            "$or": [
                {"id": referrer_id},
                {"_id": referrer_id}
            ]
        })
        
        if not referrer:
            print(f"MLM: Referrer {referrer_id} not found")
            return {"success": False, "reason": "referrer_not_found"}
        
        sponsor_user_id = referrer.get("id") or str(referrer.get("_id"))
        
        # 4. Check if sponsor has active MLM subscription
        sponsor_mlm = await db.mlm_subscriptions.find_one({
            "userId": sponsor_user_id,
            "isActive": True
        })
        
        if not sponsor_mlm:
            print(f"MLM: Sponsor {sponsor_user_id} has no active MLM subscription")
            return {"success": False, "reason": "sponsor_mlm_inactive"}
        
        # 5. Calculate 10% MLM earning
        profit_share_percent = sponsor_mlm.get("profitSharePercent", 10.0)
        mlm_earning = round(net_profit * (profit_share_percent / 100), 2)
        
        if mlm_earning <= 0:
            print(f"MLM: Calculated earning is 0 or negative")
            return {"success": False, "reason": "zero_earning"}
        
        # 6. Create MLM earning record
        mlm_earning_record = {
            "id": generate_unique_id(),
            "userId": sponsor_user_id,  # Sponsor earns
            "mlmSubscriptionId": sponsor_mlm["id"],
            "fromUserId": from_user_id,  # Team member who generated profit
            "fromDepositId": from_deposit_id,
            "date": date,
            "baseNetProfit": net_profit,
            "profitSharePercent": profit_share_percent,
            "mlmEarning": mlm_earning,
            "level": sponsor_mlm.get("currentLevel", 1),
            "balanceType": "networking",
            "createdAt": datetime.now(timezone.utc)
        }
        
        await db.mlm_earnings.insert_one(mlm_earning_record)
        
        # 7. Update sponsor's wallet networkBalance
        wallet_update = await db.wallets.update_one(
            {"userId": sponsor_user_id},
            {
                "$inc": {"networkBalance": mlm_earning},
                "$set": {"updatedAt": datetime.now(timezone.utc)}
            }
        )
        
        if wallet_update.modified_count == 0:
            print(f"MLM WARNING: Wallet not updated for sponsor {sponsor_user_id}")
        
        print(f"MLM SUCCESS: ₹{mlm_earning} credited to {sponsor_user_id}'s networkBalance from {from_user_id}")
        
        return {
            "success": True,
            "sponsorId": sponsor_user_id,
            "mlmEarning": mlm_earning,
            "profitSharePercent": profit_share_percent
        }
        
    except Exception as e:
        print(f"MLM ERROR: {str(e)}")
        return {"success": False, "reason": str(e)}


You want: When a user earns daily profit from their deposit, 10% of their referrer's (sponsor's) earning should go to the referrer's networkBalance.
Let me create an updated mlm_service.py with a new function to handle this MLM distribution:Updated MLM Service - distribute_mlm_earningsCode from typing import Dict, List, Optional
from datetime import datetime, timezone
from config.config import db
import uuid


def generate_unique_id() -> str:
    """Generate a unique ID using UUID4"""
    return str(uuid.uuid4())


async def get_rewardNow the key changes I made:
✅ What Changed:

New distribute_mlm_earnings function that:

Takes the earning user's ID, deposit ID, net profit, and date
Finds their referrer (sponsor)
Checks if sponsor has active MLM subscription
Calculates 10% (or their current level's profit share %) of the net profit
Credits it to sponsor's networkBalance (NOT earningsBalance)
Creates an MLM earning record for tracking
Does NOT affect the earning user's balance at all


Already integrated in your earning_controller.py - I can see you already have this code:

python# ✅ NEW: Distribute MLM earnings to sponsor
try:
    await distribute_mlm_earnings(
        from_user_id=user_id,
        from_deposit_id=deposit_id,
        net_profit=earning_data["netProfit"],
        date=today
    )
    mlm_distributed += 1
    print(f"MLM earnings distributed for deposit {deposit_id}")
except Exception as mlm_error:
    print(f"MLM distribution error for deposit {deposit_id}: {mlm_error}")
📊 Example Flow:
User A (referred by User B):

Deposits ₹100,000
Daily earning: ₹350 (net profit)
User A's earningsBalance → +₹350 (full amount)

User B (sponsor with active MLM):

Gets 10% of User A's earning
User B's networkBalance → +₹35 (10% of ₹350)
User A's earning is NOT reduced

🔍 Key Points:

✅ User's earningsBalance gets full amount (not reduced)
✅ Sponsor's networkBalance gets 10% extra (bonus from referral)
✅ Only works if sponsor has active MLM subscription
✅ Creates tracking record in mlm_earnings collection
✅ Uses sponsor's current profitSharePercent (10%, 9%, 8%... based on level)

This is now ready to use! The MLM distribution will happen automatically every time the daily earning cron runs. 🎯