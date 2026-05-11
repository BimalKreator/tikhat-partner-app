from config.config import db
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, Query, Depends
from typing import Dict, List, Optional
from services.mlm_service import distribute_mlm_earnings
from services.notification_service import notification_manager
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
import os

# Constants
GST_RATE = 0.05
PLAN_MARGINS = {
    "prime": 0.04,      # 4% margin
    "premium": 0.08     # 8% margin
}


def calculate_daily_earning(capital: float, plan_type: str) -> dict:
    """
    Calculate daily earning based on capital and plan type.
    
    Formula:
    - Cost = Capital / 30
    - Cost GST = Cost × 5%
    - Cost Price (CP) = Cost + Cost GST
    - Sales = Cost + (Cost × Margin%)
    - Sales GST = Sales × 5%
    - Sales Price (SP) = Sales + Sales GST
    - Gross Profit (GP) = SP - CP
    - Profit GST = Sales GST - Cost GST
    - Net Profit (NP) = GP - Profit GST
    """
    
    margin = PLAN_MARGINS.get(plan_type.lower(), 0.04)
    
    # Cost calculations
    cost = capital / 30
    cost_gst = cost * GST_RATE
    cost_price = cost + cost_gst
    
    # Sales calculations
    sales = cost * (1 + margin)
    sales_gst = sales * GST_RATE
    sales_price = sales + sales_gst
    
    # Profit calculations
    gross_profit = sales_price - cost_price
    profit_gst = sales_gst - cost_gst
    net_profit = gross_profit - profit_gst
    
    return {
        "cost": round(cost, 2),
        "costGst": round(cost_gst, 2),
        "costPrice": round(cost_price, 2),
        "sales": round(sales, 2),
        "salesGst": round(sales_gst, 2),
        "salesPrice": round(sales_price, 2),
        "grossProfit": round(gross_profit, 2),
        "profitGst": round(profit_gst, 2),
        "netProfit": round(net_profit, 2)
    }


async def get_plan_type(plan_id: str) -> str:
    """Get plan type from planId"""
    try:
        plan = await db.plans.find_one({"id": plan_id})
        if not plan:
            plan = await db.plans.find_one({"_id": plan_id})
        
        if plan:
            return plan.get("name", "prime").lower()
    except Exception as e:
        print(f"Error fetching plan: {e}")
    
    return "prime"


# async def process_daily_earnings_controller() -> Dict:
#     """
#     Process daily earnings for all active capital deposits.
#     Run this via cron job once per day.
#     """
#     today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    
#     print(f"Processing earnings for date: {today}")
    
#     # Get all active capital deposits
#     active_deposits = await db.deposits.find({
#         "balanceType": "capital",
#         "status": "active"
#     }).to_list(length=None)
    
#     print(f"Found {len(active_deposits)} active deposits")
    
#     processed_count = 0
#     total_earnings = 0
    
#     for deposit in active_deposits:
#         user_id = deposit.get("userId")
#         deposit_id = deposit.get("id")
#         plan_id = deposit.get("planId", "")
#         capital = deposit.get("amount", 0)
        
#         if not user_id or not deposit_id or capital <= 0:
#             print(f"Skipping invalid deposit: {deposit_id}")
#             continue
        
#         # Check if already processed today
#         existing = await db.earnings.find_one({
#             "depositId": deposit_id,
#             "date": {
#                 "$gte": today,
#                 "$lt": today + timedelta(days=1)
#             }
#         })
        
#         if existing:
#             print(f"Already processed deposit {deposit_id} for today")
#             continue
        
#         # Get plan type
#         plan_type = await get_plan_type(plan_id)
#         print(f"Processing deposit {deposit_id} - Capital: {capital}, Plan: {plan_type}")
        
#         # Calculate daily earning
#         earning_data = calculate_daily_earning(capital, plan_type)
        
#         # Create earning record
#         import uuid
#         earning = {
#             "id": str(uuid.uuid4()),
#             "userId": user_id,
#             "depositId": deposit_id,
#             "planId": plan_id,
#             "planType": plan_type,
#             "date": today,
#             "cost": earning_data["cost"],
#             "costGst": earning_data["costGst"],
#             "costPrice": earning_data["costPrice"],
#             "sales": earning_data["sales"],
#             "salesGst": earning_data["salesGst"],
#             "salesPrice": earning_data["salesPrice"],
#             "grossProfit": earning_data["grossProfit"],
#             "profitGst": earning_data["profitGst"],
#             "netProfit": earning_data["netProfit"],
#             "balanceType": "earning",
#             "createdAt": datetime.now(timezone.utc),
#             "updatedAt": datetime.now(timezone.utc)
#         }
        
#         try:
#             # Save earning
#             await db.earnings.insert_one(earning)
            
#             # Update wallet earningsBalance
#             wallet_update = await db.wallets.update_one(
#                 {"userId": user_id},
#                 {
#                     "$inc": {"earningsBalance": earning_data["netProfit"]},
#                     "$set": {"updatedAt": datetime.now(timezone.utc)}
#                 }
#             )
            
#             if wallet_update.modified_count == 0:
#                 print(f"Warning: Wallet not found or not updated for user {user_id}")
            
#             processed_count += 1
#             total_earnings += earning_data["netProfit"]
#             print(f"Successfully processed deposit {deposit_id} - Earning: {earning_data['netProfit']}")
            
#         except Exception as e:
#             print(f"Error processing deposit {deposit_id}: {e}")
#             continue
    
#     result = {
#         "processed": processed_count,
#         "totalEarnings": round(total_earnings, 2),
#         "date": today.isoformat()
#     }
#     print(f"Processing complete: {result}")
#     return result
# Update the process_daily_earnings_controller function
# async def process_daily_earnings_controller() -> Dict:
#     """
#     Process daily earnings for all active capital deposits.
#     NOW INCLUDES MLM DISTRIBUTION.
#     Run this via cron job once per day.
#     """
#     today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    
#     print(f"Processing earnings for date: {today}")
    
#     # Get all active capital deposits
#     active_deposits = await db.deposits.find({
#         "balanceType": "capital",
#         "status": "active"
#     }).to_list(length=None)
    
#     print(f"Found {len(active_deposits)} active deposits")
    
#     processed_count = 0
#     total_earnings = 0
#     mlm_distributed = 0
    
#     for deposit in active_deposits:
#         user_id = deposit.get("userId")
#         deposit_id = deposit.get("id")
#         plan_id = deposit.get("planId", "")
#         capital = deposit.get("amount", 0)
        
#         if not user_id or not deposit_id or capital <= 0:
#             print(f"Skipping invalid deposit: {deposit_id}")
#             continue
        
#         # Check if already processed today
#         existing = await db.earnings.find_one({
#             "depositId": deposit_id,
#             "date": {
#                 "$gte": today,
#                 "$lt": today + timedelta(days=1)
#             }
#         })
        
#         if existing:
#             print(f"Already processed deposit {deposit_id} for today")
#             continue
        
#         # Get plan type
#         plan_type = await get_plan_type(plan_id)
#         print(f"Processing deposit {deposit_id} - Capital: {capital}, Plan: {plan_type}")
        
#         # Calculate daily earning
#         earning_data = calculate_daily_earning(capital, plan_type)
        
#         # Create earning record
#         import uuid
#         earning = {
#             "id": str(uuid.uuid4()),
#             "userId": user_id,
#             "depositId": deposit_id,
#             "planId": plan_id,
#             "planType": plan_type,
#             "date": today,
#             "cost": earning_data["cost"],
#             "costGst": earning_data["costGst"],
#             "costPrice": earning_data["costPrice"],
#             "sales": earning_data["sales"],
#             "salesGst": earning_data["salesGst"],
#             "salesPrice": earning_data["salesPrice"],
#             "grossProfit": earning_data["grossProfit"],
#             "profitGst": earning_data["profitGst"],
#             "netProfit": earning_data["netProfit"],
#             "balanceType": "earning",
#             "createdAt": datetime.now(timezone.utc),
#             "updatedAt": datetime.now(timezone.utc)
#         }
        
#         try:
#             # Save earning
#             await db.earnings.insert_one(earning)
            
#             # Update wallet earningsBalance
#             wallet_update = await db.wallets.update_one(
#                 {"userId": user_id},
#                 {
#                     "$inc": {"earningsBalance": earning_data["netProfit"]},
#                     "$set": {"updatedAt": datetime.now(timezone.utc)}
#                 }
#             )
            
#             if wallet_update.modified_count == 0:
#                 print(f"Warning: Wallet not found or not updated for user {user_id}")
            
#             # ✅ NEW: Distribute MLM earnings to sponsor
#             try:
#                 await distribute_mlm_earnings(
#                     from_user_id=user_id,
#                     from_deposit_id=deposit_id,
#                     net_profit=earning_data["netProfit"],
#                     date=today
#                 )
#                 mlm_distributed += 1
#                 print(f"MLM earnings distributed for deposit {deposit_id}")
#             except Exception as mlm_error:
#                 print(f"MLM distribution error for deposit {deposit_id}: {mlm_error}")
            
#             processed_count += 1
#             total_earnings += earning_data["netProfit"]
#             print(f"Successfully processed deposit {deposit_id} - Earning: {earning_data['netProfit']}")
            
#         except Exception as e:
#             print(f"Error processing deposit {deposit_id}: {e}")
#             continue
    
#     result = {
#         "processed": processed_count,
#         "totalEarnings": round(total_earnings, 2),
#         "mlmDistributed": mlm_distributed,
#         "date": today.isoformat()
#     }
#     print(f"Processing complete: {result}")
#     return result

# async def process_daily_earnings_controller() -> Dict:
#     """
#     Process daily earnings for all wallets with capital balance.
#     Fetches data directly from wallet and plan collections.
#     Wallets without planId will use prime plan (4% margin).
#     Minimum earning threshold: 1000 INR
#     Run this via cron job once per day.
#     """
#     today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
#     print(f"Processing earnings for date: {today}")
    
