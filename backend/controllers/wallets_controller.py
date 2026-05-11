import uuid
import logging
from typing import Dict
from fastapi import Depends, HTTPException, status
from datetime import datetime, timezone, timedelta
from config.config import db
from models.wallets_models import Wallet, WalletResponse, TransferResponse, TransferRequest
from utils.utils import get_current_user
from services.wallet_service import recalc_and_update_wallet_plan


async def get_wallet(current_user: Dict = Depends(get_current_user)):
    """Get user wallet + auto-assign plan based on capitalBalance."""
    user_id = current_user["id"]

    wallet = await db.wallets.find_one({"userId": user_id})
    if not wallet:
        # Create wallet if doesn't exist
        wallet_obj = Wallet(userId=user_id)
        await db.wallets.insert_one(wallet_obj.dict())
        wallet = wallet_obj.dict()

    # 🔁 Ensure planId is correct based on capitalBalance
    await recalc_and_update_wallet_plan(user_id)

    # Reload to get updated planId / updatedAt
    wallet = await db.wallets.find_one({"userId": user_id})

    capital = float(wallet.get("capitalBalance", 0))
    trading = float(wallet.get("tradingBalance", 0))
    network = float(wallet.get("networkBalance", 0))
    earnings = float(wallet.get("earningsBalance", 0))

    total_balance = capital + trading + network
    # You're currently treating "earningsBalance" as (earnings + trading + network)
    # I’m keeping that same behavior so nothing breaks.
    earnings_combined = earnings + trading + network

    # == Get Plan Name (prime / premium / Starter) ==
    plan_id = wallet.get("planId")
    if plan_id is None:
        plan_name = "Starter"
    else:
        plan_doc = await db.plans.find_one({"id": plan_id})
        plan_name = plan_doc["name"] if plan_doc else "Starter"

    return WalletResponse(
        capitalBalance=capital,
        tradingBalance=trading,
        networkBalance=network,
        earningsBalance=earnings_combined,  # backward-compat logic you had
        totalBalance=total_balance,
        updatedAt=wallet["updatedAt"],
        planId=wallet.get("planId"),  # now actually returned
        planName=plan_name
    )


# async def transfer_wallet_balance_controller(
#     transfer_data: TransferRequest,
#     current_user: Dict
# ) -> TransferResponse:
#     """
#     Controller to transfer funds from trading/network to capital balance
#     """
#     user_id = current_user.get("id")
#     if not user_id:
#         raise HTTPException(
#             status_code=401,
#             detail="Authentication required"
#         )

#     # Fetch wallet
#     wallet = await db.wallets.find_one({"userId": user_id})
#     if not wallet:
#         raise HTTPException(status_code=404, detail="Wallet not found")

#     from_balance = transfer_data.fromBalance
#     to_balance = transfer_data.toBalance
#     amount = float(transfer_data.amount)

#     # Validations
#     if amount <= 0:
#         raise HTTPException(status_code=400, detail="Amount must be greater than 0")
#     if from_balance not in ["trading", "network", "earnings"]:
#         raise HTTPException(status_code=400, detail="Invalid source balance")
#     if to_balance != "capital":
#         raise HTTPException(status_code=400, detail="Can only transfer to capital")

#     source_field = f"{from_balance}Balance"
#     source_balance = wallet.get(source_field, 0)
#     if source_balance < amount:
#         raise HTTPException(
#             status_code=400,
#             detail=f"Insufficient {from_balance} balance. Available: ₹{source_balance:.2f}"
#         )

#     # Calculate new balances
#     new_source_balance = source_balance - amount
#     new_capital_balance = wallet.get("capitalBalance", 0) + amount

#     # Create transaction
#     transaction_id = str(uuid.uuid4())
#     transaction = {
#         "id": transaction_id,
#         "userId": user_id,
#         "type": "capital",
#         "direction": "credit",
#         "amount": amount,
#         "referenceType": "transfer",
#         "referenceId": transaction_id,
#         "meta": {"from": from_balance, "to": "capital"},
#         "status": "completed",
#         "createdAt": datetime.now(timezone.utc),
#         "updatedAt": datetime.now(timezone.utc),
#     }

