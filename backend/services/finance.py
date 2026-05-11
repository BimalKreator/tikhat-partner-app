# import logging, time
# from datetime import datetime, timezone
# from config import db
# from utils.utils import serialize_doc

# COMMISSION_RATES = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]

# async def calculate_and_post_profits(period_id: str):
#     period = await db.performance_periods.find_one({"id": period_id})
#     if not period:
#         raise ValueError("Performance period not found")

#     plan = await db.plans.find_one({"id": period['planId']})
#     if not plan:
#         raise ValueError("Plan not found")

#     deposits = await db.deposits.find({
#         "planId": period['planId'],
#         "status": "active"
#     }).to_list(1000)

#     total_profits = 0
#     for deposit in deposits:
#         actual_percent = min(period['performancePercent'], plan['maxMonthlyReturnPercent'])
#         profit_amount = deposit['amount'] * (actual_percent / 100)

#         # Create profit payout
#         payout = {
#             "depositId": deposit['id'],
#             "userId": deposit['userId'],
#             "periodId": period_id,
#             "planId": deposit['planId'],
#             "profitAmount": profit_amount
#         }
#         await db.profit_payouts.insert_one(payout)

#         # Update wallet
#         await db.wallets.update_one(
#             {"userId": deposit['userId']},
#             {"$inc": {"tradingBalance": profit_amount, "earningsBalance": profit_amount},
#              "$set": {"updatedAt": datetime.now(timezone.utc)}}
#         )

#         # Post commissions
#         await calculate_and_post_commissions(payout, deposit['userId'], profit_amount, period_id)

#         total_profits += profit_amount

#     return {"period_id": period_id, "total_deposits": len(deposits), "total_profits": total_profits}


# async def calculate_and_post_commissions(payout, source_user_id: str, profit_amount: float, period_id: str):
#     commission_config = await db.admin_config.find_one({"key": "commissions_enabled"})
#     if not commission_config or not commission_config.get('value', True):
#         return

#     current_user = await db.users.find_one({"id": source_user_id})
#     if not current_user:
#         return

#     for level in range(1, 11):
#         if not current_user.get('referrerId'):
#             break
#         referrer = await db.users.find_one({"id": current_user['referrerId']})
#         if not referrer:
#             break

#         commission_rate = COMMISSION_RATES[level - 1]
#         commission_amount = profit_amount * (commission_rate / 100)

#         commission = {
#             "earnerUserId": referrer['id'],
#             "sourceUserId": source_user_id,
#             "level": level,
#             "periodId": period_id,
#             "profitPayoutId": payout['depositId'],
#             "amount": commission_amount
#         }
#         await db.commissions.insert_one(commission)

#         # Credit wallet
#         await db.wallets.update_one(
#             {"userId": referrer['id']},
#             {"$inc": {"networkBalance": commission_amount, "earningsBalance": commission_amount},
#              "$set": {"updatedAt": datetime.now(timezone.utc)}}
#         )

#         current_user = referrer

import logging
from datetime import datetime, timezone
from config.config import db

COMMISSION_RATES = [1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1]

async def calculate_and_post_profits(period_id: str):
    period = await db.performance_periods.find_one({"id": period_id})
    if not period:
        raise ValueError("Performance period not found")

    plan = await db.plans.find_one({"id": period['planId']})
    if not plan:
        raise ValueError("Plan not found")

    deposits = await db.deposits.find({
        "planId": period['planId'],
        "status": "active"
    }).to_list(1000)

    total_profits = 0

    for deposit in deposits:
        wallet = await db.wallets.find_one({"userId": deposit['userId']})

        # 🚫 BLOCK PROFIT IF CAPITAL WITHDRAWAL PENDING
        if wallet and wallet.get("isCapitalWithdrawalPending"):
            logging.info(
                f"Profit skipped for user {deposit['userId']} due to capital withdrawal lock"
            )
            continue

        actual_percent = min(
            period['performancePercent'],
            plan['maxMonthlyReturnPercent']
        )
        profit_amount = deposit['amount'] * (actual_percent / 100)

        # 1️⃣ Create profit payout record
        payout = {
            "depositId": deposit['id'],
            "userId": deposit['userId'],
            "periodId": period_id,
            "planId": deposit['planId'],
            "profitAmount": profit_amount,
            "creditedAt": datetime.now(timezone.utc),
        }
        await db.profit_payouts.insert_one(payout)

        # 2️⃣ Credit user wallet
        await db.wallets.update_one(
            {"userId": deposit['userId']},
            {
                "$inc": {
                    "tradingBalance": profit_amount,
                    "earningsBalance": profit_amount
                },
                "$set": {"updatedAt": datetime.now(timezone.utc)}
            }
        )

        # 3️⃣ Post commissions
        await calculate_and_post_commissions(
            payout,
            deposit['userId'],
            profit_amount,
            period_id
        )

        total_profits += profit_amount

    return {
        "period_id": period_id,
        "total_deposits": len(deposits),
        "total_profits": total_profits
    }


async def calculate_and_post_commissions(
    payout,
    source_user_id: str,
    profit_amount: float,
    period_id: str
):
    # 🚫 STOP COMMISSIONS IF SOURCE USER IS LOCKED
    wallet = await db.wallets.find_one({"userId": source_user_id})
    if wallet and wallet.get("isCapitalWithdrawalPending"):
        return

    commission_config = await db.admin_config.find_one({"key": "commissions_enabled"})
    if not commission_config or not commission_config.get('value', True):
        return

    current_user = await db.users.find_one({"id": source_user_id})
    if not current_user:
        return

    for level in range(1, 11):
        if not current_user.get('referrerId'):
            break

        referrer = await db.users.find_one({"id": current_user['referrerId']})
        if not referrer:
            break

        commission_rate = COMMISSION_RATES[level - 1]
        commission_amount = profit_amount * (commission_rate / 100)

        commission = {
            "earnerUserId": referrer['id'],
            "sourceUserId": source_user_id,
            "level": level,
            "periodId": period_id,
            "profitPayoutId": payout['depositId'],
            "amount": commission_amount,
            "createdAt": datetime.now(timezone.utc)
        }
        await db.commissions.insert_one(commission)

        # Credit referrer wallet
        await db.wallets.update_one(
            {"userId": referrer['id']},
            {
                "$inc": {
                    "networkBalance": commission_amount,
                    "earningsBalance": commission_amount
                },
                "$set": {"updatedAt": datetime.now(timezone.utc)}
            }
        )

        current_user = referrer