#     # Get all wallets with capital balance > 0
#     # Changed: Removed planId requirement from query
#     wallets_with_capital = await db.wallets.find({
#         "capitalBalance": {"$gt": 0}
#     }).to_list(length=None)
    
#     print(f"Found {len(wallets_with_capital)} wallets with capital balance")
    
#     processed_count = 0
#     skipped_count = 0
#     total_earnings = 0
#     mlm_distributed = 0
    
#     for wallet in wallets_with_capital:
#         user_id = wallet.get("userId")
#         wallet_id = wallet.get("id")
#         plan_id = wallet.get("planId")  # Can be None
#         capital = wallet.get("capitalBalance", 0)
        
#         print(f"\n USER: {user_id} | WALLET: {wallet_id} | PLAN: {plan_id} | CAPITAL: {capital}")
        
#         if not user_id or not wallet_id or capital <= 0:
#             print(f"Skipping invalid wallet: {wallet_id}")
#             continue
        
#         # Check if already processed today for this wallet
#         existing = await db.earnings.find_one({
#             "userId": user_id,
#             "walletId": wallet_id,
#             "date": {
#                 "$gte": today,
#                 "$lt": today + timedelta(days=1)
#             }
#         })
        
#         if existing:
#             print(f"Already processed wallet {wallet_id} for today")
#             continue
        
#         # Get plan details - default to prime if no planId
#         plan_name = "prime"
#         plan_type = "prime"
        
#         if plan_id:
#             # Get plan details from plan collection
#             plan = await db.plans.find_one({"id": plan_id})
#             if plan:
#                 plan_name = plan.get("name", "prime")
#                 plan_type = plan_name.lower()
#             else:
#                 print(f"Plan {plan_id} not found for wallet {wallet_id}, using prime as default")
#         else:
#             print(f"No planId for wallet {wallet_id}, using prime as default")
        
#         print(f"Processing wallet {wallet_id} - Capital: {capital}, Plan: {plan_type}")
        
#         # Calculate daily earning
#         earning_data = calculate_daily_earning(capital, plan_type)
        
#         # Create earning record
#         import uuid
#         earning = {
#             "id": str(uuid.uuid4()),
#             "userId": user_id,
#             "walletId": wallet_id,
#             "planId": plan_id,  # Can be None
#             "planName": plan_name,
#             "planType": plan_type,
#             "date": today,
#             "capital": capital,
#             "cost": earning_data["cost"],
#             "costGst": earning_data["costGst"],
#             "costPrice": earning_data["costPrice"],
#             "sales": earning_data["sales"],
#             "salesGst": earning_data["salesGst"],
#             "salesPrice": earning_data["salesPrice"],
#             "grossProfit": earning_data["grossProfit"],
#             "profitGst": earning_data["profitGst"],
#             "netProfit": earning_data["netProfit"],
#             "balanceType": "earning",
#             "createdAt": datetime.now(timezone.utc),
#             "updatedAt": datetime.now(timezone.utc)
#         }
        
#         try:
#             # Save earning
#             await db.earnings.insert_one(earning)
            
#             # Update wallet earningsBalance
#             wallet_update = await db.wallets.update_one(
#                 {"userId": user_id, "id": wallet_id},
#                 {
#                     "$inc": {"earningsBalance": earning_data["netProfit"]},
#                     "$set": {"updatedAt": datetime.now(timezone.utc)}
#                 }
#             )
            
#             if wallet_update.modified_count == 0:
#                 print(f"Warning: Wallet not updated for user {user_id}")
            
#             # Distribute MLM earnings to sponsor
#             try:
#                 await distribute_mlm_earnings(
#                     from_user_id=user_id,
#                     from_wallet_id=wallet_id,
#                     net_profit=earning_data["netProfit"],
#                     date=today
#                 )
#                 mlm_distributed += 1
#                 print(f"✅ MLM earnings distributed for wallet {wallet_id}")
#             except Exception as mlm_error:
#                 print(f"❌ MLM distribution error for wallet {wallet_id}: {mlm_error}")
            
#             processed_count += 1
#             total_earnings += earning_data["netProfit"]
#             print(f"✅ Successfully processed wallet {wallet_id} - Earning: {earning_data['netProfit']}")
            
#         except Exception as e:
#             print(f"❌ Error processing wallet {wallet_id}: {e}")
#             continue
    
#     result = {
#         "processed": processed_count,
#         "skipped": skipped_count,
#         "totalEarnings": round(total_earnings, 2),
#         "mlmDistributed": mlm_distributed,
#         "date": today.isoformat()
#     }
    
#     print(f"🎉 Processing complete: {result}")
#     return result