#     # Update wallet and insert transaction
#     update_result = await db.wallets.update_one(
#         {"userId": user_id},
#         {
#             "$set": {
#                 source_field: new_source_balance,
#                 "capitalBalance": new_capital_balance,
#                 "updatedAt": datetime.now(timezone.utc),
#             }
#         },
#     )
#     if update_result.modified_count == 0:
#         raise HTTPException(status_code=500, detail="Failed to update wallet")

#     await db.transactions.insert_one(transaction)

#     # Return Pydantic response
#     return TransferResponse(
#         success=True,
#         message=f"Successfully transferred ₹{amount:.2f} from {from_balance} to capital",
#         fromBalance=from_balance,
#         toBalance="capital",
#         amount=amount,
#         newCapitalBalance=new_capital_balance,
#         newSourceBalance=new_source_balance,
#         transactionId=transaction_id,
#     )


async def transfer_wallet_balance_controller(
    transfer_data: TransferRequest,
    current_user: Dict
) -> TransferResponse:
    """
    Controller to transfer funds from trading/network to capital balance
    """
    user_id = current_user.get("id")
    user_name = current_user.get("name", "Unknown User")
    
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    # Fetch wallet
    wallet = await db.wallets.find_one({"userId": user_id})
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")

    from_balance = transfer_data.fromBalance
    to_balance = transfer_data.toBalance
    amount = float(transfer_data.amount)

    # Validations
    if amount <= 1000:
        raise HTTPException(status_code=400, detail="Amount must be greater than 999")
    if from_balance not in ["trading", "network", "earnings"]:
        raise HTTPException(status_code=400, detail="Invalid source balance")
    if to_balance != "capital":
        raise HTTPException(status_code=400, detail="Can only transfer to capital")

    source_field = f"{from_balance}Balance"
    source_balance = wallet.get(source_field, 0)
    if source_balance < amount:
        raise HTTPException(
            status_code=400,
            detail=f"Insufficient {from_balance} balance. Available: ₹{source_balance:.2f}"
        )

    # Calculate new balances
    new_source_balance = source_balance - amount
    new_capital_balance = wallet.get("capitalBalance", 0) + amount

    # Create transaction
    transaction_id = str(uuid.uuid4())
    current_time = datetime.now(timezone.utc)
    
    transaction = {
        "id": transaction_id,
        "userId": user_id,
        "type": "capital",
        "direction": "credit",
        "amount": amount,
        "referenceType": "transfer",
        "referenceId": transaction_id,
        "meta": {"from": from_balance, "to": "capital"},
        "status": "completed",
        "createdAt": current_time,
        "updatedAt": current_time,
    }

    # Update wallet and insert transaction
    update_result = await db.wallets.update_one(
        {"userId": user_id},
        {
            "$set": {
                source_field: new_source_balance,
                "capitalBalance": new_capital_balance,
                "updatedAt": current_time,
            }
        },
    )
    if update_result.modified_count == 0:
        raise HTTPException(status_code=500, detail="Failed to update wallet")

    await db.transactions.insert_one(transaction)

    # If transferring from earnings to capital, create a deposit record
    if from_balance == "earnings":
        deposit_id = str(uuid.uuid4())
        
        # Calculate lock-in end date (55 days from now)
        lock_in_end_date = current_time + timedelta(days=55)
        
        deposit = {
            "id": deposit_id,
            "userId": user_id,
            "planId": None,  # No plan for earnings transfer
            "balanceType": "capital",
            "amount": amount,
            "transactionId": transaction_id,
            "proofUrl": None,
            "startDate": current_time,
            "lockInEndDate": lock_in_end_date,
            "status": "active",
            "remarks": None,
            "approvedAt": current_time,
            "approvedBy": {
                "adminId": user_id,
                "adminName": user_name
            },
            "rejectedAt": None,
            "rejectedBy": None,
            "createdAt": current_time,
            "updatedAt": current_time,
            "remark": f"Earnings to capital transfer on {current_time.strftime('%Y-%m-%d %H:%M:%S')}"
        }
        
        await db.deposits.insert_one(deposit)

    # Return Pydantic response
    return TransferResponse(
        success=True,
        message=f"Successfully transferred ₹{amount:.2f} from {from_balance} to capital",
        fromBalance=from_balance,
        toBalance="capital",
        amount=amount,
        newCapitalBalance=new_capital_balance,
        newSourceBalance=new_source_balance,
        transactionId=transaction_id,
    )