async def get_user_earnings_controller(
    user_id: str,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> Dict:
    """Get earnings for a specific user with optional date filter"""
    print(f"Fetching earnings for user: {user_id}")
    print(f"Date range: {from_date} to {to_date}")
    
    query = {"userId": user_id}
    
    # Add date filters if provided
    if from_date or to_date:
        query["date"] = {}
        if from_date:
            try:
                # Parse ISO format date string
                from_dt = datetime.fromisoformat(from_date.replace('Z', '+00:00'))
                from_dt = from_dt.replace(hour=0, minute=0, second=0, microsecond=0)
                query["date"]["$gte"] = from_dt
                print(f"From date parsed: {from_dt}")
            except Exception as e:
                print(f"Error parsing from_date: {e}")
        
        if to_date:
            try:
                # Parse ISO format date string
                to_dt = datetime.fromisoformat(to_date.replace('Z', '+00:00'))
                to_dt = to_dt.replace(hour=23, minute=59, second=59, microsecond=999999)
                query["date"]["$lte"] = to_dt
                print(f"To date parsed: {to_dt}")
            except Exception as e:
                print(f"Error parsing to_date: {e}")
    
    print(f"Query: {query}")
    
    # Fetch earnings
    try:
        earnings = await db.earnings.find(
            query,
            {"_id": 0}
        ).sort("date", -1).to_list(length=None)
        
        print(f"Found {len(earnings)} earnings records")
    except Exception as e:
        print(f"Error fetching earnings: {e}")
        earnings = []
    
    # Format for frontend
    formatted = []
    totals = {
        "totalSales": 0,
        "totalCost": 0,
        "totalGrossProfit": 0,
        "totalNetProfit": 0,
        "totalGSTSales": 0,
        "totalGSTCost": 0,
        "totalGSTProfit": 0
    }
    
    # Track plan type counts
    plan_type_counts = {"prime": 0, "premium": 0}
    
    for e in earnings:
        formatted.append({
            "date": e["date"].strftime("%d %b %Y"),
            "sales": e["salesPrice"],
            "cost": e["costPrice"],
            "grossProfit": e["grossProfit"],
            "netProfit": e["netProfit"],
            "planType": e.get("planType", "prime"),  # Include plan type
            "gst": {
                "sales": e["salesGst"],
                "cost": e["costGst"],
                "profit": e["profitGst"]
            }
        })
        
        # Calculate totals
        totals["totalSales"] += e["salesPrice"]
        totals["totalCost"] += e["costPrice"]
        totals["totalGrossProfit"] += e["grossProfit"]
        totals["totalNetProfit"] += e["netProfit"]
        totals["totalGSTSales"] += e["salesGst"]
        totals["totalGSTCost"] += e["costGst"]
        totals["totalGSTProfit"] += e["profitGst"]
        
        # Count plan types
        plan_type = e.get("planType", "prime").lower()
        
        if "premium" in plan_type or "custom" in plan_type:
            plan_type_counts["premium"] += 1
        else:
            plan_type_counts["prime"] += 1
    
    # Round totals
    for key in totals:
        totals[key] = round(totals[key], 2)
    
    print(f"Returning {len(formatted)} records with totals: {totals}")
    print(f"Plan type distribution: {plan_type_counts}")
    
    return {
        "success": True,
        "data": formatted,
        "totals": totals,
        "planTypeStats": plan_type_counts  # Include plan type stats
    }


async def get_earnings_summary_controller(user_id: str) -> Dict:
    """Get earnings summary for user with plan type breakdown AND today's earnings"""
    
    # Overall totals (existing code)
    pipeline = [
        {"$match": {"userId": user_id}},
        {"$group": {
            "_id": None,
            "totalSales": {"$sum": "$salesPrice"},
            "totalCost": {"$sum": "$costPrice"},
            "totalGrossProfit": {"$sum": "$grossProfit"},
            "totalNetProfit": {"$sum": "$netProfit"},
            "totalGstSales": {"$sum": "$salesGst"},
            "totalGstCost": {"$sum": "$costGst"},
            "totalGstProfit": {"$sum": "$profitGst"},
            "count": {"$sum": 1}
        }}
    ]
    
    result = await db.earnings.aggregate(pipeline).to_list(length=1)
    
    # Plan type breakdown (existing code)
    plan_pipeline = [
        {"$match": {"userId": user_id}},
        {"$group": {
            "_id": "$planType",
            "count": {"$sum": 1},
            "totalNetProfit": {"$sum": "$netProfit"},
            "totalSales": {"$sum": "$salesPrice"}
        }}
    ]
    
    plan_breakdown = await db.earnings.aggregate(plan_pipeline).to_list(length=None)
    
    # Format plan breakdown
    plan_stats = {}
    for item in plan_breakdown:
        plan_type = item["_id"] or "prime"
        plan_stats[plan_type] = {
            "count": item["count"],
            "totalNetProfit": round(item["totalNetProfit"], 2),
            "totalSales": round(item["totalSales"], 2)
        }
    
    # ✅ NEW: Get TODAY'S earnings
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today + timedelta(days=1)
    
    today_pipeline = [
        {"$match": {
            "userId": user_id,
            "date": {"$gte": today, "$lt": today_end}
        }},
        {"$group": {
            "_id": None,
            "todaySales": {"$sum": "$salesPrice"},
            "todayCost": {"$sum": "$costPrice"},
            "todayGrossProfit": {"$sum": "$grossProfit"},
            "todayNetProfit": {"$sum": "$netProfit"},
            "todayGstSales": {"$sum": "$salesGst"},
            "todayGstCost": {"$sum": "$costGst"},
            "todayGstProfit": {"$sum": "$profitGst"},
            "todayCount": {"$sum": 1}
        }}
    ]
    
    today_result = await db.earnings.aggregate(today_pipeline).to_list(length=1)
    
    # ✅ NEW: Today's plan type breakdown
    today_plan_pipeline = [
        {"$match": {
            "userId": user_id,
            "date": {"$gte": today, "$lt": today_end}
        }},
        {"$group": {
            "_id": "$planType",
            "count": {"$sum": 1},
            "totalNetProfit": {"$sum": "$netProfit"},
            "totalSales": {"$sum": "$salesPrice"}
        }}
    ]
    
    today_plan_breakdown = await db.earnings.aggregate(today_plan_pipeline).to_list(length=None)
    
    # Format today's plan breakdown
    today_plan_stats = {}
    for item in today_plan_breakdown:
        plan_type = item["_id"] or "prime"
        
        # Categorize plan types (custom, premium, prime)
        if "custom" in str(plan_type).lower():
            category = "custom"
        elif "premium" in str(plan_type).lower():
            category = "premium"
        else:
            category = "prime"
        
        if category not in today_plan_stats:
            today_plan_stats[category] = {
                "count": 0,
                "totalNetProfit": 0,
                "totalSales": 0
            }
        
        today_plan_stats[category]["count"] += item["count"]
        today_plan_stats[category]["totalNetProfit"] += round(item["totalNetProfit"], 2)
        today_plan_stats[category]["totalSales"] += round(item["totalSales"], 2)
    
    # Build response with both overall and today's data
    if result:
        summary = result[0]
        del summary["_id"]
        summary["planTypeBreakdown"] = plan_stats
        
        # Add today's data
        if today_result:
            today_data = today_result[0]
            del today_data["_id"]
            summary["today"] = {
                "date": today.isoformat(),
                "sales": round(today_data.get("todaySales", 0), 2),
                "cost": round(today_data.get("todayCost", 0), 2),
                "grossProfit": round(today_data.get("todayGrossProfit", 0), 2),
                "netProfit": round(today_data.get("todayNetProfit", 0), 2),
                "gstSales": round(today_data.get("todayGstSales", 0), 2),
                "gstCost": round(today_data.get("todayGstCost", 0), 2),
                "gstProfit": round(today_data.get("todayGstProfit", 0), 2),
                "count": today_data.get("todayCount", 0),
                "planTypeBreakdown": today_plan_stats
            }
        else:
            summary["today"] = {
                "date": today.isoformat(),
                "sales": 0,
                "cost": 0,
                "grossProfit": 0,
                "netProfit": 0,
                "gstSales": 0,
                "gstCost": 0,
                "gstProfit": 0,
                "count": 0,
                "planTypeBreakdown": {}
            }
        
        return {"success": True, "data": summary}
    
    return {
        "success": True,
        "data": {
            "totalSales": 0,
            "totalCost": 0,
            "totalGrossProfit": 0,
            "totalNetProfit": 0,
            "totalGstSales": 0,
            "totalGstCost": 0,
            "totalGstProfit": 0,
            "count": 0,
            "planTypeBreakdown": {},
            "today": {
                "date": today.isoformat(),
                "sales": 0,
                "cost": 0,
                "grossProfit": 0,
                "netProfit": 0,
                "gstSales": 0,
                "gstCost": 0,
                "gstProfit": 0,
                "count": 0,
                "planTypeBreakdown": {}
            }
        }
    }

async def get_current_user_earnings_controller(
    current_user: Dict,
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> Dict:
    """Get earnings for current logged in user"""
    print(f"get_current_user_earnings_controller called for user: {current_user.get('id')}")
    return await get_user_earnings_controller(
        current_user["id"],
        from_date,
        to_date
    )



async def get_admin_platform_stats_controller(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> Dict:
    """
    Platform-wide earnings statistics
    (ADMIN validation is handled in router)
    """

    match_query = {}

    # Date filtering (consistent everywhere)
    if from_date or to_date:
        match_query["date"] = {}

        if from_date:
            try:
                from_dt = datetime.fromisoformat(from_date.replace("Z", "+00:00"))
                from_dt = from_dt.replace(hour=0, minute=0, second=0, microsecond=0)
                match_query["date"]["$gte"] = from_dt
            except Exception as e:
                print(f"[ADMIN STATS] Invalid from_date: {e}")

        if to_date:
            try:
                to_dt = datetime.fromisoformat(to_date.replace("Z", "+00:00"))
                to_dt = to_dt.replace(hour=23, minute=59, second=59, microsecond=999999)
                match_query["date"]["$lte"] = to_dt
            except Exception as e:
                print(f"[ADMIN STATS] Invalid to_date: {e}")

    pipeline = [
        {"$match": match_query},
        {
            "$group": {
                "_id": None,
                "totalSales": {"$sum": "$salesPrice"},
                "totalCost": {"$sum": "$costPrice"},
                "totalGrossProfit": {"$sum": "$grossProfit"},
                "totalNetProfit": {"$sum": "$netProfit"},
                "totalGstSales": {"$sum": "$salesGst"},
                "totalGstCost": {"$sum": "$costGst"},
                "totalGstProfit": {"$sum": "$profitGst"},
                "records": {"$sum": 1},
                "users": {"$addToSet": "$userId"},
                "deposits": {"$addToSet": "$depositId"}
            }
        },
        {
            "$project": {
                "_id": 0,
                "totalSales": 1,
                "totalCost": 1,
                "totalGrossProfit": 1,
                "totalNetProfit": 1,
                "totalGstSales": 1,
                "totalGstCost": 1,
                "totalGstProfit": 1,
                "totalRecords": "$records",
                "uniqueUsersCount": {"$size": "$users"},
                "uniqueDepositsCount": {"$size": "$deposits"}
            }
        }
    ]

    result = await db.earnings.aggregate(pipeline).to_list(length=1)

    if not result:
        return {
            "success": True,
            "data": {
                "totalSales": 0,
                "totalCost": 0,
                "totalGrossProfit": 0,
                "totalNetProfit": 0,
                "totalGstSales": 0,
                "totalGstCost": 0,
                "totalGstProfit": 0,
                "totalRecords": 0,
                "uniqueUsersCount": 0,
                "uniqueDepositsCount": 0
            }
        }

    stats = result[0]

    # Round monetary values
    for key in stats:
        if isinstance(stats[key], (int, float)) and key not in [
            "totalRecords",
            "uniqueUsersCount",
            "uniqueDepositsCount"
        ]:
            stats[key] = round(stats[key], 2)

    return {
        "success": True,
        "data": stats
    }




# SendGrid configuration
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY")
SENDGRID_FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL")


def format_currency(amount: float) -> str:
    """Format amount as currency"""
    return f"₹{amount:,.2f}"


def generate_earnings_email_html(user_data: Dict, summary_data: Dict, today_earnings_data: Optional[Dict] = None) -> str:
    """Generate professional HTML email template for earnings summary"""
    
    # Calculate today's totals if data is available
    total_today_count = 0
    total_today_sales = 0
    total_today_net_profit = 0
    
    if today_earnings_data:
        for stats in today_earnings_data.values():
            total_today_count += stats.get("count", 0)
            total_today_sales += stats.get("totalSales", 0)
            total_today_net_profit += stats.get("totalNetProfit", 0)

    # Today's statistics section (compact and professional)
    today_section = ""
    if total_today_count > 0:
        today_section = f"""
        <div style="margin-bottom: 30px; border: 1px solid #e2e8f0; border-radius: 12px; overflow: hidden; background-color: #ffffff;">
            <div style="background-color: #f8fafc; padding: 15px 20px; border-bottom: 1px solid #e2e8f0;">
                <h3 style="margin: 0; color: #1e293b; font-size: 16px; font-weight: 600;">Today's Performance</h3>
            </div>
            <div style="padding: 20px;">
                <div style="display: flex; margin-bottom: 15px; justify-content: space-between;">
                    <span style="color: #64748b; font-size: 14px;">Transactions</span>
                    <span style="color: #1e293b; font-weight: 600; font-size: 14px;">{total_today_count}</span>
                </div>
                <div style="display: flex; margin-bottom: 15px; justify-content: space-between;">
                    <span style="color: #64748b; font-size: 14px;">Daily Volume</span>
                    <span style="color: #1e293b; font-weight: 600; font-size: 14px;">{format_currency(total_today_sales)}</span>
                </div>
                <div style="display: flex; padding-top: 15px; border-top: 1px dashed #e2e8f0; justify-content: space-between; align-items: center;">
                    <span style="color: #1e293b; font-weight: 600; font-size: 15px;">Daily Net Profit</span>
                    <span style="color: #10b981; font-weight: 700; font-size: 20px;">{format_currency(total_today_net_profit)}</span>
                </div>
            </div>
        </div>
        """

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Earnings Report</title>
    </head>
    <body style="margin: 0; padding: 0; font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f1f5f9; color: #334155;">
        <table align="center" border="0" cellpadding="0" cellspacing="0" width="100%" style="max-width: 600px; margin: 20px auto; background-color: #ffffff; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);">
            <!-- Header -->
            <tr>
                <td style="background-color: #0f172a; padding: 40px 40px; text-align: left;">
                    <h1 style="margin: 0; color: #ffffff; font-size: 24px; font-weight: 700; letter-spacing: -0.025em;">Earnings Report</h1>
                    <p style="margin: 8px 0 0 0; color: #94a3b8; font-size: 14px;">{datetime.now(timezone.utc).strftime("%B %d, %Y")}</p>
                </td>
            </tr>
            
            <!-- Content -->
            <tr>
                <td style="padding: 40px;">
                    <p style="margin: 0 0 24px 0; font-size: 18px; color: #1e293b; font-weight: 600;">Hello, {user_data.get('name', 'Partner')}</p>
                    <p style="margin: 0 0 32px 0; font-size: 15px; line-height: 1.6; color: #64748b;">Below is the summary of your portfolio performance. Your account continues to grow based on the active trading strategies.</p>
                    
                    {today_section}

                    <!-- Portfolio Summary -->
                    <div style="border: 1px solid #e2e8f0; border-radius: 12px; overflow: hidden;">
                        <div style="background-color: #f8fafc; padding: 15px 20px; border-bottom: 1px solid #e2e8f0;">
                            <h3 style="margin: 0; color: #1e293b; font-size: 16px; font-weight: 600;">Portfolio Summary (All Time)</h3>
                        </div>
                        <div style="padding: 20px;">
                            <table width="100%" style="border-collapse: collapse;">
                                <tr>
                                    <td style="padding: 12px 0; color: #64748b; font-size: 14px;">Total Records</td>
                                    <td style="padding: 12px 0; text-align: right; color: #1e293b; font-weight: 600; font-size: 14px;">{summary_data.get('count', 0)}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 12px 0; color: #64748b; font-size: 14px;">Accumulated Sales</td>
                                    <td style="padding: 12px 0; text-align: right; color: #1e293b; font-weight: 600; font-size: 14px;">{format_currency(summary_data.get('totalSales', 0))}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 12px 0; color: #64748b; font-size: 14px;">Total Cost Baseline</td>
                                    <td style="padding: 12px 0; text-align: right; color: #1e293b; font-weight: 600; font-size: 14px;">{format_currency(summary_data.get('totalCost', 0))}</td>
                                </tr>
                                <tr>
                                    <td style="padding: 12px 0; color: #64748b; font-size: 14px;">Gross Portfolio Profit</td>
                                    <td style="padding: 12px 0; text-align: right; color: #10b981; font-weight: 600; font-size: 14px;">{format_currency(summary_data.get('totalGrossProfit', 0))}</td>
                                </tr>
                                <tr style="background-color: #f0fdf4;">
                                    <td style="padding: 16px 12px; color: #166534; font-weight: 700; font-size: 15px; border-radius: 8px 0 0 8px;">Total Net Profit</td>
                                    <td style="padding: 16px 12px; text-align: right; color: #15803d; font-weight: 800; font-size: 22px; border-radius: 0 8px 8px 0;">{format_currency(summary_data.get('totalNetProfit', 0))}</td>
                                </tr>
                            </table>

                            <div style="margin-top: 24px; padding: 20px 0 0 0; border-top: 1px dashed #e2e8f0;">
                                <h4 style="margin: 0 0 16px 0; color: #94a3b8; font-size: 12px; text-transform: uppercase; font-weight: 700; letter-spacing: 0.05em;">Taxation & GST Breakdown</h4>
                                <table width="100%">
                                    <tr>
                                        <td style="color: #64748b; font-size: 13px;">Aggregate Sales GST</td>
                                        <td style="text-align: right; color: #475569; font-size: 13px; font-weight: 500;">{format_currency(summary_data.get('totalGstSales', 0))}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding-top: 8px; color: #64748b; font-size: 13px;">Aggregate Cost GST</td>
                                        <td style="padding-top: 8px; text-align: right; color: #475569; font-size: 13px; font-weight: 500;">{format_currency(summary_data.get('totalGstCost', 0))}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding-top: 8px; color: #64748b; font-size: 13px;">Retained Profit GST</td>
                                        <td style="padding-top: 8px; text-align: right; color: #475569; font-size: 13px; font-weight: 500;">{format_currency(summary_data.get('totalGstProfit', 0))}</td>
                                    </tr>
                                </table>
                            </div>
                        </div>
                    </div>

                    <table border="0" cellpadding="0" cellspacing="0" width="100%" style="margin-top: 32px;">
                        <tr>
                            <td style="background-color: #f8fafc; border-left: 4px solid #3b82f6; padding: 16px; border-radius: 4px;">
                                <p style="margin: 0; color: #334155; font-size: 13px; line-height: 1.5;">
                                    <strong>Automated Report:</strong> This summary is generated daily at 18:00 IST. For real-time updates and detailed transaction history, please access your Partner Dashboard.
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
            
            <!-- Footer -->
            <tr>
                <td style="padding: 0 40px 40px 40px; text-align: center;">
                    <div style="padding-top: 32px; border-top: 1px solid #f1f5f9;">
                        <p style="margin: 0; color: #94a3b8; font-size: 12px;">© 2024 Tikhat. Secure Partner Network.</p>
                        <p style="margin: 8px 0 0 0; color: #cbd5e1; font-size: 11px;">This is an automatically generated system notification. Please do not reply to this address.</p>
                    </div>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """
    
    return html_content


async def send_earnings_email(user_email: str, user_data: Dict, summary_data: Dict, today_earnings_data: Optional[Dict] = None) -> bool:
    """Send earnings summary email to a user with today's earnings"""
    try:
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        
        from_email = Email(SENDGRID_FROM_EMAIL)
        to_email = To(user_email)
        subject = f"Portfolio Performance Report - {datetime.now(timezone.utc).strftime('%B %d, %Y')}"
        
        html_content = generate_earnings_email_html(user_data, summary_data, today_earnings_data)
        content = Content("text/html", html_content)
        
        mail = Mail(from_email, to_email, subject, content)
        
        response = sg.client.mail.send.post(request_body=mail.get())
        
        if response.status_code in [200, 201, 202]:
            print(f"✅ Email sent successfully to {user_email}")
            return True
        else:
            print(f"❌ Failed to send email to {user_email}. Status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error sending email to {user_email}: {str(e)}")
        return False

async def send_daily_earnings_emails_controller() -> Dict:
    """
    Send daily earnings summary emails to all users with earnings.
    This should be called by a cron job at 6:00 PM daily.
    """
    print(f"Starting daily earnings email process at {datetime.now(timezone.utc)}")
    
    try:
        # Get all users who have earnings
        users_with_earnings = await db.earnings.distinct("userId")
        
        print(f"Found {len(users_with_earnings)} users with earnings")
        
        sent_count = 0
        failed_count = 0
        skipped_count = 0
        
        for user_id in users_with_earnings:
            try:
                # Get user details
                user = await db.users.find_one({"id": user_id})
                
                if not user:
                    print(f"⚠️ User {user_id} not found, skipping")
                    skipped_count += 1
                    continue
                
                user_email = user.get("email")
                if not user_email:
                    print(f"⚠️ No email for user {user_id}, skipping")
                    skipped_count += 1
                    continue
                
                # Get overall earnings summary
                summary_result = await get_earnings_summary_controller(user_id)
                
                if not summary_result.get("success"):
                    print(f"⚠️ Failed to get summary for user {user_id}, skipping")
                    skipped_count += 1
                    continue
                
                summary_data = summary_result.get("data", {})
                
                # Only send email if user has earnings
                if summary_data.get("count", 0) == 0:
                    print(f"⚠️ No earnings for user {user_id}, skipping")
                    skipped_count += 1
                    continue
                
                # ✅ Get TODAY'S earnings data
                today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
                today_end = today + timedelta(days=1)
                
                today_pipeline = [
                    {"$match": {
                        "userId": user_id,
                        "date": {"$gte": today, "$lt": today_end}
                    }},
                    {"$group": {
                        "_id": "$planType",
                        "count": {"$sum": 1},
                        "totalNetProfit": {"$sum": "$netProfit"},
                        "totalSales": {"$sum": "$salesPrice"}
                    }}
                ]
                
                today_earnings_result = await db.earnings.aggregate(today_pipeline).to_list(length=None)
                
                # Format today's earnings data
                today_earnings_data = {
                    "prime": {"count": 0, "totalNetProfit": 0, "totalSales": 0},
                    "premium": {"count": 0, "totalNetProfit": 0, "totalSales": 0},
                    "custom": {"count": 0, "totalNetProfit": 0, "totalSales": 0}
                }
                
                for item in today_earnings_result:
                    plan_type = item["_id"] or "prime"
                    
                    # Categorize plan types
                    if "custom" in str(plan_type):
                        category = "custom"
                    elif "premium" in str(plan_type):
                        category = "premium"
                    else:
                        category = "prime"
                    
                    today_earnings_data[category]["count"] += item.get("count", 0)
                    today_earnings_data[category]["totalNetProfit"] += round(item.get("totalNetProfit", 0), 2)
                    today_earnings_data[category]["totalSales"] += round(item.get("totalSales", 0), 2)
                
                # Send email with today's earnings data
                user_data = {
                    "name": user.get("name", "Partner"),
                    "email": user_email
                }
                
                success = await send_earnings_email(
                    user_email, 
                    user_data, 
                    summary_data, 
                    today_earnings_data
                )
                
                if success:
                    sent_count += 1
                    print(f"✅ Email sent to {user_email} with today's earnings data")
                else:
                    failed_count += 1
                    
            except Exception as user_error:
                print(f"❌ Error processing user {user_id}: {str(user_error)}")
                failed_count += 1
                continue
        
        result = {
            "success": True,
            "totalUsers": len(users_with_earnings),
            "sent": sent_count,
            "failed": failed_count,
            "skipped": skipped_count,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        print(f"✅ Email process complete: {result}")
        return result
        
    except Exception as e:
        print(f"❌ Fatal error in email process: {str(e)}")
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }







# async def process_daily_earnings_controller() -> Dict:
#     """
#     Process daily earnings for all wallets with capital balance AND send emails.
#     Fetches data directly from wallet and plan collections.
#     Wallets without planId will use prime plan (4% margin).
#     Run this via cron job once per day at 6:00 PM IST.
#     """
#     today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    
#     print(f"\n{'='*70}")
#     print(f"🚀 STARTING DAILY EARNINGS PROCESS")
#     print(f"{'='*70}")
#     print(f"📅 Date: {today}")
#     print(f"🕐 Time: {datetime.now(timezone.utc)}\n")
    
#     # Get all wallets with capital balance > 0
#     wallets_with_capital = await db.wallets.find({
#         "capitalBalance": {"$gt": 0}
#     }).to_list(length=None)
    
#     print(f"📊 Found {len(wallets_with_capital)} wallets with capital balance\n")
    
#     # Processing stats
#     processed_count = 0
#     skipped_count = 0
#     total_earnings = 0
#     mlm_distributed = 0
    
#     # Email stats
#     emails_sent = 0
#     emails_failed = 0
#     emails_skipped = 0
    
#     # Track users who got earnings today (for email)
#     users_with_earnings_today = set()
    
#     # ========================================
#     # STEP 1: PROCESS EARNINGS
#     # ========================================
#     print(f"{'='*70}")
#     print(f"📊 STEP 1: PROCESSING EARNINGS")
#     print(f"{'='*70}\n")
    
#     for wallet in wallets_with_capital:
#         user_id = wallet.get("userId")
#         wallet_id = wallet.get("id")
#         plan_id = wallet.get("planId")
#         capital = wallet.get("capitalBalance", 0)
        
#         print(f"👤 USER: {user_id} | 💼 WALLET: {wallet_id} | 📋 PLAN: {plan_id} | 💰 CAPITAL: ₹{capital}")
        
#         if not user_id or not wallet_id or capital <= 0:
#             print(f"⚠️  Skipping invalid wallet: {wallet_id}\n")
#             skipped_count += 1
#             continue
        
#         # Check if already processed today
#         existing = await db.earnings.find_one({
#             "userId": user_id,
#             "walletId": wallet_id,
#             "date": {
#                 "$gte": today,
#                 "$lt": today + timedelta(days=1)
#             }
#         })
        
#         if existing:
#             print(f"ℹ️  Already processed wallet {wallet_id} for today\n")
#             continue
        
#         # Get plan details - default to prime if no planId
#         plan_name = "prime"
#         plan_type = "prime"
        
#         if plan_id:
#             plan = await db.plans.find_one({"id": plan_id})
#             if plan:
#                 plan_name = plan.get("name", "prime")
#                 plan_type = plan_name.lower()
#             else:
#                 print(f"⚠️  Plan {plan_id} not found, using prime as default")
#         else:
#             print(f"ℹ️  No planId, using prime as default")
        
#         print(f"📈 Processing: Capital=₹{capital}, Plan={plan_type}")
        
#         # Calculate daily earning
#         earning_data = calculate_daily_earning(capital, plan_type)
        
#         # Create earning record
#         import uuid
#         earning = {
#             "id": str(uuid.uuid4()),
#             "userId": user_id,
#             "walletId": wallet_id,
#             "planId": plan_id,
#             "planName": plan_name,
#             "planType": plan_type,
#             "date": today,
#             "capital": capital,
#             "cost": earning_data["cost"],
#             "costGst": earning_data["costGst"],
#             "costPrice": earning_data["costPrice"],
#             "sales": earning_data["sales"],
#             "salesGst": earning_data["salesGst"],
#             "salesPrice": earning_data["salesPrice"],
#             "grossProfit": earning_data["grossProfit"],
#             "profitGst": earning_data["profitGst"],
#             "netProfit": earning_data["netProfit"],
#             "balanceType": "earning",
#             "createdAt": datetime.now(timezone.utc),
#             "updatedAt": datetime.now(timezone.utc)
#         }
        
#         try:
#             # Save earning
#             await db.earnings.insert_one(earning)
            
#             # Update wallet earningsBalance
#             wallet_update = await db.wallets.update_one(
#                 {"userId": user_id, "id": wallet_id},
#                 {
#                     "$inc": {"earningsBalance": earning_data["netProfit"]},
#                     "$set": {"updatedAt": datetime.now(timezone.utc)}
#                 }
#             )
            
#             if wallet_update.modified_count == 0:
#                 print(f"⚠️  Warning: Wallet not updated for user {user_id}")
            
#             # Distribute MLM earnings to sponsor
#             try:
#                 await distribute_mlm_earnings(
#                     from_user_id=user_id,
#                     from_wallet_id=wallet_id,
#                     net_profit=earning_data["netProfit"],
#                     date=today
#                 )
#                 mlm_distributed += 1
#                 print(f"✅ MLM earnings distributed")
#             except Exception as mlm_error:
#                 print(f"❌ MLM distribution error: {mlm_error}")
            
#             processed_count += 1
#             total_earnings += earning_data["netProfit"]
#             users_with_earnings_today.add(user_id)  # Track for email
            
#             print(f"✅ Successfully processed - Earning: ₹{earning_data['netProfit']}\n")
            
#         except Exception as e:
#             print(f"❌ Error processing wallet {wallet_id}: {e}\n")
#             continue
    
#     # ========================================
#     # STEP 2: SEND EMAILS
#     # ========================================
#     print(f"\n{'='*70}")
#     print(f"📧 STEP 2: SENDING EARNINGS EMAILS")
#     print(f"{'='*70}\n")
#     print(f"📨 Users to email: {len(users_with_earnings_today)}\n")
    
#     for user_id in users_with_earnings_today:
#         try:
#             # Get user details
#             user = await db.users.find_one({"id": user_id})
            
#             if not user:
#                 print(f"⚠️  User {user_id} not found, skipping email")
#                 emails_skipped += 1
#                 continue
            
#             user_email = user.get("email")
#             user_name = user.get("name", "Partner")
            
#             if not user_email:
#                 print(f"⚠️  No email for user {user_name} ({user_id}), skipping")
#                 emails_skipped += 1
#                 continue
            
#             print(f"👤 Preparing email for: {user_name} ({user_email})")
            
#             # Get earnings summary
#             summary_result = await get_earnings_summary_controller(user_id)
            
#             if not summary_result.get("success"):
#                 print(f"⚠️  Failed to get summary for {user_name}, skipping email")
#                 emails_skipped += 1
#                 continue
            
#             summary_data = summary_result.get("data", {})
            
#             # Only send if user has earnings
#             if summary_data.get("count", 0) == 0:
#                 print(f"⚠️  No earnings for {user_name}, skipping email")
#                 emails_skipped += 1
#                 continue
            
#             # Send email
#             user_data = {
#                 "name": user_name,
#                 "email": user_email
#             }
            
#             email_success = await send_earnings_email(user_email, user_data, summary_data)
            
#             if email_success:
#                 emails_sent += 1
#                 print(f"✅ Email sent successfully to {user_name}\n")
#             else:
#                 emails_failed += 1
#                 print(f"❌ Failed to send email to {user_name}\n")
                
#         except Exception as email_error:
#             print(f"❌ Error sending email to user {user_id}: {str(email_error)}\n")
#             emails_failed += 1
#             continue
    
#     # ========================================
#     # FINAL RESULTS
#     # ========================================
#     result = {
#         "success": True,
#         "earnings": {
#             "processed": processed_count,
#             "skipped": skipped_count,
#             "totalEarnings": round(total_earnings, 2),
#             "mlmDistributed": mlm_distributed,
#         },
#         "emails": {
#             "sent": emails_sent,
#             "failed": emails_failed,
#             "skipped": emails_skipped,
#             "total": len(users_with_earnings_today)
#         },
#         "date": today.isoformat(),
#         "completedAt": datetime.now(timezone.utc).isoformat()
#     }
    
#     print(f"\n{'='*70}")
#     print(f"🎉 DAILY PROCESS COMPLETED")
#     print(f"{'='*70}")
#     print(f"\n📊 EARNINGS SUMMARY:")
#     print(f"   ✅ Processed: {processed_count} wallets")
#     print(f"   ⏭️  Skipped: {skipped_count} wallets")
#     print(f"   💰 Total Earnings: ₹{round(total_earnings, 2)}")
#     print(f"   🔗 MLM Distributed: {mlm_distributed}")
    
#     print(f"\n📧 EMAIL SUMMARY:")
#     print(f"   ✅ Sent: {emails_sent}")
#     print(f"   ❌ Failed: {emails_failed}")
#     print(f"   ⏭️  Skipped: {emails_skipped}")
#     print(f"   📨 Total: {len(users_with_earnings_today)}")
    
#     print(f"\n⏰ Completed at: {datetime.now(timezone.utc)}")
#     print(f"{'='*70}\n")
    
#     return result


async def get_active_users_controller(
    from_date: Optional[str] = None,
    to_date: Optional[str] = None
) -> Dict:
    """
    Get list of all active users with their earnings statistics.
    Includes user details and earning percentage.
    If user doesn't have earningPercentage, calculate from wallet's planId.
    (ADMIN validation is handled in router)
    """
    
    print(f"\n{'='*70}")
    print(f"📊 FETCHING ACTIVE USERS")
    print(f"{'='*70}")
    print(f"Date range: {from_date} to {to_date}\n")
    
    match_query = {}
    
    # Date filtering
    if from_date or to_date:
        match_query["date"] = {}
        
        if from_date:
            try:
                from_dt = datetime.fromisoformat(from_date.replace("Z", "+00:00"))
                from_dt = from_dt.replace(hour=0, minute=0, second=0, microsecond=0)
                match_query["date"]["$gte"] = from_dt
                print(f"📅 From date: {from_dt}")
            except Exception as e:
                print(f"❌ Invalid from_date: {e}")
        
        if to_date:
            try:
                to_dt = datetime.fromisoformat(to_date.replace("Z", "+00:00"))
                to_dt = to_dt.replace(hour=23, minute=59, second=59, microsecond=999999)
                match_query["date"]["$lte"] = to_dt
                print(f"📅 To date: {to_dt}")
            except Exception as e:
                print(f"❌ Invalid to_date: {e}")
    
    # Aggregate earnings by user
    pipeline = [
        {"$match": match_query},
        {
            "$group": {
                "_id": "$userId",
                "totalSales": {"$sum": "$salesPrice"},
                "totalCost": {"$sum": "$costPrice"},
                "totalGrossProfit": {"$sum": "$grossProfit"},
                "totalNetProfit": {"$sum": "$netProfit"},
                "totalGstSales": {"$sum": "$salesGst"},
                "totalGstCost": {"$sum": "$costGst"},
                "totalGstProfit": {"$sum": "$profitGst"},
                "totalRecords": {"$sum": 1},
                "uniqueWallets": {"$addToSet": "$walletId"}
            }
        },
        {
            "$project": {
                "_id": 0,
                "userId": "$_id",
                "totalSales": 1,
                "totalCost": 1,
                "totalGrossProfit": 1,
                "totalNetProfit": 1,
                "totalGstSales": 1,
                "totalGstCost": 1,
                "totalGstProfit": 1,
                "totalRecords": 1,
                "activeDepositsCount": {"$size": "$uniqueWallets"}
            }
        }
    ]
    
    try:
        earnings_data = await db.earnings.aggregate(pipeline).to_list(length=None)
        print(f"✅ Found {len(earnings_data)} users with earnings\n")
    except Exception as e:
        print(f"❌ Error aggregating earnings: {e}")
        earnings_data = []
    
    # Enrich with user details and earning percentage
    active_users = []
    
    for earning in earnings_data:
        user_id = earning.get("userId")
        
        try:
            # Get user details
            user = await db.users.find_one(
                {"id": user_id},
                {"_id": 0, "id": 1, "name": 1, "email": 1, "phone": 1, "earningPercentage": 1, "earningsLockInPeriod": 1}
            )
            

            if not user:
                print(f"⚠️  User {user_id} not found in users collection")
                continue

            earning_percentage = user.get("earningPercentage")
            lock_in_period = user.get("earningsLockInPeriod", "weekly") # Default to weekly
            print(f"👤 User: {user.get('name')} | Current earningPercentage: {earning_percentage} | Period: {lock_in_period}")

            # If earningPercentage is None, calculate from wallet's planId
            if earning_percentage is None:
                print(f"🔍 earningPercentage is None, checking wallet...")
                
                # Get user's wallet
                wallet = await db.wallets.find_one(
                    {"userId": user_id},
                    {"_id": 0, "planId": 1}
                )
                
                if wallet:
                    plan_id = wallet.get("planId")
                    print(f"💼 Wallet planId: {plan_id}")
                    
                    if plan_id:
                        # Get plan details
                        plan = await db.plans.find_one(
                            {"id": plan_id},
                            {"_id": 0, "name": 1}
                        )
                        
                        if plan:
                            plan_name = plan.get("name", "").lower()
                            print(f"📋 Plan name: {plan_name}")
                            
                            # Calculate earning percentage based on plan
                            if plan_name == "premium":
                                earning_percentage = 8.0
                                print(f"✅ Premium plan → 8%")
                            else:
                                earning_percentage = 4.0
                                print(f"✅ Other plan ({plan_name}) → 4%")
                            
                            # Update user collection with calculated percentage
                            try:
                                await db.users.update_one(
                                    {"id": user_id},
                                    {
                                        "$set": {
                                            "earningPercentage": earning_percentage,
                                            "updatedAt": datetime.now(timezone.utc)
                                        }
                                    }
                                )
                                print(f"💾 Updated user earningPercentage to {earning_percentage}%")
                            except Exception as update_error:
                                print(f"⚠️  Failed to update user earningPercentage: {update_error}")
                        else:
                            print(f"⚠️  Plan not found for planId: {plan_id}, using default 4%")
                            earning_percentage = 4.0
                    else:
                        print(f"⚠️  No planId in wallet, using default 4%")
                        earning_percentage = 4.0
                else:
                    print(f"⚠️  Wallet not found for user, using default 4%")
                    earning_percentage = 4.0
            
            # Default to 4% if still None
            if earning_percentage is None:
                earning_percentage = 4.0
                print(f"⚠️  Using default 4% earning percentage")
            
            # Combine user details with earnings
            user_data = {
                "userId": user_id,
                "userName": user.get("name", "N/A"),
                "userEmail": user.get("email", "N/A"),
                "userPhone": user.get("phone", "N/A"),
                "earningPercentage": earning_percentage,
                "earningsLockInPeriod": lock_in_period,
                "totalSales": round(earning.get("totalSales", 0), 2),
                "totalCost": round(earning.get("totalCost", 0), 2),
                "totalGrossProfit": round(earning.get("totalGrossProfit", 0), 2),
                "totalNetProfit": round(earning.get("totalNetProfit", 0), 2),
                "totalGstSales": round(earning.get("totalGstSales", 0), 2),
                "totalGstCost": round(earning.get("totalGstCost", 0), 2),
                "totalGstProfit": round(earning.get("totalGstProfit", 0), 2),
                "activeDepositsCount": earning.get("activeDepositsCount", 0),
                "totalRecords": earning.get("totalRecords", 0)
            }
            
            active_users.append(user_data)
            print(f"✅ Added user with {earning_percentage}% earning percentage\n")
            
        except Exception as user_error:
            print(f"❌ Error processing user {user_id}: {user_error}")
            continue
    
    print(f"\n{'='*70}")
    print(f"✅ Successfully prepared {len(active_users)} active users")
    print(f"{'='*70}\n")
    
    return {
        "success": True,
        "data": active_users
    }



async def update_user_earning_percentage(
    user_id: str,
    earning_percentage: float
) -> Dict:
    """
    Update earning percentage for a specific user.
    
    Args:
        user_id: User's unique identifier
        earning_percentage: New earning percentage (e.g., 4.0 for 4%, 8.0 for 8%)
    
    Returns:
        Dict with success status and updated user data
    
    Validations:
        - User must exist
        - Earning percentage must be between 0 and 100
        - Percentage should be reasonable (typically 4% or 8% based on plan)
    """
    
    print(f"\n{'='*70}")
    print(f"🔄 UPDATING USER EARNING PERCENTAGE")
    print(f"{'='*70}")
    print(f"👤 User ID: {user_id}")
    print(f"📊 New Percentage: {earning_percentage}%\n")
    
    # Validation: Check earning percentage range
    if earning_percentage < 0 or earning_percentage > 100:
        print(f"❌ Invalid earning percentage: {earning_percentage}")
        raise HTTPException(
            status_code=400,
            detail=f"Earning percentage must be between 0 and 100. Received: {earning_percentage}"
        )
    
    # Validation: Check if user exists
    user = await db.users.find_one({"id": user_id})
    
    if not user:
        print(f"❌ User not found: {user_id}")
        raise HTTPException(
            status_code=404,
            detail=f"User with ID {user_id} not found"
        )
    
    current_percentage = user.get("earningPercentage")
    user_name = user.get("name", "Unknown")
    user_email = user.get("email", "N/A")
    
    print(f"✅ User found: {user_name} ({user_email})")
    print(f"📊 Current percentage: {current_percentage}%")
    print(f"📊 New percentage: {earning_percentage}%\n")
    
    # Check if percentage is actually changing
    if current_percentage == earning_percentage:
        print(f"ℹ️  Percentage unchanged, no update needed")
        return {
            "success": True,
            "message": "Earning percentage is already set to this value",
            "data": {
                "userId": user_id,
                "userName": user_name,
                "userEmail": user_email,
                "earningPercentage": earning_percentage,
                "previousPercentage": current_percentage,
                "changed": False
            }
        }
    
    try:
        # Update user's earning percentage
        update_result = await db.users.update_one(
            {"id": user_id},
            {
                "$set": {
                    "earningPercentage": earning_percentage,
                    "updatedAt": datetime.now(timezone.utc)
                }
            }
        )
        
        if update_result.modified_count == 0:
            print(f"⚠️  Update operation completed but no document was modified")
            raise HTTPException(
                status_code=500,
                detail="Failed to update earning percentage"
            )
        
        print(f"✅ Successfully updated earning percentage")
        print(f"   Previous: {current_percentage}%")
        print(f"   New: {earning_percentage}%")
        
        # Get wallet info to show plan context
        wallet = await db.wallets.find_one(
            {"userId": user_id},
            {"_id": 0, "planId": 1, "capitalBalance": 1}
        )
        
        plan_info = None
        if wallet and wallet.get("planId"):
            plan = await db.plans.find_one(
                {"id": wallet.get("planId")},
                {"_id": 0, "name": 1}
            )
            if plan:
                plan_info = {
                    "planId": wallet.get("planId"),
                    "planName": plan.get("name"),
                    "capitalBalance": wallet.get("capitalBalance", 0)
                }
                print(f"📋 User's current plan: {plan.get('name')}")
        
        result = {
            "success": True,
            "message": f"Earning percentage updated successfully from {current_percentage}% to {earning_percentage}%",
            "data": {
                "userId": user_id,
                "userName": user_name,
                "userEmail": user_email,
                "earningPercentage": earning_percentage,
                "previousPercentage": current_percentage,
                "changed": True,
                "updatedAt": datetime.now(timezone.utc).isoformat()
            }
        }
        
        if plan_info:
            result["data"]["planInfo"] = plan_info
            
        # Notification disabled per admin request
        # await notification_manager.notify_user(
        #     user_id=user_id,
        #     title="Earning Percentage Updated",
        #     body=f"Your earning percentage has been updated to {earning_percentage}%.",
        #     type="earning",
        #     link="/home"
        # )
        
        print(f"\n{'='*70}")
        print(f"✅ UPDATE COMPLETED")
        print(f"{'='*70}\n")
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"\n❌ Error updating earning percentage: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update earning percentage: {str(e)}"
        )


async def process_daily_earnings_controller() -> Dict:
    """
    Process daily earnings for all wallets with capital balance AND send emails.
    
    NEW: Uses user.earningPercentage for margin calculation if available.
    Falls back to plan-based margin if earningPercentage is not set.
    
    Margin calculation priority:
    1. user.earningPercentage (if available)
    2. wallet.planId -> plan.name (premium = 8%, others = 4%)
    3. Default to 4% if nothing available
    
    Run this via cron job once per day at 6:00 PM IST.
    """
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    
    print(f"\n{'='*70}")
    print(f"🚀 STARTING DAILY EARNINGS PROCESS")
    print(f"{'='*70}")
    print(f"📅 Date: {today}")
    print(f"🕐 Time: {datetime.now(timezone.utc)}\n")
    
    # Get all wallets with capital balance > 0
    wallets_with_capital = await db.wallets.find({
        "capitalBalance": {"$gt": 0}
    }).to_list(length=None)
    
    print(f"📊 Found {len(wallets_with_capital)} wallets with capital balance\n")
    
    # Processing stats
    processed_count = 0
    skipped_count = 0
    total_earnings = 0
    mlm_distributed = 0
    
    # Email stats
    emails_sent = 0
    emails_failed = 0
    emails_skipped = 0
    
    # Track users who got earnings today (for email)
    users_with_earnings_today = set()
    
    # ========================================
    # STEP 1: PROCESS EARNINGS
    # ========================================
    print(f"{'='*70}")
    print(f"📊 STEP 1: PROCESSING EARNINGS")
    print(f"{'='*70}\n")
    
    for wallet in wallets_with_capital:
        user_id = wallet.get("userId")
        wallet_id = wallet.get("id")
        plan_id = wallet.get("planId")
        capital = wallet.get("capitalBalance", 0)
        
        print(f"👤 USER: {user_id} | 💼 WALLET: {wallet_id} | 📋 PLAN: {plan_id} | 💰 CAPITAL: ₹{capital}")
        
        if not user_id or not wallet_id or capital <= 0:
            print(f"⚠️  Skipping invalid wallet: {wallet_id}\n")
            skipped_count += 1
            continue
        
        # Check if already processed today
        existing = await db.earnings.find_one({
            "userId": user_id,
            "walletId": wallet_id,
            "date": {
                "$gte": today,
                "$lt": today + timedelta(days=1)
            }
        })
        
        if existing:
            print(f"ℹ️  Already processed wallet {wallet_id} for today\n")
            continue
        
        # ✅ NEW: Get user's earningPercentage and planStatus first
        user = await db.users.find_one(
            {"id": user_id},
            {"_id": 0, "earningPercentage": 1, "planStatus": 1}
        )
        
        user_earning_percentage = user.get("earningPercentage") if user else None
        user_plan_status = (user.get("planStatus") or "prime").lower() if user else "prime"
        
        # Determine margin to use
        margin = None
        plan_name = "prime"
        plan_type = "prime"
        
        if user_earning_percentage is not None:
            # Use user's custom earning percentage
            margin = user_earning_percentage / 100  # Convert percentage to decimal
            # Use actual planStatus as planType (hide custom % from users)
            plan_type = user_plan_status if user_plan_status in ("prime", "premium") else "premium"
            print(f"✅ Using user.earningPercentage: {user_earning_percentage}% (margin: {margin}, planType: {plan_type})")
        else:
            # Fall back to plan-based margin
            print(f"ℹ️  No earningPercentage found, checking plan...")
            
            if plan_id:
                plan = await db.plans.find_one({"id": plan_id})
                if plan:
                    plan_name = plan.get("name", "prime")
                    plan_type = plan_name.lower()
                    
                    # Use plan margins
                    if plan_type == "premium":
                        margin = 0.08  # 8%
                        print(f"✅ Using plan margin: Premium → 8%")
                    else:
                        margin = 0.04  # 4%
                        print(f"✅ Using plan margin: {plan_name} → 4%")
                else:
                    print(f"⚠️  Plan {plan_id} not found, using default 4%")
                    margin = 0.04
            else:
                print(f"ℹ️  No planId, using default 4%")
                margin = 0.04
        
        # Ensure margin is set
        if margin is None:
            margin = 0.04
            print(f"⚠️  Margin was None, using default 4%")
        
        print(f"📈 Processing: Capital=₹{capital}, Margin={margin*100}%")
        
        # ✅ Calculate daily earning using the determined margin
        # Inline calculation with custom margin
        cost = capital / 30
        cost_gst = cost * GST_RATE
        cost_price = cost + cost_gst
        
        sales = cost * (1 + margin)  # Using calculated margin
        sales_gst = sales * GST_RATE
        sales_price = sales + sales_gst
        
        gross_profit = sales_price - cost_price
        profit_gst = sales_gst - cost_gst
        net_profit = gross_profit - profit_gst
        
        earning_data = {
            "cost": round(cost, 2),
            "costGst": round(cost_gst, 2),
            "costPrice": round(cost_price, 2),
            "sales": round(sales, 2),
            "salesGst": round(sales_gst, 2),
            "salesPrice": round(sales_price, 2),
            "grossProfit": round(gross_profit, 2),
            "profitGst": round(profit_gst, 2),
            "netProfit": round(net_profit, 2)
        }
        
        # Create earning record
        import uuid
        earning = {
            "id": str(uuid.uuid4()),
            "userId": user_id,
            "walletId": wallet_id,
            "planId": plan_id,
            "planName": plan_name,
            "planType": plan_type,
            "margin": round(margin * 100, 2),  # Store margin percentage
            "date": today,
            "capital": capital,
            "cost": earning_data["cost"],
            "costGst": earning_data["costGst"],
            "costPrice": earning_data["costPrice"],
            "sales": earning_data["sales"],
            "salesGst": earning_data["salesGst"],
            "salesPrice": earning_data["salesPrice"],
            "grossProfit": earning_data["grossProfit"],
            "profitGst": earning_data["profitGst"],
            "netProfit": earning_data["netProfit"],
            "balanceType": "earning",
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc)
        }
        
        try:
            # Save earning
            await db.earnings.insert_one(earning)
            
            # Update wallet earningsBalance
            wallet_update = await db.wallets.update_one(
                {"userId": user_id, "id": wallet_id},
                {
                    "$inc": {"earningsBalance": earning_data["netProfit"]},
                    "$set": {"updatedAt": datetime.now(timezone.utc)}
                }
            )
            
            if wallet_update.modified_count == 0:
                print(f"⚠️  Warning: Wallet not updated for user {user_id}")
            
            # Distribute MLM earnings to sponsor
            try:
                await distribute_mlm_earnings(
                    from_user_id=user_id,
                    from_wallet_id=wallet_id,
                    net_profit=earning_data["netProfit"],
                    date=today
                )
                mlm_distributed += 1
                print(f"✅ MLM earnings distributed")
            except Exception as mlm_error:
                print(f"❌ MLM distribution error: {mlm_error}")
            
            processed_count += 1
            total_earnings += earning_data["netProfit"]
            users_with_earnings_today.add(user_id)  # Track for email
            
            # Phase 6: Earning notification
            await notification_manager.notify_user(
                user_id=user_id,
                title="Daily Earning",
                body=f"₹{earning_data['netProfit']:,.2f} credited",
                type="earning",
                link="/home"
            )
            
            print(f"✅ Successfully processed - Earning: ₹{earning_data['netProfit']}\n")
            
        except Exception as e:
            print(f"❌ Error processing wallet {wallet_id}: {e}\n")
            continue
    
    # ========================================
    # STEP 2: SEND EMAILS
    # ========================================
    print(f"\n{'='*70}")
    print(f"📧 STEP 2: SENDING EARNINGS EMAILS")
    print(f"{'='*70}\n")
    print(f"📨 Users to email: {len(users_with_earnings_today)}\n")
    
    for user_id in users_with_earnings_today:
        try:
            # Get user details
            user = await db.users.find_one({"id": user_id})
            
            if not user:
                print(f"⚠️  User {user_id} not found, skipping email")
                emails_skipped += 1
                continue
            
            user_email = user.get("email")
            user_name = user.get("name", "Partner")
            
            if not user_email:
                print(f"⚠️  No email for user {user_name} ({user_id}), skipping")
                emails_skipped += 1
                continue
            
            print(f"👤 Preparing email for: {user_name} ({user_email})")
            # Get earnings summary
            summary_result = await get_earnings_summary_controller(user_id)
            
            if not summary_result.get("success"):
                print(f"⚠️  Failed to get summary for {user_name}, skipping email")
                emails_skipped += 1
                continue
            
            summary_data = summary_result.get("data", {})
            
            # Only send if user has earnings
            if summary_data.get("count", 0) == 0:
                print(f"⚠️  No earnings for {user_name}, skipping email")
                emails_skipped += 1
                continue
            
            # ✅ Get TODAY'S earnings data
            today_end = today + timedelta(days=1)
            today_pipeline = [
                {"$match": {
                    "userId": user_id,
                    "date": {"$gte": today, "$lt": today_end}
                }},
                {"$group": {
                    "_id": "$planType",
                    "count": {"$sum": 1},
                    "totalNetProfit": {"$sum": "$netProfit"},
                    "totalSales": {"$sum": "$salesPrice"}
                }}
            ]
            
            today_earnings_result = await db.earnings.aggregate(today_pipeline).to_list(length=None)
            
            # Format today's earnings data
            today_earnings_data = {
                "prime": {"count": 0, "totalNetProfit": 0, "totalSales": 0},
                "premium": {"count": 0, "totalNetProfit": 0, "totalSales": 0},
                "custom": {"count": 0, "totalNetProfit": 0, "totalSales": 0}
            }
            
            for item in today_earnings_result:
                plan_type = item["_id"] or "prime"
                
                # Categorize plan types
                if "custom" in str(plan_type):
                    category = "custom"
                elif "premium" in str(plan_type):
                    category = "premium"
                else:
                    category = "prime"
                
                today_earnings_data[category]["count"] += item.get("count", 0)
                today_earnings_data[category]["totalNetProfit"] += round(item.get("totalNetProfit", 0), 2)
                today_earnings_data[category]["totalSales"] += round(item.get("totalSales", 0), 2)

            # Send email
            user_data = {
                "name": user_name,
                "email": user_email
            }
            
            email_success = await send_earnings_email(user_email, user_data, summary_data, today_earnings_data)
            
            if email_success:
                emails_sent += 1
                print(f"✅ Email sent successfully to {user_name}\n")
            else:
                emails_failed += 1
                print(f"❌ Failed to send email to {user_name}\n")
                
        except Exception as email_error:
            print(f"❌ Error sending email to user {user_id}: {str(email_error)}\n")
            emails_failed += 1
            continue
    
    # ========================================
    # FINAL RESULTS
    # ========================================
    result = {
        "success": True,
        "earnings": {
            "processed": processed_count,
            "skipped": skipped_count,
            "totalEarnings": round(total_earnings, 2),
            "mlmDistributed": mlm_distributed,
        },
        "emails": {
            "sent": emails_sent,
            "failed": emails_failed,
            "skipped": emails_skipped,
            "total": len(users_with_earnings_today)
        },
        "date": today.isoformat(),
        "completedAt": datetime.now(timezone.utc).isoformat()
    }
    
    print(f"\n{'='*70}")
    print(f"🎉 DAILY PROCESS COMPLETED")
    print(f"{'='*70}")
    print(f"\n📊 EARNINGS SUMMARY:")
    print(f"   ✅ Processed: {processed_count} wallets")
    print(f"   ⏭️  Skipped: {skipped_count} wallets")
    print(f"   💰 Total Earnings: ₹{round(total_earnings, 2)}")
    print(f"   🔗 MLM Distributed: {mlm_distributed}")
    
    print(f"\n📧 EMAIL SUMMARY:")
    print(f"   ✅ Sent: {emails_sent}")
    print(f"   ❌ Failed: {emails_failed}")
    print(f"   ⏭️  Skipped: {emails_skipped}")
    print(f"   📨 Total: {len(users_with_earnings_today)}")
    
    print(f"\n⏰ Completed at: {datetime.now(timezone.utc)}")
    print(f"{'='*70}\n")
    
    return result


async def get_admin_user_details_controller(user_id: str) -> Dict:
    """
    [ADMIN] Get comprehensive details for a specific user:
    - Basic Info & Lock-in settings
    - Deposits (List)
    - Withdrawals (List)
    - Earnings Summary (Stats)
    - Recent Earnings (List)
    """
    try:
        # 1. Get User Details
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # 2. Get active deposits (Capital)
        deposits = await db.deposits.find(
            {"userId": user_id, "balanceType": "capital"},
            {"_id": 0}
        ).sort("createdAt", -1).to_list(length=None)

        # 3. Get Withdrawals
        withdrawals = await db.withdrawal_requests.find(
            {"userId": user_id},
            {"_id": 0}
        ).sort("requestedAt", -1).to_list(length=None)

        # 4. Get Earnings Summary (reusing existing controller logic simplified)
        earnings_summary = await get_earnings_summary_controller(user_id)
        
        # 5. Get recent earning records (last 50)
        recent_earnings = await db.earnings.find(
            {"userId": user_id},
            {"_id": 0}
        ).sort("date", -1).limit(50).to_list(length=None)

        return {
            "success": True,
            "data": {
                "user": {
                    "id": user.get("id"),
                    "name": user.get("name"),
                    "email": user.get("email"),
                    "phone": user.get("phone"),
                    "earningPercentage": user.get("earningPercentage"),
                    "earningsLockInPeriod": user.get("earningsLockInPeriod", "weekly"),
                    "bankDetails": user.get("bankDetails", {}),
                    "kycStatus": user.get("kycStatus", "pending")
                },
                "stats": earnings_summary.get("data", {}),
                "deposits": deposits,
                "withdrawals": withdrawals,
                "recentEarnings": recent_earnings
            }
        }

    except Exception as e:
        print(f"Error fetching user details: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def backfill_earnings_controller(
    user_id: str,
    deposit_id: str,
    start_date_str: str,
    end_date_str: str
) -> Dict:
    """
    Backfill earnings for a specific deposit between start_date and end_date.
    Uses the deposit's amount for calculation.
    """
    try:
        # Parse dates
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        # Handle full ISO format or just YYYY-MM-DD
        if 'T' in end_date_str:
             end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00')).replace(tzinfo=timezone.utc)
        else:
             end_date = datetime.strptime(end_date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        
        if start_date > end_date:
            raise HTTPException(status_code=400, detail="Start date must be before end date")

        # Get the specific deposit
        deposit = await db.deposits.find_one({"id": deposit_id})
        if not deposit:
            # Try by _id
            try:
                from bson import ObjectId
                deposit = await db.deposits.find_one({"_id": ObjectId(deposit_id)})
            except:
                pass
                
        if not deposit:
            raise HTTPException(status_code=404, detail="Deposit not found")
            
        capital = deposit.get("amount", 0)
        if capital <= 0:
            return {"success": True, "message": "Deposit amount is zero. No earnings generated.", "processed": 0}

        # Get the wallet (for IDs)
        wallet = await db.wallets.find_one({"userId": user_id})
        if not wallet:
            raise HTTPException(status_code=404, detail="Wallet not found for user")

        # Get user for margin percentage
        user = await db.users.find_one({"id": user_id}, {"earningPercentage": 1, "planStatus": 1})
        user_earning_percentage = user.get("earningPercentage") if user else None
        user_plan_status = (user.get("planStatus") or "prime").lower() if user else "prime"
        
        # Determine margin
        margin = 0.04  # Default
        plan_name = "prime"
        plan_type = "prime"
        
        if user_earning_percentage is not None:
            margin = user_earning_percentage / 100
            # Use actual planStatus as planType (hide custom % from users)
            plan_type = user_plan_status if user_plan_status in ("prime", "premium") else "premium"
        else:
            plan_id = deposit.get("planId") or wallet.get("planId")
            if plan_id:
                plan = await db.plans.find_one({"id": plan_id})
                if plan:
                    plan_name = plan.get("name", "prime")
                    plan_type = plan_name.lower()
                    margin = 0.08 if plan_type == "premium" else 0.04

        processed_count = 0
        total_net_profit = 0
        
        # Create a list of dates to process
        current_date = start_date
        dates_to_process = []
        while current_date <= end_date:
            dates_to_process.append(current_date)
            current_date += timedelta(days=1)
            
        for d in dates_to_process:
            # Check if earnings record already exists for THIS deposit on this date
            day_start = d.replace(hour=0, minute=0, second=0, microsecond=0)
            day_end = day_start + timedelta(days=1)
            
            existing = await db.earnings.find_one({
                "userId": user_id,
                "depositId": deposit_id,
                "date": {"$gte": day_start, "$lt": day_end}
            })
            
            if existing:
                continue
                
            # Calculate daily earning
            cost = capital / 30
            cost_gst = cost * GST_RATE
            cost_price = cost + cost_gst
            
            sales = cost * (1 + margin)
            sales_gst = sales * GST_RATE
            sales_price = sales + sales_gst
            
            gross_profit = sales_price - cost_price
            profit_gst = sales_gst - cost_gst
            net_profit = gross_profit - profit_gst
            
            # Create earning record
            import uuid
            earning = {
                "id": str(uuid.uuid4()),
                "userId": user_id,
                "walletId": wallet.get("id"),
                "depositId": deposit_id,
                "planId": deposit.get("planId") or wallet.get("planId"),
                "planName": plan_name,
                "planType": plan_type,
                "margin": round(margin * 100, 2),
                "date": day_start,
                "capital": capital,
                "cost": round(cost, 2),
                "costGst": round(cost_gst, 2),
                "costPrice": round(cost_price, 2),
                "sales": round(sales, 2),
                "salesGst": round(sales_gst, 2),
                "salesPrice": round(sales_price, 2),
                "grossProfit": round(gross_profit, 2),
                "profitGst": round(profit_gst, 2),
                "netProfit": round(net_profit, 2),
                "balanceType": "earning",
                "createdAt": datetime.now(timezone.utc),
                "updatedAt": datetime.now(timezone.utc),
                "isBackfilled": True
            }
            
            # Save earning
            await db.earnings.insert_one(earning)
            
            # Update wallet earningsBalance
            await db.wallets.update_one(
                {"userId": user_id},
                {
                    "$inc": {"earningsBalance": earning["netProfit"]},
                    "$set": {"updatedAt": datetime.now(timezone.utc)}
                }
            )
            
            # Distribute MLM
            try:
                await distribute_mlm_earnings(
                    from_user_id=user_id,
                    from_wallet_id=wallet.get("id"),
                    net_profit=earning["netProfit"],
                    date=day_start
                )
            except Exception as mlm_error:
                print(f"MLM Error in backfill: {mlm_error}")
                
            processed_count += 1
            total_net_profit += earning["netProfit"]
            
        # Notify user if any earnings were processed
        if processed_count > 0:
            await notification_manager.notify_user(
                user_id=user_id,
                title="Historical Earnings Credited",
                body=f"Your historical earnings of ₹{total_net_profit:,.2f} have been credited.",
                type="earning",
                link="/home"
            )

        return {
            "success": True,
            "processed": processed_count,
            "totalProfit": round(total_net_profit, 2),
            "message": f"Successfully backfilled {processed_count} days of earnings for deposit ₹{capital}."
        }
    except Exception as e:
        print(f"Fatal error in backfill: {e}")
        raise HTTPException(status_code=500, detail=str(e))
