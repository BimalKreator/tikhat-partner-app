from datetime import datetime, timedelta, timezone
from typing import Dict, Literal, Any, Optional, List
from models.transaction import Transaction
from fastapi import HTTPException
from bson import ObjectId
from config.config import db
from models.withdrawal_models import (
    WithdrawalRequestCreate,
    WithdrawalRequest,
    WithdrawalResponse,
    WithdrawalApproval,
    AdminManualWithdrawalCreate
)
import os, uuid
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from models.audit_log import AuditLog
from services.notification_service import notification_manager
# BALANCE_FIELD_MAP: Dict[str, str] = {
#     "capital": "capitalBalance",
#     "earnings": "earningsBalance",
#     "networking": "networkBalance",
# }


# async def get_wallet_balance_info(
#     user_id: str,
#     balance_type: Literal["capital", "earnings", "networking"],
# ) -> Dict[str, Any]:
#     """
#     Compute wallet + deposit-based balances for a given balance_type.

#     Returns:
#     {
#         "type": "capital" | "earnings" | "networking",
#         "walletField": "capitalBalance" | ...,
#         "actualBalance": float,          # current wallet balance for this type
#         "maturedDeposits": float,        # sum of deposits with lockInEndDate <= now
#         "withdrawnAmount": float,        # sum of approved/paid withdrawals
#         "withdrawableBalance": float,    # how much can be withdrawn now
#     }
#     """
#     if balance_type not in BALANCE_FIELD_MAP:
#         raise ValueError(f"Invalid balance_type: {balance_type}")

#     field_name = BALANCE_FIELD_MAP[balance_type]
#     now = datetime.now(timezone.utc)

#     # 1) Wallet snapshot for this user
#     wallet = await db.wallets.find_one({"userId": user_id}) or {}
#     actual_balance = float(wallet.get(field_name, 0) or 0)

#     # 2) Matured deposits for this type (lock-in completed)
#     matured_cursor = db.deposits.find(
#         {
#             "userId": user_id,
#             "balanceType": balance_type,
#             "status": "active",
#             "lockInEndDate": {"$lte": now},
#         }
#     )

#     matured_total = 0.0
#     async for dep in matured_cursor:
#         matured_total += float(dep.get("amount", 0) or 0)

#     # 3) Sum of amounts already withdrawn for this type
#     withdrawals_cursor = db.withdrawal_requests.find(
#         {
#             "userId": user_id,
#             "type": balance_type,
#             "status": {"$in": ["approved", "paid"]},
#         }
#     )

#     withdrawn_total = 0.0
#     async for w in withdrawals_cursor:
#         withdrawn_total += float(w.get("amount", 0) or 0)

#     # 4) Withdrawable = matured - withdrawn, capped by wallet balance
#     raw_available = matured_total - withdrawn_total
#     withdrawable = max(0.0, min(raw_available, actual_balance))

#     return {
#         "type": balance_type,
#         "walletField": field_name,
#         "actualBalance": actual_balance,
#         "maturedDeposits": matured_total,
#         "withdrawnAmount": withdrawn_total,
#         "withdrawableBalance": withdrawable,
#     }


# async def can_user_withdraw_amount(
#     user_id: str,
#     balance_type: Literal["capital", "earnings", "networking"],
#     amount: float,
# ) -> Dict[str, Any]:
#     """
#     Lightweight wrapper over get_wallet_balance_info that answers:
#     - Can this user withdraw 'amount' of 'balance_type' right now?

#     Returns:
#     {
#         "canWithdraw": bool,
#         "requestedAmount": float,
#         "withdrawableBalance": float,
#         "reason": Optional[str],
#         "balanceInfo": { ... }  # complete info from get_wallet_balance_info
#     }
#     """
#     if amount is None:
#         amount = 0.0

#     # Normalize amount to float
#     try:
#         requested = float(amount)
#     except (TypeError, ValueError):
#         requested = 0.0

#     balance_info = await get_wallet_balance_info(
#         user_id=user_id,
#         balance_type=balance_type,
#     )

#     withdrawable = balance_info["withdrawableBalance"]

#     if requested <= 0:
#         return {
#             "canWithdraw": False,
#             "requestedAmount": requested,
#             "withdrawableBalance": withdrawable,
#             "reason": "Amount must be greater than zero",
#             "balanceInfo": balance_info,
#         }

#     if requested > withdrawable:
#         return {
#             "canWithdraw": False,
#             "requestedAmount": requested,
#             "withdrawableBalance": withdrawable,
#             "reason": "Amount exceeds withdrawable balance",
#             "balanceInfo": balance_info,
#         }

#     return {
#         "canWithdraw": True,
#         "requestedAmount": requested,
#         "withdrawableBalance": withdrawable,
#         "reason": None,
#         "balanceInfo": balance_info,
#     }


# async def create_withdrawal_request(
#     withdrawal_data: WithdrawalRequestCreate,
#     current_user: Dict,
# ) -> WithdrawalResponse:
#     # # 1) KYC check (hard block)
#     # if current_user.get("kycStatus") != "Approved":
#     #     raise HTTPException(
#     #         status_code=403,
#     #         detail="KYC approval required for withdrawals",
#     #     )

#     user_id = current_user["id"]

#     # 2) Ensure wallet exists
#     wallet = await db.wallets.find_one({"userId": user_id})
#     if not wallet:
#         raise HTTPException(status_code=404, detail="Wallet not found")

#     # 3) Validate type
#     if withdrawal_data.type not in BALANCE_FIELD_MAP:
#         raise HTTPException(status_code=400, detail="Invalid withdrawal type")

#     # 3.5) Earnings-specific rules (PROFIT)
#     if withdrawal_data.type == "earnings":
#     # Minimum withdrawal
#         if withdrawal_data.amount < 1000:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Minimum earnings withdrawal amount is 1000",
#             )
#         # Only Monday (UTC)
#         today = datetime.now(timezone.utc).weekday()  # Monday = 0
#         if today != 0:
#             raise HTTPException(
#             status_code=400,
#             detail="Earnings withdrawal allowed only on Monday",
#             )
#         # End of earnings cycle (1st of month)
#     # 4) Check balance rules
#     check = await can_user_withdraw_amount(
#         user_id=user_id,
#         balance_type=withdrawal_data.type,
#         amount=withdrawal_data.amount,
#     )

#     if not check["canWithdraw"]:
#         raise HTTPException(
#             status_code=400,
#             detail=check["reason"] or "Insufficient withdrawable balance",
#         )

#     balance_info = check["balanceInfo"]

#     # 5) Validate beneficiary belongs to user (using bankdetailId only)
#     raw_beneficiary_id = (withdrawal_data.beneficiaryId or "").strip()
#     if not raw_beneficiary_id:
#         raise HTTPException(status_code=400, detail="Beneficiary id is required")

#     beneficiary = await db.beneficiaries.find_one(
#         {
#             "userId": user_id,
#             "bankdetailId": raw_beneficiary_id,
#         }
#     )

#     if not beneficiary:
#         raise HTTPException(status_code=404, detail="Beneficiary not found")

#     # 6) Build WithdrawalRequest model
#     scheduled_date = None
#     if withdrawal_data.type == "capital":
#         scheduled_date = datetime.now(timezone.utc) + timedelta(days=15)

#     withdrawal = WithdrawalRequest(
#         userId=user_id,
#         scheduledDate=scheduled_date,
#         **withdrawal_data.dict(),
#     )

#     insert_result = await db.withdrawal_requests.insert_one(
#         withdrawal.dict(exclude={"id"})
#     )
#     # Freeze earnings during capital withdrawal
#     if withdrawal_data.type == "capital":
#         await db.wallets.update_one(
#             {"userId": user_id},
#             {"$set": {"isCapitalWithdrawalPending": True}}
#         )
#     # 7) Response
#     return WithdrawalResponse(
#         id=str(insert_result.inserted_id),
#         userId=user_id,
#         userName=current_user["name"],
#         userEmail=current_user["email"],
#         type=withdrawal.type,
#         amount=withdrawal.amount,
#         beneficiaryId=withdrawal.beneficiaryId,
#         status=withdrawal.status,
#         scheduledDate=withdrawal.scheduledDate,
#         processedAt=withdrawal.processedAt,
#         remarks=withdrawal.remarks,
#         paymentReference=withdrawal.paymentReference,
#         createdAt=withdrawal.createdAt,
#         actualBalance=balance_info["actualBalance"],
#         withdrawableBalance=balance_info["withdrawableBalance"],
#     )


# def _sanitize_mongo_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
#     """
#     Convert Mongo _id -> id (str) and leave the rest intact.
#     """
#     if not doc:
#         return doc
#     cleaned = dict(doc)
#     _id = cleaned.pop("_id", None)
#     if _id is not None:
#         cleaned["id"] = str(_id)
#     return cleaned


# async def list_admin_withdrawals(
#     status: Optional[str] = None,
# ) -> List[WithdrawalResponse]:
#     """
#     Admin: get all withdrawal requests with user + beneficiary info merged
#     into a frontend-friendly response.
#     """

#     query: Dict[str, Any] = {}
#     if status:
#         query["status"] = status

#     cursor = (
#         db.withdrawal_requests
#         .find(query)
#         .sort("createdAt", -1)
#     )

#     results: List[WithdrawalResponse] = []

#     async for w in cursor:
#         # base withdrawal document
#         w_clean = _sanitize_mongo_doc(w)

#         user_id = w_clean.get("userId")
#         beneficiary_id = w_clean.get("beneficiaryId")

#         # --- Attach user info ---
#         user = await db.users.find_one({"id": user_id}) or {}
#         user_name = user.get("name", "")
#         user_email = user.get("email", "")

#         # --- Attach beneficiary snapshot (by bankdetailId) ---
#         beneficiary = await db.beneficiaries.find_one(
#             {
#                 "userId": user_id,
#                 "bankdetailId": beneficiary_id,
#             }
#         ) or {}

#         # Build a frontend-friendly beneficiary snapshot
#         beneficiary_snapshot = {
#             "id": str(beneficiary.get("_id")) if beneficiary.get("_id") else None,
#             "bankdetailId": beneficiary.get("bankdetailId"),
#             "type": beneficiary.get("type"),               # "BANK" | "UPI"
#             "name": beneficiary.get("name"),
#             "accountNumber": beneficiary.get("accountNumber"),
#             "ifsc": beneficiary.get("ifsc"),
#             "bankName": beneficiary.get("bankName"),
#             "branchName": beneficiary.get("branchName"),
#             "upiId": beneficiary.get("upiId"),
#             "verified": beneficiary.get("verified", False),
#         }

#         # Merge into dict for WithdrawalResponse
#         # NOTE: this assumes your WithdrawalResponse model has at least:
#         # - id, userId, userName, userEmail, type, amount, beneficiaryId, status,
#         #   scheduledDate, processedAt, remarks, paymentReference, createdAt
#         # - and optionally: beneficiary (dict or nested model)
#         payload: Dict[str, Any] = {
#             **w_clean,
#             "userName": user_name,
#             "userEmail": user_email,
#             "beneficiary": beneficiary_snapshot,   # adjust if your model uses different field name
#         }

#         # If your WithdrawalResponse includes actualBalance / withdrawableBalance
#         # for admin listing you can simply set them to None or 0 to satisfy the model:
#         if "actualBalance" in WithdrawalResponse.model_fields:
#             payload.setdefault("actualBalance", 0.0)
#         if "withdrawableBalance" in WithdrawalResponse.model_fields:
#             payload.setdefault("withdrawableBalance", 0.0)

#         results.append(WithdrawalResponse(**payload))
#     return results



# # ===========================
# #   APPROVE / REJECT LOGIC
# # ===========================
# async def approve_or_reject_withdrawal(
#     withdrawal_id: str,
#     approval_data: WithdrawalApproval,
#     current_admin: Dict,
# ) -> Dict[str, str]:
#     """
#     Admin: approve or reject a withdrawal.
#     - Only pending withdrawals can be processed.
#     - status:
#         - 'rejected'  -> mark rejected, store remarks.
#         - 'approved'  -> if paymentReference provided, mark as 'paid',
#                          debit correct wallet field and create transaction.
#                          If no paymentReference, keep as 'approved' only.
#     """
#     # 1) Basic status validation
#     if approval_data.status not in {"approved", "rejected"}:
#         raise HTTPException(
#             status_code=400,
#             detail="Status must be 'approved' or 'rejected'",
#         )

#     # 2) Validate ObjectId
#     try:
#         oid = ObjectId(withdrawal_id)
#     except Exception:
#         raise HTTPException(status_code=400, detail="Invalid withdrawal id")

#     # 3) Fetch withdrawal document
#     withdrawal = await db.withdrawal_requests.find_one({"_id": oid})
#     if not withdrawal:
#         raise HTTPException(status_code=404, detail="Withdrawal request not found")

#     if withdrawal.get("status") != "pending":
#         raise HTTPException(status_code=400, detail="Withdrawal already processed")

#     now = datetime.now(timezone.utc)

#     update_data: Dict[str, Any] = {
#         "status": approval_data.status,
#         "remarks": approval_data.remarks,
#         "processedAt": now,
#     }
#     # Block capital payout before scheduled date
#     if withdrawal.get("type") == "capital":
#         scheduled = withdrawal.get("scheduledDate")
#         if scheduled and scheduled > now:
#             raise HTTPException(
#                 status_code=400,
#                 detail="Capital withdrawal is still under 15-day processing lock",
#             )

#     # 4) Handle APPROVED logic (optionally marking as PAID)
#     if approval_data.status == "approved":
#         payment_ref = (approval_data.paymentReference or "").strip()

        
#         # If payment reference is present => this is "Approve & Pay"
#         if payment_ref:
#             w_type = withdrawal.get("type")
#             if w_type not in BALANCE_FIELD_MAP:
#                 raise HTTPException(
#                     status_code=400,
#                     detail="Invalid withdrawal type on record",
#                 )

#             wallet_field = BALANCE_FIELD_MAP[w_type]

#             wallet = await db.wallets.find_one({"userId": withdrawal["userId"]})
#             if not wallet:
#                 raise HTTPException(
#                     status_code=404,
#                     detail="Wallet not found for user",
#                 )

#             current_balance = float(wallet.get(wallet_field, 0) or 0)
#             amount = float(withdrawal.get("amount", 0) or 0)

#             if amount <= 0:
#                 raise HTTPException(
#                     status_code=400,
#                     detail="Withdrawal amount invalid",
#                 )

#             if current_balance < amount:
#                 # Protect from negative balances if something got out of sync
#                 raise HTTPException(
#                     status_code=400,
#                     detail="Insufficient wallet balance to mark as paid",
#                 )

#             new_balance = current_balance - amount

#             # 4a) Update wallet
#             await db.wallets.update_one(
#                 {"userId": withdrawal["userId"]},
#                 {
#                     "$set": {
#                         wallet_field: new_balance,
#                         "updatedAt": now,
#                     }
#                 },
#             )

#             # 4b) Create transaction record (defensive: don't crash whole flow if model missing)
#             try:
#                 transaction = Transaction(
#                     userId=withdrawal["userId"],
#                     type=w_type,
#                     direction="debit",
#                     amount=amount,
#                     referenceType="withdrawal",
#                     referenceId=withdrawal_id,
#                     meta={
#                         "paymentReference": payment_ref,
#                         "approvedBy": current_admin.get("id"),
#                     },
#                 )
#                 await db.transactions.insert_one(transaction.dict())
#             except Exception:
#                 # If Transaction model or insert blows up, at least log in real app.
#                 # Here we silently continue to not break admin flow.
#                 pass

#             # 4c) Update withdrawal to 'paid'
#             update_data["status"] = "paid"
#             update_data["paymentReference"] = payment_ref

#         # If NO paymentReference:
#         # keep status 'approved' only (no wallet update, no transaction)
#         # the base update_data already has status = 'approved'
#     # Unfreeze earnings after capital withdrawal decision
        
#     # 5) Persist update
#     await db.withdrawal_requests.update_one(
#         {"_id": oid},
#         {"$set": update_data},
#     )

#     if withdrawal.get("type") == "capital":
#         await db.wallets.update_one(
#             {"userId": withdrawal["userId"]},
#             {"$set": {"isCapitalWithdrawalPending": False}}
#         )
#     final_status = update_data["status"]
#     return {"message": f"Withdrawal {final_status} successfully"}



def _sanitize_mongo_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convert Mongo _id -> id (str) and leave the rest intact.
    """
    if not doc:
        return doc
    cleaned = dict(doc)
    _id = cleaned.pop("_id", None)
    if _id is not None:
        cleaned["id"] = str(_id)
    return cleaned



# -----------------------------
# Wallet field mapping
# -----------------------------
BALANCE_FIELD_MAP: Dict[str, str] = {
    "capital": "capitalBalance",
    "earnings": "earningsBalance",
    "networking": "networkBalance",
}

# =========================================================
# WALLET BALANCE CALCULATION (FIXED)
# =========================================================
async def get_wallet_balance_info(
    user_id: str,
    balance_type: Literal["capital", "earnings", "networking"],
) -> Dict[str, Any]:

    if balance_type not in BALANCE_FIELD_MAP:
        raise ValueError("Invalid balance type")

    wallet = await db.wallets.find_one({"userId": user_id}) or {}
    actual_balance = float(wallet.get(BALANCE_FIELD_MAP[balance_type], 0) or 0)
    now = datetime.now(timezone.utc)

    # 1) Get all withdrawal requests for this user & type that are NOT rejected
    # status: pending -> freezing funds
    # status: approved/paid -> already deducted from wallet (except for capital matured check)
    all_withdrawals = await db.withdrawal_requests.find({
        "userId": user_id,
        "type": balance_type,
        "status": {"$in": ["pending", "approved", "paid"]},
    }).to_list(1000)

    pending_total = 0.0
    paid_total = 0.0
    for w in all_withdrawals:
        amt = float(w.get("amount", 0) or 0)
        if w.get("status") == "pending":
            pending_total += amt
        else:
            paid_total += amt

    # 2) Calculate "matured" total
    if balance_type == "capital":
        cursor = db.deposits.find({
            "userId": user_id,
            "status": "active",
            "lockInEndDate": {"$lte": now},
        })
        matured_total = 0.0
        async for d in cursor:
            matured_total += float(d.get("amount", 0) or 0)
    else:
        # For earnings/network, matured is whatever they have + whatever they already took
        # This prevents double-deduction because actual_balance is already net of paid_total
        matured_total = actual_balance + paid_total

    # 3) Calculated withdrawable
    # Formula: (Matured Funds) - (Total requested so far)
    # Capped by: Actual Wallet Balance - (Pending requests)
    
    potential_withdrawable = matured_total - (paid_total + pending_total)
    wallet_limit = actual_balance - pending_total
    
    withdrawable = max(0.0, min(potential_withdrawable, wallet_limit))

    return {
        "type": balance_type,
        "actualBalance": actual_balance,
        "maturedDeposits": matured_total,
        "withdrawnAmount": paid_total,
        "pendingAmount": pending_total,
        "withdrawableBalance": withdrawable,
    }


# =========================================================
# VALIDATION WRAPPER
# =========================================================
# async def can_user_withdraw_amount(
#     user_id: str,
#     balance_type: Literal["capital", "earnings", "networking"],
#     amount: float,
# ) -> Dict[str, Any]:
#     print("can_user_withdraw_amount called with:", user_id, balance_type, amount)
#     try:
#         requested = float(amount)
#     except Exception:
#         requested = 0.0

#     info = await get_wallet_balance_info(user_id, balance_type)
#     withdrawable = info["withdrawableBalance"]

#     if requested <= 0:
#         return {"canWithdraw": False, "reason": "Amount must be greater than zero", "balanceInfo": info}

#     if requested > withdrawable:
#         return {"canWithdraw": False, "reason": "Amount exceeds withdrawable balance", "balanceInfo": info}

#     return {"canWithdraw": True, "balanceInfo": info}
async def can_user_withdraw_amount(
    user_id: str,
    balance_type: Literal["capital", "earnings", "networking"],
    amount: float,
) -> Dict[str, Any]:
    """
    Lightweight wrapper over get_wallet_balance_info that answers:
    - Can this user withdraw 'amount' of 'balance_type' right now?

    Returns:
    {
        "canWithdraw": bool,
        "requestedAmount": float,
        "withdrawableBalance": float,
        "reason": Optional[str],
        "balanceInfo": { ... }  # complete info from get_wallet_balance_info
    }
    """
    if amount is None:
        amount = 0.0

    # Normalize amount to float
    try:
        requested = float(amount)
    except (TypeError, ValueError):
        requested = 0.0

    balance_info = await get_wallet_balance_info(
        user_id=user_id,
        balance_type=balance_type,
    )

    withdrawable = balance_info["withdrawableBalance"]

    if requested <= 0:
        return {
            "canWithdraw": False,
            "requestedAmount": requested,
            "withdrawableBalance": withdrawable,
            "reason": "Amount must be greater than zero",
            "balanceInfo": balance_info,
        }

    if requested > withdrawable:
        return {
            "canWithdraw": False,
            "requestedAmount": requested,
            "withdrawableBalance": withdrawable,
            "reason": "Amount exceeds withdrawable balance",
            "balanceInfo": balance_info,
        }

    return {
        "canWithdraw": True,
        "requestedAmount": requested,
        "withdrawableBalance": withdrawable,
        "reason": None,
        "balanceInfo": balance_info,
    }


# =========================================================
# CREATE WITHDRAWAL REQUEST
# =========================================================
# async def create_withdrawal_request(
#     withdrawal_data: WithdrawalRequestCreate,
#     current_user: Dict,
# ) -> WithdrawalResponse:

#     user_id = current_user["id"]

#     wallet = await db.wallets.find_one({"userId": user_id})
#     if not wallet:
#         raise HTTPException(status_code=404, detail="Wallet not found")

#     if withdrawal_data.type not in BALANCE_FIELD_MAP:
#         raise HTTPException(status_code=400, detail="Invalid withdrawal type")

#     # -----------------------------
#     # EARNINGS RULES (STRICT)
#     # -----------------------------
#     if withdrawal_data.type == "earnings":
#         if withdrawal_data.amount < 1000:
#             raise HTTPException(status_code=400, detail="Minimum earnings withdrawal is 1000")

#         if datetime.now(timezone.utc).weekday() != 0:
#             raise HTTPException(status_code=400, detail="Earnings withdrawal allowed only on Monday")

#     # -----------------------------
#     # BALANCE CHECK
#     # -----------------------------
#     check = await can_user_withdraw_amount(
#         user_id,
#         withdrawal_data.type,
#         withdrawal_data.amount,
#     )

#     if not check["canWithdraw"]:
#         raise HTTPException(status_code=400, detail=check["reason"])

#     balance_info = check["balanceInfo"]

#     # -----------------------------
#     # Beneficiary validation
#     # -----------------------------
#     beneficiary = await db.beneficiaries.find_one({
#         "userId": user_id,
#         "bankdetailId": withdrawal_data.beneficiaryId,
#     })
#     if not beneficiary:
#         raise HTTPException(status_code=404, detail="Beneficiary not found")

#     # -----------------------------
#     # Capital scheduling
#     # -----------------------------
#     scheduled_date = None
#     if withdrawal_data.type == "capital":
#         scheduled_date = datetime.now(timezone.utc) + timedelta(days=15)

#     withdrawal = WithdrawalRequest(
#         userId=user_id,
#         scheduledDate=scheduled_date,
#         **withdrawal_data.dict(),
#     )

#     res = await db.withdrawal_requests.insert_one(withdrawal.dict(exclude={"id"}))

#     # -----------------------------
#     # FREEZE PROFITS ON CAPITAL
#     # -----------------------------
#     if withdrawal_data.type == "capital":
#         await db.wallets.update_one(
#             {"userId": user_id},
#             {"$set": {"isCapitalWithdrawalPending": True}}
#         )

#     return WithdrawalResponse(
#         id=str(res.inserted_id),
#         userId=user_id,
#         userName=current_user["name"],
#         userEmail=current_user["email"],
#         type=withdrawal.type,
#         amount=withdrawal.amount,
#         beneficiaryId=withdrawal.beneficiaryId,
#         status=withdrawal.status,
#         scheduledDate=withdrawal.scheduledDate,
#         processedAt=withdrawal.processedAt,
#         remarks=withdrawal.remarks,
#         paymentReference=withdrawal.paymentReference,
#         createdAt=withdrawal.createdAt,
#         actualBalance=balance_info["actualBalance"],
#         withdrawableBalance=balance_info["withdrawableBalance"],
#     )


# =========================================================
# ADMIN APPROVE / REJECT
# =========================================================
# async def approve_or_reject_withdrawal(
#     withdrawal_id: str,
#     approval_data: WithdrawalApproval,
#     current_admin: Dict,
# ) -> Dict[str, str]:

#     if approval_data.status not in {"approved", "rejected"}:
#         raise HTTPException(status_code=400, detail="Invalid status")

#     try:
#         oid = ObjectId(withdrawal_id)
#     except Exception:
#         raise HTTPException(status_code=400, detail="Invalid withdrawal id")

#     withdrawal = await db.withdrawal_requests.find_one({"_id": oid})
#     if not withdrawal:
#         raise HTTPException(status_code=404, detail="Withdrawal not found")

#     if withdrawal["status"] != "pending":
#         raise HTTPException(status_code=400, detail="Already processed")

#     now = datetime.now(timezone.utc)

#     # -----------------------------
#     # Capital early payout block
#     # -----------------------------
#     if withdrawal["type"] == "capital":
#         sd = withdrawal.get("scheduledDate")
#         if sd and sd > now:
#             raise HTTPException(status_code=400, detail="Capital still in lock period")

#     update_data = {
#         "status": approval_data.status,
#         "remarks": approval_data.remarks,
#         "processedAt": now,
#     }

#     # -----------------------------
#     # PAYOUT
#     # -----------------------------
#     if approval_data.status == "approved" and approval_data.paymentReference:
#         field = BALANCE_FIELD_MAP[withdrawal["type"]]
#         wallet = await db.wallets.find_one({"userId": withdrawal["userId"]})

#         if wallet[field] < withdrawal["amount"]:
#             raise HTTPException(status_code=400, detail="Insufficient balance")

#         await db.wallets.update_one(
#             {"userId": withdrawal["userId"]},
#             {"$inc": {field: -withdrawal["amount"]}, "$set": {"updatedAt": now}}
#         )

#         await db.transactions.insert_one(Transaction(
#             userId=withdrawal["userId"],
#             type=withdrawal["type"],
#             direction="debit",
#             amount=withdrawal["amount"],
#             referenceType="withdrawal",
#             referenceId=withdrawal_id,
#             meta={"paymentReference": approval_data.paymentReference},
#         ).dict())

#         update_data["status"] = "paid"
#         update_data["paymentReference"] = approval_data.paymentReference

#     await db.withdrawal_requests.update_one({"_id": oid}, {"$set": update_data})

#     # -----------------------------
#     # UNFREEZE ONLY WHEN FINAL
#     # -----------------------------
#     if withdrawal["type"] == "capital" and update_data["status"] in ("paid", "rejected"):
#         await db.wallets.update_one(
#             {"userId": withdrawal["userId"]},
#             {"$set": {"isCapitalWithdrawalPending": False}}
#         )

#     return {"message": f"Withdrawal {update_data['status']} successfully"}

async def approve_or_reject_withdrawal(
    withdrawal_id: str,
    approval_data: WithdrawalApproval,
    current_admin: Dict,
) -> Dict[str, str]:

    if approval_data.status not in {"approved", "rejected"}:
        raise HTTPException(status_code=400, detail="Invalid status")

    try:
        oid = ObjectId(withdrawal_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid withdrawal id")

    withdrawal = await db.withdrawal_requests.find_one({"_id": oid})
    if not withdrawal:
        raise HTTPException(status_code=404, detail="Withdrawal not found")

    if withdrawal["status"] != "pending":
        raise HTTPException(status_code=400, detail="Already processed")

    now = datetime.now(timezone.utc)

    # -----------------------------
    # Capital early payout block
    # -----------------------------
    if withdrawal["type"] == "capital":
        print(oid)
        sd = withdrawal.get("scheduledDate")
        if sd:
            # Make sd timezone-aware if it's naive
            if sd.tzinfo is None:
                sd = sd.replace(tzinfo=timezone.utc)
            print( sd, now)
            # if sd > now:
            #     raise HTTPException(status_code=400, detail="Capital still in lock period")

    update_data = {
        "status": approval_data.status,
        "remarks": approval_data.remarks,
        "processedAt": now,
    }

    # -----------------------------
    # PAYOUT
    # -----------------------------
    if approval_data.status == "approved" and approval_data.paymentReference:
        field = BALANCE_FIELD_MAP[withdrawal["type"]]
        wallet = await db.wallets.find_one({"userId": withdrawal["userId"]})

        if wallet[field] < withdrawal["amount"]:
            raise HTTPException(status_code=400, detail="Insufficient balance")

        await db.wallets.update_one(
            {"userId": withdrawal["userId"]},
            {"$inc": {field: -withdrawal["amount"]}, "$set": {"updatedAt": now}}
        )

        await db.transactions.insert_one(Transaction(
            userId=withdrawal["userId"],
            type=withdrawal["type"],
            direction="debit",
            amount=withdrawal["amount"],
            referenceType="withdrawal",
            referenceId=withdrawal_id,
            meta={"paymentReference": approval_data.paymentReference},
        ).dict())

        update_data["status"] = "paid"
        update_data["paymentReference"] = approval_data.paymentReference

    await db.withdrawal_requests.update_one({"_id": oid}, {"$set": update_data})

    # -----------------------------
    # UNFREEZE ONLY WHEN FINAL
    # -----------------------------
    if withdrawal["type"] == "capital" and update_data["status"] in ("paid", "rejected"):
        await db.wallets.update_one(
            {"userId": withdrawal["userId"]},
            {"$set": {"isCapitalWithdrawalPending": False}}
        )

    # -----------------------------
    # SEND EMAIL NOTIFICATION
    # -----------------------------
    user = await db.users.find_one({"id": withdrawal["userId"]})
    email_sent = False
    if user and user.get("email"):
        status_cap = update_data["status"].capitalize()
        email_sent = await send_withdrawal_status_email(
            email=user["email"],
            name=user.get("name", "User"),
            withdrawal_type=withdrawal["type"],
            amount=withdrawal["amount"],
            status=update_data["status"],
            remarks=approval_data.remarks,
            payment_reference=approval_data.paymentReference if approval_data.status == "approved" else None
        )
        
    status_cap = update_data["status"].capitalize()
    
    # Notify user via WebSocket & FCM Push
    await notification_manager.notify_user(
        user_id=withdrawal["userId"],
        title=f"Withdrawal {status_cap}",
        body=f"Your withdrawal of ₹{withdrawal['amount']:,.2f} has been {update_data['status']}.",
        type="withdrawal_status",
        link="/withdrawals"
    )

    return {
        "message": f"Withdrawal {update_data['status']} successfully",
        "emailSent": email_sent
    }

async def send_withdrawal_status_email(
    email: str,
    name: str,
    withdrawal_type: str,
    amount: float,
    status: str,
    remarks: str = None,
    payment_reference: str = None
) -> bool:
    """Send withdrawal approval/rejection/payment email"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("⚠️ SendGrid not configured")
            return False

        # Format withdrawal type for display
        type_display = withdrawal_type.replace("_", " ").title()
        
        # Format amount
        amount_formatted = f"₹{amount:,.2f}"

        # Different templates based on status
        if status == "paid":
            subject = "Withdrawal Processed – Tikhat Foods"
            status_color = "#10b981"
            status_icon = "✅"
            status_text = "Completed"
            message_text = f"Your {type_display} withdrawal request has been processed successfully!"
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: {status_color};">{status_icon} Withdrawal {status_text}</h2>
                  <p>Hi {name},</p>
                  <p>{message_text}</p>
                  
                  <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Amount:</td>
                        <td style="padding: 8px 0; text-align: right; font-size: 20px; color: {status_color};">{amount_formatted}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Type:</td>
                        <td style="padding: 8px 0; text-align: right;">{type_display}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                        <td style="padding: 8px 0; text-align: right; color: {status_color};">{status_text}</td>
                      </tr>
                      {f'<tr><td style="padding: 8px 0; font-weight: bold;">Payment Reference:</td><td style="padding: 8px 0; text-align: right; font-family: monospace;">{payment_reference}</td></tr>' if payment_reference else ''}
                    </table>
                  </div>
                  
                  {f'<div style="background-color: #fef3c7; padding: 15px; border-left: 4px solid #f59e0b; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Note:</strong> {remarks}</p></div>' if remarks else ''}
                  
                  <p>The amount has been transferred to your registered bank account. Please allow 2-3 business days for the amount to reflect in your account.</p>
                  
                  <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                  <p style="font-size: 12px; color: #666;">
                    Best regards,<br>
                    Tikhat Foods Team
                  </p>
                </div>
              </body>
            </html>
            """
            
        elif status == "approved":
            subject = "Withdrawal Approved – Tikhat Foods"
            status_color = "#3b82f6"
            status_icon = "✓"
            status_text = "Approved"
            message_text = f"Your {type_display} withdrawal request has been approved and is being processed."
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: {status_color};">{status_icon} Withdrawal {status_text}</h2>
                  <p>Hi {name},</p>
                  <p>{message_text}</p>
                  
                  <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Amount:</td>
                        <td style="padding: 8px 0; text-align: right; font-size: 20px; color: {status_color};">{amount_formatted}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Type:</td>
                        <td style="padding: 8px 0; text-align: right;">{type_display}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                        <td style="padding: 8px 0; text-align: right; color: {status_color};">{status_text}</td>
                      </tr>
                    </table>
                  </div>
                  
                  {f'<div style="background-color: #fef3c7; padding: 15px; border-left: 4px solid #f59e0b; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Note:</strong> {remarks}</p></div>' if remarks else ''}
                  
                  <div style="background-color: #dbeafe; padding: 15px; border-left: 4px solid #3b82f6; border-radius: 4px; margin: 20px 0;">
                    <p style="margin: 0;">💰 <strong>Funds will be transferred to your registered bank account within 72 hours.</strong></p>
                  </div>
                  
                  <p>You'll receive another notification once the payment is completed.</p>
                  
                  <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                  <p style="font-size: 12px; color: #666;">
                    Best regards,<br>
                    Tikhat Foods Team
                  </p>
                </div>
              </body>
            </html>
            """
            
        else:  # rejected
            subject = "Withdrawal Request Update – Tikhat Foods"
            status_color = "#dc2626"
            status_icon = "✕"
            status_text = "Rejected"
            message_text = f"Unfortunately, your {type_display} withdrawal request could not be processed."
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: {status_color};">{status_icon} Withdrawal {status_text}</h2>
                  <p>Hi {name},</p>
                  <p>{message_text}</p>
                  
                  <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Amount:</td>
                        <td style="padding: 8px 0; text-align: right; font-size: 20px;">{amount_formatted}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Type:</td>
                        <td style="padding: 8px 0; text-align: right;">{type_display}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                        <td style="padding: 8px 0; text-align: right; color: {status_color};">{status_text}</td>
                      </tr>
                    </table>
                  </div>
                  
                  {f'<div style="background-color: #fee2e2; padding: 15px; border-left: 4px solid #dc2626; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Reason:</strong> {remarks}</p></div>' if remarks else ''}
                  
                  <p>Your balance has been restored. If you have any questions, please contact our support team.</p>
                  
                  <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                  <p style="font-size: 12px; color: #666;">
                    Best regards,<br>
                    Tikhat Foods Team
                  </p>
                </div>
              </body>
            </html>
            """

        message = Mail(
            from_email=f"Tikhat Foods <{from_email}>",
            to_emails=email,
            subject=subject,
            html_content=html
        )

        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        if response.status_code == 202:
            print(f"[OK] Withdrawal status email sent to {email}")
            return True

        print(f"[ERROR] SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"[ERROR] Failed to send withdrawal email: {e}")
        return False
    

async def send_withdrawal_request_email(
    email: str,
    name: str,
    withdrawal_type: str,
    amount: float,
    scheduled_date: Optional[datetime] = None,
    beneficiary_name: str = "",
    beneficiary_account: str = ""
) -> bool:
    """Send withdrawal request confirmation email to user"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("[WARNING] SendGrid not configured")
            return False

        # Format withdrawal type for display
        type_display = withdrawal_type.replace("_", " ").title()
        
        # Format amount
        amount_formatted = f"₹{amount:,.2f}"
        
        # Format scheduled date if present
        scheduled_info = ""
        if scheduled_date:
            scheduled_date_str = scheduled_date.strftime("%B %d, %Y")
            scheduled_info = f"""
            <div style="background-color: #fef3c7; padding: 15px; border-left: 4px solid #f59e0b; border-radius: 4px; margin: 20px 0;">
                <p style="margin: 0;"><strong>⏰ Processing Timeline:</strong> Your capital withdrawal will be processed on or after {scheduled_date_str} (15-day processing period).</p>
            </div>
            """
        
        # Beneficiary info
        beneficiary_info = ""
        if beneficiary_name or beneficiary_account:
            beneficiary_info = f"""
            <tr>
                <td style="padding: 8px 0; font-weight: bold;">Beneficiary:</td>
                <td style="padding: 8px 0; text-align: right;">{beneficiary_name}</td>
            </tr>
            """
            if beneficiary_account:
                # Mask account number for security (show last 4 digits)
                if len(beneficiary_account) > 4:
                    masked_account = "XXXX" + beneficiary_account[-4:]
                else:
                    masked_account = beneficiary_account
                    
                beneficiary_info += f"""
                <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Account:</td>
                    <td style="padding: 8px 0; text-align: right; font-family: monospace;">{masked_account}</td>
                </tr>
                """
        
        subject = "Withdrawal Request Received – Tikhat Foods"
        
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
              <h2 style="color: #3b82f6;">📝 Withdrawal Request Submitted</h2>
              <p>Hi {name},</p>
              <p>We have received your {type_display} withdrawal request. Your request is now pending admin approval.</p>
              
              <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #1f2937;">Request Details</h3>
                <table style="width: 100%; border-collapse: collapse;">
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Amount:</td>
                    <td style="padding: 8px 0; text-align: right; font-size: 20px; color: #3b82f6;">{amount_formatted}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Type:</td>
                    <td style="padding: 8px 0; text-align: right;">{type_display}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                    <td style="padding: 8px 0; text-align: right; color: #f59e0b;">Pending Approval</td>
                  </tr>
                  {beneficiary_info}
                </table>
              </div>
              
              {scheduled_info}
              
              <div style="background-color: #dbeafe; padding: 15px; border-left: 4px solid #3b82f6; border-radius: 4px; margin: 20px 0;">
                <p style="margin: 0;"><strong>What's Next?</strong></p>
                <ul style="margin: 10px 0; padding-left: 20px;">
                  <li>Our team will review your withdrawal request</li>
                  <li>You'll receive an email notification once it's approved or if any action is needed</li>
                  <li>After approval, funds will be transferred to your registered bank account</li>
                  <li>Processing typically takes 2-3 business days after approval</li>
                </ul>
              </div>
              
              <p style="font-size: 14px; color: #666;">
                <strong>Note:</strong> You can track the status of your withdrawal request in your dashboard. If you have any questions, please contact our support team.
              </p>
              
              <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
              <p style="font-size: 12px; color: #666;">
                Best regards,<br>
                Tikhat Foods Team<br>
                <a href="mailto:support@tikhat.in" style="color: #3b82f6;">support@tikhat.in</a>
              </p>
            </div>
          </body>
        </html>
        """

        message = Mail(
            from_email=f"Tikhat Foods <{from_email}>",
            to_emails=email,
            subject=subject,
            html_content=html
        )

        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        if response.status_code == 202:
            print(f"[OK] Withdrawal request email sent to {email}")
            return True

        print(f"[ERROR] SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"[ERROR] Failed to send withdrawal request email: {e}")
        return False


async def admin_create_manual_withdrawal_ctrl(
    data: AdminManualWithdrawalCreate,
    current_admin: Dict
) -> dict:
    """Admin creates a manual withdrawal for a user"""
    user = await db.users.find_one({"id": data.userId})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    now = datetime.now(timezone.utc)
    withdrawal_created_at = data.createdAt if data.createdAt else now
    
    # Ensure it's timezone aware if naive
    if withdrawal_created_at.tzinfo is None:
        withdrawal_created_at = withdrawal_created_at.replace(tzinfo=timezone.utc)

    # Initial status
    status = "paid" if data.autoApprove else "pending"
    
    # Create the withdrawal request object
    created_by_info = {
        "adminId": current_admin.get("id") or str(current_admin.get("_id")),
        "adminName": current_admin.get("name"),
        "createdAt": now
    }
    
    # We'll use a temporary ID for transaction reference, 
    # but we'll update it to the actual Mongo ID after insertion.
    withdrawal_dict = {
        "userId": data.userId,
        "type": data.type,
        "amount": data.amount,
        "status": status,
        "remarks": data.remarks,
        "adminRemark": data.remarks,
        "paymentReference": data.paymentReference,
        "createdAt": withdrawal_created_at,
        "processedAt": now if data.autoApprove else None,
        "isManualWithdrawal": True,
        "createdBy": created_by_info,
        "beneficiaryId": None
    }
    
    res = await db.withdrawal_requests.insert_one(withdrawal_dict)
    withdrawal_id = str(res.inserted_id)
    
    if data.autoApprove:
        # Deduct from wallet
        field = BALANCE_FIELD_MAP.get(data.type)
        if not field:
            raise HTTPException(status_code=400, detail="Invalid withdrawal type")
            
        wallet = await db.wallets.find_one({"userId": data.userId})
        if not wallet:
            raise HTTPException(status_code=404, detail="Wallet not found")

        await db.wallets.update_one(
            {"userId": data.userId},
            {
                "$inc": {field: -data.amount},
                "$set": {"updatedAt": now}
            }
        )
        
        # Create transaction record (User sees this)
        transaction = Transaction(
            userId=data.userId,
            type=data.type,
            direction="debit",
            amount=data.amount,
            referenceType="withdrawal", # Masked for user (looks like regular withdrawal)
            referenceId=withdrawal_id,
            meta={
                "remark": data.remarks or "",
                "paymentReference": data.paymentReference
            },
            createdAt=withdrawal_created_at # Match the manual withdrawal date
        )
        await db.transactions.insert_one(transaction.dict())

    # Create audit log
    audit_doc = {
        "id": str(uuid.uuid4()),
        "adminId": current_admin.get("id") or str(current_admin.get("_id")),
        "adminName": current_admin.get("name"),
        "action": "admin_create_withdrawal",
        "resourceType": "withdrawal",
        "resourceId": withdrawal_id,
        "changes": {
            "userId": data.userId,
            "amount": data.amount,
            "type": data.type,
            "status": status,
            "customDate": str(withdrawal_created_at)
        },
        "timestamp": now,
        "createdAt": now
    }
    await db.audit_logs.insert_one(audit_doc)
    
    # Notify user
    await notification_manager.notify_user(
        user_id=data.userId,
        title="Manual Deduction/Withdrawal",
        body=f"An amount of ₹{data.amount:,.2f} has been deducted from your {data.type} balance.",
        type="withdrawal_status",
        link="/withdrawals"
    )
    
    return {
        "message": f"Manual withdrawal created for {user.get('name')}",
        "withdrawalId": withdrawal_id
    }

async def delete_manual_withdrawal_ctrl(
    withdrawal_id: str,
    current_admin: Dict
) -> dict:
    """Delete a manual withdrawal and revert changes if it was paid/approved"""
    try:
        oid = ObjectId(withdrawal_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid withdrawal id format")
        
    withdrawal = await db.withdrawal_requests.find_one({"_id": oid})
    
    if not withdrawal:
        # Fallback to checking string id if it was stored that way
        withdrawal = await db.withdrawal_requests.find_one({"id": withdrawal_id})
        
    if not withdrawal:
        raise HTTPException(status_code=404, detail="Withdrawal not found")
        
    if not withdrawal.get("isManualWithdrawal"):
        raise HTTPException(status_code=400, detail="Only manual withdrawals can be deleted by this action")
        
    now = datetime.now(timezone.utc)
    user_id = withdrawal["userId"]
    amount = withdrawal["amount"]
    w_type = withdrawal["type"]
    
    # Revert wallet balance if it was paid/approved
    if withdrawal.get("status") in ("paid", "approved"):
        field = BALANCE_FIELD_MAP.get(w_type)
        if field:
            await db.wallets.update_one(
                {"userId": user_id},
                {
                    "$inc": {field: amount},
                    "$set": {"updatedAt": now}
                }
            )
            
        # Remove the transaction records (invisible to user)
        # We find by referenceId which matches our withdrawal_id
        await db.transactions.delete_many({"referenceId": withdrawal_id})

    # Create audit log
    audit_doc = {
        "id": str(uuid.uuid4()),
        "adminId": current_admin.get("id") or str(current_admin.get("_id")),
        "adminName": current_admin.get("name"),
        "action": "admin_delete_withdrawal",
        "resourceType": "withdrawal",
        "resourceId": withdrawal_id,
        "changes": {
            "userId": user_id,
            "amount": amount,
            "type": w_type,
            "status": withdrawal.get("status"),
            "isReverted": withdrawal.get("status") in ("paid", "approved")
        },
        "timestamp": now,
        "createdAt": now
    }
    await db.audit_logs.insert_one(audit_doc)
    
    # Delete the withdrawal
    await db.withdrawal_requests.delete_one({"_id": withdrawal["_id"]})
    
    return {"message": "Manual withdrawal deleted and balance reverted successfully"}


async def list_admin_withdrawals(
    status: Optional[str] = None,
) -> List[WithdrawalResponse]:
    """
    Admin: get all withdrawal requests with user + beneficiary info merged
    into a frontend-friendly response.
    """

    query: Dict[str, Any] = {}
    if status:
        query["status"] = status

    cursor = (
        db.withdrawal_requests
        .find(query)
        .sort("createdAt", -1)
    )

    results: List[WithdrawalResponse] = []

    async for w in cursor:
        # base withdrawal document
        w_clean = _sanitize_mongo_doc(w)

        user_id = w_clean.get("userId")
        beneficiary_id = w_clean.get("beneficiaryId")

        # --- Attach user info ---
        user = await db.users.find_one({"id": user_id}) or {}
        user_name = user.get("name", "")
        user_email = user.get("email", "")

        # --- Attach beneficiary snapshot (by bankdetailId) ---
        beneficiary = await db.beneficiaries.find_one(
            {
                "userId": user_id,
                "bankdetailId": beneficiary_id,
            }
        ) or {}

        # Build a frontend-friendly beneficiary snapshot
        beneficiary_snapshot = {
            "id": str(beneficiary.get("_id")) if beneficiary.get("_id") else None,
            "bankdetailId": beneficiary.get("bankdetailId"),
            "type": beneficiary.get("type"),               # "BANK" | "UPI"
            "name": beneficiary.get("name"),
            "accountNumber": beneficiary.get("accountNumber"),
            "ifsc": beneficiary.get("ifsc"),
            "bankName": beneficiary.get("bankName"),
            "branchName": beneficiary.get("branchName"),
            "upiId": beneficiary.get("upiId"),
            "verified": beneficiary.get("verified", False),
        }

        # Merge into dict for WithdrawalResponse
        # NOTE: this assumes your WithdrawalResponse model has at least:
        # - id, userId, userName, userEmail, type, amount, beneficiaryId, status,
        #   scheduledDate, processedAt, remarks, paymentReference, createdAt
        # - and optionally: beneficiary (dict or nested model)
        payload: Dict[str, Any] = {
            **w_clean,
            "userName": user_name,
            "userEmail": user_email,
            "beneficiary": beneficiary_snapshot,   # adjust if your model uses different field name
        }

        # If your WithdrawalResponse includes actualBalance / withdrawableBalance
        # for admin listing you can simply set them to None or 0 to satisfy the model:
        if "actualBalance" in WithdrawalResponse.model_fields:
            payload.setdefault("actualBalance", 0.0)
        if "withdrawableBalance" in WithdrawalResponse.model_fields:
            payload.setdefault("withdrawableBalance", 0.0)

        results.append(WithdrawalResponse(**payload))
    return results



from enum import Enum

# =========================================================
# EARNINGS LOCK-IN PERIOD TYPES
# =========================================================
class EarningsLockInPeriod(str, Enum):
    WEEKLY = "weekly"          # Every Monday
    MONTHLY = "monthly"        # 1st of every month
    BIMONTHLY = "bimonthly"    # 1st & 15th of every month
    QUARTERLY = "quarterly"    # 1st of Jan, Apr, Jul, Oct
    HALFYEARLY = "halfyearly"  # 1st of Jan, Jul
    YEARLY = "yearly"          # 1st of Jan

# =========================================================
# LOCK-IN PERIOD CONFIGURATION
# =========================================================
LOCKIN_CONFIG = {
    "weekly": {
        "display_name": "Weekly (Every Monday)",
        "day_of_week": 0,  # Monday = 0
        "description": "Withdraw earnings every Monday"
    },
    "monthly": {
        "display_name": "Monthly (1st of Month)",
        "day_of_month": 1,
        "description": "Withdraw earnings on the 1st of every month"
    },
    "bimonthly": {
        "display_name": "Bimonthly (1st & 15th of Month)",
        "days_of_month": [1, 15],
        "description": "Withdraw earnings on 1st & 15th of every month"
    },
    "quarterly": {
        "display_name": "Quarterly (Jan 1, Apr 1, Jul 1, Oct 1)",
        "months": [1, 4, 7, 10],  # Jan, Apr, Jul, Oct
        "day_of_month": 1,
        "description": "Withdraw earnings on 1st of Jan, Apr, Jul, Oct"
    },
    "halfyearly": {
        "display_name": "Half-Yearly (Jan 1, Jul 1)",
        "months": [1, 7],  # Jan, Jul
        "day_of_month": 1,
        "description": "Withdraw earnings on 1st of Jan & Jul"
    },
    "yearly": {
        "display_name": "Yearly (Jan 1)",
        "months": [1],  # Jan only
        "day_of_month": 1,
        "description": "Withdraw earnings on 1st of January every year"
    }
}

# =========================================================
# USER: REQUEST LOCK-IN PERIOD CHANGE
# =========================================================
async def request_earnings_lockin_change(
    user_id: str,
    requested_period: str,
    current_user: Dict
) -> Dict:
    """
    User requests to change their earnings lock-in period.
    Request goes to admin for approval.
    """
    
    if user_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    if requested_period not in LOCKIN_CONFIG:
        raise HTTPException(status_code=400, detail="Invalid lock-in period")
    
    # Check if user has pending earnings withdrawal
    pending_withdrawal = await db.withdrawal_requests.find_one({
        "userId": user_id,
        "type": "earnings",
        "status": "pending"
    })
    
    if pending_withdrawal:
        raise HTTPException(
            status_code=400,
            detail="Cannot change lock-in period with pending earnings withdrawal"
        )
    
    # Get current wallet info
    wallet = await db.wallets.find_one({"userId": user_id})
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    current_period = wallet.get("earningsLockInPeriod", "weekly")
    
    if current_period == requested_period:
        raise HTTPException(
            status_code=400,
            detail=f"Lock-in period is already set to {requested_period}"
        )
    
    # Check for existing pending request
    existing_request = await db.earnings_lockin_requests.find_one({
        "userId": user_id,
        "status": "pending"
    })
    
    if existing_request:
        raise HTTPException(
            status_code=400,
            detail="You already have a pending lock-in period change request"
        )
    
    # Create change request
    now = datetime.now(timezone.utc)
    request_data = {
        "userId": user_id,
        "userName": current_user["name"],
        "userEmail": current_user["email"],
        "currentPeriod": current_period,
        "requestedPeriod": requested_period,
        "status": "pending",
        "requestedAt": now,
        "processedAt": None,
        "processedBy": None,
        "remarks": None
    }
    
    result = await db.earnings_lockin_requests.insert_one(request_data)
    
    # Notify Admins
    admins = await get_all_admins()
    for admin in admins:
        await notification_manager.notify_user(
            user_id=admin["id"],
            title="Lock-in Request",
            body=f"User {current_user['name']} requested to change lock-in to {requested_period}.",
            type="earning_lockin",
            link="/admin/earnings"
        )
    
    return {
        "message": "Lock-in period change request submitted for admin approval",
        "requestId": str(result.inserted_id),
        "currentPeriod": current_period,
        "requestedPeriod": requested_period,
        "status": "pending"
    }

# =========================================================
# ADMIN: APPROVE/REJECT LOCK-IN PERIOD CHANGE
# =========================================================
async def admin_process_lockin_request(
    request_id: str,
    approved: bool,
    remarks: Optional[str],
    current_admin: Dict
) -> Dict:
    """
    Admin approves or rejects earnings lock-in period change request.
    """
    from bson import ObjectId
    
    try:
        oid = ObjectId(request_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid request ID")
    
    request = await db.earnings_lockin_requests.find_one({"_id": oid})
    if not request:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if request["status"] != "pending":
        raise HTTPException(status_code=400, detail="Request already processed")
    
    now = datetime.now(timezone.utc)
    new_status = "approved" if approved else "rejected"
    
    # Update request status
    await db.earnings_lockin_requests.update_one(
        {"_id": oid},
        {
            "$set": {
                "status": new_status,
                "processedAt": now,
                "processedBy": current_admin.get("id") or current_admin.get("_id"),
                "processedByName": current_admin.get("name", "Admin"),
                "remarks": remarks
            }
        }
    )
    
    # If approved, update wallet
    if approved:
        await db.wallets.update_one(
            {"userId": request["userId"]},
            {
                "$set": {
                    "earningsLockInPeriod": request["requestedPeriod"],
                    "earningsLockInUpdatedAt": now,
                    "updatedAt": now
                }
            }
        )
        
        message = f"Lock-in period changed to {request['requestedPeriod']}"
    else:
        message = "Lock-in period change request rejected"
    
    # Send email notification (optional)
    # await send_lockin_decision_email(request, approved, remarks)
    
    # Notify User
    body_msg = f"Your Lock-in request was {new_status}."
    if remarks:
        body_msg += f" Remarks: {remarks}"
        
    await notification_manager.notify_user(
        user_id=request["userId"],
        title=f"Lock-in {new_status.capitalize()}",
        body=body_msg,
        type="earning_lockin_status",
        link="/withdrawals"
    )
    
    return {
        "message": message,
        "requestId": request_id,
        "userId": request["userId"],
        "status": new_status,
        "newPeriod": request["requestedPeriod"] if approved else None
    }

# =========================================================
# CHECK IF WITHDRAWAL IS ALLOWED BASED ON LOCK-IN PERIOD
# =========================================================
def is_earnings_withdrawal_allowed(
    lockin_period: str,
    now: Optional[datetime] = None
) -> Dict[str, any]:
    """
    Check if earnings withdrawal is allowed based on lock-in period.
    
    Returns:
    {
        "allowed": bool,
        "reason": str,
        "nextAvailableDate": datetime (if not allowed)
    }
    """
    if now is None:
        now = datetime.now(timezone.utc)
    
    if lockin_period not in LOCKIN_CONFIG:
        return {
            "allowed": False,
            "reason": "Invalid lock-in period configured",
            "nextAvailableDate": None
        }
    
    # WEEKLY: Only Monday
    if lockin_period == "weekly":
        if now.weekday() == 0:  # Monday
            return {"allowed": True, "reason": None, "nextAvailableDate": None}
        else:
            # Calculate next Monday
            days_until_monday = (7 - now.weekday()) % 7
            if days_until_monday == 0:
                days_until_monday = 7
            next_monday = now + timedelta(days=days_until_monday)
            next_monday = next_monday.replace(hour=0, minute=0, second=0, microsecond=0)
            
            return {
                "allowed": False,
                "reason": "Earnings withdrawal allowed only on Monday",
                "nextAvailableDate": next_monday
            }
    
    # MONTHLY: 1st of month
    elif lockin_period == "monthly":
        if now.day == 1:
            return {"allowed": True, "reason": None, "nextAvailableDate": None}
        else:
            # Calculate next 1st
            if now.month == 12:
                next_first = datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
            else:
                next_first = datetime(now.year, now.month + 1, 1, tzinfo=timezone.utc)
            
            return {
                "allowed": False,
                "reason": "Earnings withdrawal allowed only on 1st of month",
                "nextAvailableDate": next_first
            }
    
    # BIMONTHLY: 1st & 15th of every month
    elif lockin_period == "bimonthly":
        allowed_days = LOCKIN_CONFIG["bimonthly"]["days_of_month"]
        
        if now.day in allowed_days:
            return {"allowed": True, "reason": None, "nextAvailableDate": None}
        else:
            # Find next allowed day
            if now.day < 15:
                next_date = datetime(now.year, now.month, 15, tzinfo=timezone.utc)
            else:
                # Next 1st of next month
                if now.month == 12:
                    next_date = datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
                else:
                    next_date = datetime(now.year, now.month + 1, 1, tzinfo=timezone.utc)
            
            return {
                "allowed": False,
                "reason": "Earnings withdrawal allowed only on 1st & 15th of every month",
                "nextAvailableDate": next_date
            }
    
    # QUARTERLY: 1st of Jan, Apr, Jul, Oct
    elif lockin_period == "quarterly":
        quarter_months = LOCKIN_CONFIG["quarterly"]["months"]
        
        if now.day == 1 and now.month in quarter_months:
            return {"allowed": True, "reason": None, "nextAvailableDate": None}
        else:
            # Find next quarter start
            current_month = now.month
            next_quarter_month = None
            
            for qm in quarter_months:
                if qm > current_month:
                    next_quarter_month = qm
                    next_year = now.year
                    break
            
            if next_quarter_month is None:
                next_quarter_month = quarter_months[0]
                next_year = now.year + 1
            else:
                next_year = now.year
            
            next_quarter = datetime(next_year, next_quarter_month, 1, tzinfo=timezone.utc)
            
            return {
                "allowed": False,
                "reason": "Earnings withdrawal allowed only on 1st of Jan, Apr, Jul, Oct",
                "nextAvailableDate": next_quarter
            }
    
    # HALFYEARLY: 1st of Jan, Jul
    elif lockin_period == "halfyearly":
        half_months = LOCKIN_CONFIG["halfyearly"]["months"]
        
        if now.day == 1 and now.month in half_months:
            return {"allowed": True, "reason": None, "nextAvailableDate": None}
        else:
            current_month = now.month
            next_half_month = None
            
            for hm in half_months:
                if hm > current_month:
                    next_half_month = hm
                    next_year = now.year
                    break
            
            if next_half_month is None:
                next_half_month = half_months[0]
                next_year = now.year + 1
            else:
                next_year = now.year
            
            next_half = datetime(next_year, next_half_month, 1, tzinfo=timezone.utc)
            
            return {
                "allowed": False,
                "reason": "Earnings withdrawal allowed only on 1st of Jan & Jul",
                "nextAvailableDate": next_half
            }
    
    # YEARLY: 1st of Jan
    elif lockin_period == "yearly":
        if now.day == 1 and now.month == 1:
            return {"allowed": True, "reason": None, "nextAvailableDate": None}
        else:
            next_jan = datetime(now.year + 1, 1, 1, tzinfo=timezone.utc)
            
            return {
                "allowed": False,
                "reason": "Earnings withdrawal allowed only on 1st of January",
                "nextAvailableDate": next_jan
            }
    
    return {
        "allowed": False,
        "reason": "Unknown error",
        "nextAvailableDate": None
    }

# =========================================================
# GET USER'S CURRENT LOCK-IN PERIOD INFO
# =========================================================
async def get_user_lockin_info(user_id: str) -> Dict:
    """
    Get user's current earnings lock-in period configuration and next available date.
    """
    wallet = await db.wallets.find_one({"userId": user_id})
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    current_period = wallet.get("earningsLockInPeriod", "weekly")
    config = LOCKIN_CONFIG.get(current_period, {})
    
    withdrawal_check = is_earnings_withdrawal_allowed(current_period)
    
    # Check for pending change request
    pending_request = await db.earnings_lockin_requests.find_one({
        "userId": user_id,
        "status": "pending"
    })
    
    return {
        "currentPeriod": current_period,
        "displayName": config.get("display_name", ""),
        "description": config.get("description", ""),
        "canWithdrawNow": withdrawal_check["allowed"],
        "withdrawalBlockReason": withdrawal_check["reason"],
        "nextAvailableDate": withdrawal_check["nextAvailableDate"],
        "hasPendingChangeRequest": pending_request is not None,
        "pendingRequestId": str(pending_request["_id"]) if pending_request else None,
        "availablePeriods": [
            {
                "value": period,
                "displayName": LOCKIN_CONFIG[period]["display_name"],
                "description": LOCKIN_CONFIG[period]["description"]
            }
            for period in LOCKIN_CONFIG.keys()
        ]
    }

# =========================================================
# LIST ADMIN: PENDING LOCK-IN REQUESTS
# =========================================================
async def list_admin_lockin_requests(status: Optional[str] = None) -> list:
    """
    Admin: Get all earnings lock-in period change requests.
    """
    query = {}
    if status:
        query["status"] = status
    
    cursor = db.earnings_lockin_requests.find(query).sort("requestedAt", -1)
    
    results = []
    async for req in cursor:
        req["id"] = str(req.pop("_id"))
        results.append(req)
    
    return results

# =========================================================
# ADMIN: DIRECTLY UPDATE USER'S LOCK-IN PERIOD
# =========================================================
async def admin_update_user_lockin_period(
    user_id: str,
    requested_period: str,
    current_admin: Dict
) -> Dict:
    """
    Admin: Directly update a user's earnings lock-in period.
    """
    if requested_period not in LOCKIN_CONFIG:
        raise HTTPException(status_code=400, detail="Invalid lock-in period")
    
    # Check if user exists
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update wallet
    await db.wallets.update_one(
        {"userId": user_id},
        {
            "$set": {
                "earningsLockInPeriod": requested_period,
                "updatedAt": datetime.now(timezone.utc)
            }
        }
    )

    # Update user (Since active users list reads from user collection)
    res = await db.users.update_one(
        {"id": user_id},
        {
            "$set": {
                "earningsLockInPeriod": requested_period,
                "updatedAt": datetime.now(timezone.utc)
            }
        }
    )
    
    # Audit log
    try:
        audit = AuditLog(
            adminId=str(current_admin.get('id') or current_admin.get('_id') or 'unknown'),
            adminName=current_admin.get('name', 'Admin'),
            action="admin_update_lockin_period",
            resourceType="wallet",
            resourceId=user_id,
            changes={"earningsLockInPeriod": requested_period}
        )
        await db.audit_logs.insert_one(audit.model_dump())
    except Exception as audit_err:
        print(f"Error creating audit log: {audit_err}")
        pass
    
    # Notify User
    await notification_manager.notify_user(
        user_id=user_id,
        title="Lock-in Period Updated",
        body=f"Your earnings lock-in period has been updated to {requested_period}.",
        type="earning_lockin_status",
        link="/withdrawals"
    )
    
    return {
        "message": f"Lock-in period updated to {requested_period} successfully",
        "userId": user_id,
        "newPeriod": requested_period
    }

# # =========================================================
# # CREATE WITHDRAWAL REQUEST (WITH LOCK-IN PERIOD CHECK)
# # =========================================================
# async def create_withdrawal_request(
#     withdrawal_data: WithdrawalRequestCreate,
#     current_user: Dict,
# ) -> WithdrawalResponse:

#     user_id = current_user["id"]

#     wallet = await db.wallets.find_one({"userId": user_id})
#     if not wallet:
#         raise HTTPException(status_code=404, detail="Wallet not found")

#     if withdrawal_data.type not in BALANCE_FIELD_MAP:
#         raise HTTPException(status_code=400, detail="Invalid withdrawal type")

#     # -----------------------------
#     # EARNINGS RULES (WITH LOCK-IN PERIOD CHECK)
#     # -----------------------------
#     if withdrawal_data.type == "earnings":
#         # Minimum withdrawal amount check
#         if withdrawal_data.amount < 1000:
#             raise HTTPException(
#                 status_code=400, 
#                 detail="Minimum earnings withdrawal is 1000"
#             )

#         # ✅ CHECK LOCK-IN PERIOD (REPLACES HARDCODED MONDAY CHECK)
#         lockin_period = wallet.get("earningsLockInPeriod", "weekly")
#         withdrawal_check = is_earnings_withdrawal_allowed(lockin_period)
        
#         if not withdrawal_check["allowed"]:
#             next_date = withdrawal_check.get("nextAvailableDate")
#             if next_date:
#                 next_date_str = next_date.strftime("%B %d, %Y")
#                 raise HTTPException(
#                     status_code=400,
#                     detail=f"{withdrawal_check['reason']}. Next available withdrawal: {next_date_str}"
#                 )
#             else:
#                 raise HTTPException(
#                     status_code=400,
#                     detail=withdrawal_check['reason']
#                 )

#     # -----------------------------
#     # BALANCE CHECK
#     # -----------------------------
#     check = await can_user_withdraw_amount(
#         user_id,
#         withdrawal_data.type,
#         withdrawal_data.amount,
#     )

#     if not check["canWithdraw"]:
#         raise HTTPException(status_code=400, detail=check["reason"])

#     balance_info = check["balanceInfo"]

#     # -----------------------------
#     # Beneficiary validation
#     # -----------------------------
#     beneficiary = await db.beneficiaries.find_one({
#         "userId": user_id,
#         "bankdetailId": withdrawal_data.beneficiaryId,
#     })
#     if not beneficiary:
#         raise HTTPException(status_code=404, detail="Beneficiary not found")

#     # -----------------------------
#     # Capital scheduling
#     # -----------------------------
#     scheduled_date = None
#     if withdrawal_data.type == "capital":
#         scheduled_date = datetime.now(timezone.utc) + timedelta(days=15)

#     withdrawal = WithdrawalRequest(
#         userId=user_id,
#         scheduledDate=scheduled_date,
#         **withdrawal_data.dict(),
#     )

#     res = await db.withdrawal_requests.insert_one(withdrawal.dict(exclude={"id"}))

#     # -----------------------------
#     # FREEZE PROFITS ON CAPITAL
#     # -----------------------------
#     if withdrawal_data.type == "capital":
#         await db.wallets.update_one(
#             {"userId": user_id},
#             {"$set": {"isCapitalWithdrawalPending": True}}
#         )

#     # -----------------------------
#     # SEND EMAIL NOTIFICATION TO USER
#     # -----------------------------
#     email_sent = False
#     if current_user.get("email"):
#         email_sent = await send_withdrawal_request_email(
#             email=current_user["email"],
#             name=current_user.get("name", "User"),
#             withdrawal_type=withdrawal.type,
#             amount=withdrawal.amount,
#             scheduled_date=scheduled_date,
#             beneficiary_name=beneficiary.get("name", ""),
#             beneficiary_account=beneficiary.get("accountNumber", beneficiary.get("upiId", ""))
#         )

#     return WithdrawalResponse(
#         id=str(res.inserted_id),
#         userId=user_id,
#         userName=current_user["name"],
#         userEmail=current_user["email"],
#         type=withdrawal.type,
#         amount=withdrawal.amount,
#         beneficiaryId=withdrawal.beneficiaryId,
#         status=withdrawal.status,
#         scheduledDate=withdrawal.scheduledDate,
#         processedAt=withdrawal.processedAt,
#         remarks=withdrawal.remarks,
#         paymentReference=withdrawal.paymentReference,
#         createdAt=withdrawal.createdAt,
#         actualBalance=balance_info["actualBalance"],
#         withdrawableBalance=balance_info["withdrawableBalance"],
#     )


async def create_withdrawal_request(
    withdrawal_data: WithdrawalRequestCreate,
    current_user: Dict,
) -> WithdrawalResponse:

    user_id = current_user.get("id") or str(current_user.get("_id"))

    wallet = await db.wallets.find_one({"userId": user_id})
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")

    if withdrawal_data.type not in BALANCE_FIELD_MAP:
        raise HTTPException(status_code=400, detail="Invalid withdrawal type")

    # -----------------------------
    # EARNINGS RULES (WITH LOCK-IN PERIOD CHECK)
    # -----------------------------
    if withdrawal_data.type == "earnings":
        # Minimum withdrawal amount check
        if withdrawal_data.amount < 1000:
            raise HTTPException(
                status_code=400, 
                detail="Minimum earnings withdrawal is 1000"
            )

        # ✅ CHECK LOCK-IN PERIOD (REPLACES HARDCODED MONDAY CHECK)
        lockin_period = wallet.get("earningsLockInPeriod", "weekly")
        withdrawal_check = is_earnings_withdrawal_allowed(lockin_period)
        
        if not withdrawal_check["allowed"]:
            next_date = withdrawal_check.get("nextAvailableDate")
            if next_date:
                next_date_str = next_date.strftime("%B %d, %Y")
                raise HTTPException(
                    status_code=400,
                    detail=f"{withdrawal_check['reason']}. Next available withdrawal: {next_date_str}"
                )
            else:
                raise HTTPException(
                    status_code=400,
                    detail=withdrawal_check['reason']
                )

    # -----------------------------
    # BALANCE CHECK
    # -----------------------------
    check = await can_user_withdraw_amount(
        user_id,
        withdrawal_data.type,
        withdrawal_data.amount,
    )

    if not check["canWithdraw"]:
        raise HTTPException(status_code=400, detail=check["reason"])

    balance_info = check["balanceInfo"]

    # -----------------------------
    # Beneficiary validation
    # -----------------------------
    beneficiary = await db.beneficiaries.find_one({
        "userId": user_id,
        "bankdetailId": withdrawal_data.beneficiaryId,
    })
    if not beneficiary:
        raise HTTPException(status_code=404, detail="Beneficiary not found")

    # -----------------------------
    # Capital scheduling
    # -----------------------------
    scheduled_date = None
    if withdrawal_data.type == "capital":
        scheduled_date = datetime.now(timezone.utc) + timedelta(days=15)

    withdrawal = WithdrawalRequest(
        userId=user_id,
        scheduledDate=scheduled_date,
        **withdrawal_data.dict(),
    )

    res = await db.withdrawal_requests.insert_one(withdrawal.dict(exclude={"id"}))
    withdrawal_id = str(res.inserted_id)

    # -----------------------------
    # FREEZE PROFITS ON CAPITAL
    # -----------------------------
    if withdrawal_data.type == "capital":
        await db.wallets.update_one(
            {"userId": user_id},
            {"$set": {"isCapitalWithdrawalPending": True}}
        )

    # -----------------------------
    # SEND EMAIL NOTIFICATION TO USER
    # -----------------------------
    user_email_sent = False
    if current_user.get("email"):
        user_email_sent = await send_withdrawal_request_email(
            email=current_user["email"],
            name=current_user.get("name", "User"),
            withdrawal_type=withdrawal.type,
            amount=withdrawal.amount,
            scheduled_date=scheduled_date,
            beneficiary_name=beneficiary.get("name", ""),
            beneficiary_account=beneficiary.get("accountNumber", beneficiary.get("upiId", ""))
        )

    # -----------------------------
    # SEND EMAIL NOTIFICATION TO ALL ADMINS
    # -----------------------------
    admin_emails_sent = 0
    admins = await get_all_admins()
    
    for admin in admins:
        # Notify Admin via WebSocket & FCM Push
        await notification_manager.notify_user(
            user_id=admin["id"],
            title="New Withdrawal",
            body=f"{current_user.get('name', 'Partner')} requested a ₹{withdrawal.amount:,.2f} withdrawal ({withdrawal.type}).",
            type="withdrawal",
            link="/admin/withdrawals"
        )
        
        admin_email = admin.get("email")
        admin_name = admin.get("name", "Admin")
        
        if admin_email:
            admin_email_sent = await send_withdrawal_request_admin_email(
                admin_email=admin_email,
                admin_name=admin_name,
                user_name=current_user.get("name", "User"),
                user_email=current_user.get("email", ""),
                withdrawal_type=withdrawal.type,
                amount=withdrawal.amount,
                withdrawal_id=withdrawal_id,
                scheduled_date=scheduled_date,
                beneficiary_name=beneficiary.get("name", ""),
                beneficiary_account=beneficiary.get("accountNumber", beneficiary.get("upiId", ""))
            )
            
            if admin_email_sent:
                admin_emails_sent += 1

    print(f"\n{'='*70}")
    print(f"📧 WITHDRAWAL EMAIL SUMMARY")
    print(f"{'='*70}")
    print(f"✅ User email sent: {'Yes' if user_email_sent else 'No'}")
    print(f"✅ Admin emails sent: {admin_emails_sent}/{len(admins)}")
    print(f"{'='*70}")

    return WithdrawalResponse(
        id=withdrawal_id,
        userId=user_id,
        userName=current_user["name"],
        userEmail=current_user["email"],
        type=withdrawal.type,
        amount=withdrawal.amount,
        beneficiaryId=withdrawal.beneficiaryId,
        status=withdrawal.status,
        scheduledDate=withdrawal.scheduledDate,
        processedAt=withdrawal.processedAt,
        remarks=withdrawal.remarks,
        paymentReference=withdrawal.paymentReference,
        createdAt=withdrawal.createdAt,
        actualBalance=balance_info["actualBalance"],
        withdrawableBalance=balance_info["withdrawableBalance"],
    )





async def get_all_admins():
    """Get all admin users from database"""
    try:
        admins = await db.users.find(
            {"role": "admin"},
            {"id": 1, "_id": 1, "name": 1, "email": 1}
        ).to_list(length=None)
        for admin in admins:
            admin["id"] = admin.get("id") or str(admin.get("_id"))
        return admins
    except Exception as e:
        print(f"Error fetching admins: {e}")
        return []

async def send_withdrawal_request_admin_email(
    admin_email: str,
    admin_name: str,
    user_name: str,
    user_email: str,
    withdrawal_type: str,
    amount: float,
    withdrawal_id: str,
    scheduled_date: Optional[datetime] = None,
    beneficiary_name: str = "",
    beneficiary_account: str = ""
) -> bool:
    """Send withdrawal request notification email to admin"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("[WARNING] SendGrid not configured")
            return False

        # Format withdrawal type for display
        type_display = withdrawal_type.replace("_", " ").title()
        
        # Format amount
        amount_formatted = f"₹{amount:,.2f}"
        
        # Format scheduled date if present
        scheduled_info = ""
        if scheduled_date:
            scheduled_date_str = scheduled_date.strftime("%B %d, %Y")
            scheduled_info = f"""
            <tr>
                <td style="padding: 8px 0; font-weight: bold;">Scheduled Date:</td>
                <td style="padding: 8px 0; text-align: right; color: #f59e0b;">{scheduled_date_str}</td>
            </tr>
            """
        
        # Beneficiary info
        beneficiary_info = ""
        if beneficiary_name or beneficiary_account:
            beneficiary_info = f"""
            <tr>
                <td style="padding: 8px 0; font-weight: bold;">Beneficiary:</td>
                <td style="padding: 8px 0; text-align: right;">{beneficiary_name}</td>
            </tr>
            """
            if beneficiary_account:
                beneficiary_info += f"""
                <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Account/UPI:</td>
                    <td style="padding: 8px 0; text-align: right; font-family: monospace;">{beneficiary_account}</td>
                </tr>
                """
        
        subject = f"New Withdrawal Request – {user_name} – {type_display}"
        
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
              <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                <h2 style="margin: 0; font-size: 24px;">⚠️ New Withdrawal Request</h2>
                <p style="margin: 10px 0 0 0; opacity: 0.9;">Requires Admin Attention</p>
              </div>
              
              <p>Hi {admin_name},</p>
              <p><strong>{user_name}</strong> ({user_email}) has submitted a new withdrawal request.</p>
              
              <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #1f2937;">Request Details</h3>
                <table style="width: 100%; border-collapse: collapse;">
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Amount:</td>
                    <td style="padding: 8px 0; text-align: right; font-size: 20px; color: #dc2626;">{amount_formatted}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Type:</td>
                    <td style="padding: 8px 0; text-align: right;">{type_display}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">User:</td>
                    <td style="padding: 8px 0; text-align: right;">{user_name}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">User Email:</td>
                    <td style="padding: 8px 0; text-align: right;">
                      <a href="mailto:{user_email}" style="color: #3b82f6;">{user_email}</a>
                    </td>
                  </tr>
                  {beneficiary_info}
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Withdrawal ID:</td>
                    <td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{withdrawal_id}</td>
                  </tr>
                  {scheduled_info}
                </table>
              </div>
              
              <div style="background-color: #fee2e2; padding: 15px; border-left: 4px solid #dc2626; border-radius: 4px; margin: 20px 0;">
                <p style="margin: 0; font-weight: bold;">⚠️ Action Required:</p>
                <ul style="margin: 10px 0; padding-left: 20px;">
                  <li>Review the withdrawal request in the admin panel</li>
                  <li>Verify beneficiary details</li>
                  <li>Approve or reject the request</li>
                  <li>Add payment reference when processing</li>
                </ul>
              </div>
              
              <div style="text-align: center; margin: 20px 0;">
                <a href="{os.environ.get('ADMIN_DASHBOARD_URL', '#')}/withdrawals" 
                   style="display: inline-block; padding: 12px 24px; background-color: #3b82f6; color: white; text-decoration: none; border-radius: 6px; font-weight: bold;">
                   Review in Admin Dashboard →
                </a>
              </div>
              
              <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
              <p style="font-size: 12px; color: #666;">
                Best regards,<br>
                Tikhat Foods Admin System<br>
                This is an automated notification.
              </p>
            </div>
          </body>
        </html>
        """

        message = Mail(
            from_email=f"Tikhat Foods Admin <{from_email}>",
            to_emails=admin_email,
            subject=subject,
            html_content=html
        )

        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        if response.status_code == 202:
            print(f"[OK] Withdrawal admin notification sent to {admin_email}")
            return True

        print(f"[ERROR] SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"[ERROR] Failed to send admin withdrawal email: {e}")
        return False

async def send_withdrawal_decision_admin_email(
    admin_email: str,
    admin_name: str,
    user_name: str,
    withdrawal_type: str,
    amount: float,
    decision: str,  # "approved", "rejected", "paid"
    decision_by: str,
    decision_time: datetime,
    remarks: Optional[str] = None
) -> bool:
    """Send withdrawal decision notification to other admins"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("[WARNING] SendGrid not configured")
            return False

        # Format decision info
        decision_display = decision.title()
        decision_color = {
            "approved": "#3b82f6",
            "rejected": "#dc2626",
            "paid": "#10b981"
        }.get(decision, "#6b7280")
        
        type_display = withdrawal_type.replace("_", " ").title()
        amount_formatted = f"₹{amount:,.2f}"
        decision_time_str = decision_time.strftime("%B %d, %Y %I:%M %p")
        
        subject = f"Withdrawal {decision_display} – {user_name} – {type_display}"
        
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
              <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                <h2 style="margin: 0; font-size: 24px;">📋 Withdrawal {decision_display}</h2>
                <p style="margin: 10px 0 0 0; opacity: 0.9;">Action taken by {decision_by}</p>
              </div>
              
              <p>Hi {admin_name},</p>
              <p>A withdrawal request has been <strong style="color: {decision_color};">{decision_display}</strong>.</p>
              
              <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="margin-top: 0; color: #1f2937;">Summary</h3>
                <table style="width: 100%; border-collapse: collapse;">
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">User:</td>
                    <td style="padding: 8px 0; text-align: right;">{user_name}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Type:</td>
                    <td style="padding: 8px 0; text-align: right;">{type_display}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Amount:</td>
                    <td style="padding: 8px 0; text-align: right; font-size: 18px; color: {decision_color};">{amount_formatted}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Decision:</td>
                    <td style="padding: 8px 0; text-align: right;">
                      <span style="color: {decision_color}; font-weight: bold;">{decision_display}</span>
                    </td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">By:</td>
                    <td style="padding: 8px 0; text-align: right;">{decision_by}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Time:</td>
                    <td style="padding: 8px 0; text-align: right;">{decision_time_str}</td>
                  </tr>
                </table>
              </div>
              
              {f'<div style="background-color: #fef3c7; padding: 15px; border-left: 4px solid #f59e0b; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Remarks:</strong> {remarks}</p></div>' if remarks else ''}
              
              <div style="text-align: center; margin: 20px 0;">
                <a href="{os.environ.get('ADMIN_DASHBOARD_URL', '#')}/withdrawals" 
                   style="display: inline-block; padding: 10px 20px; background-color: {decision_color}; color: white; text-decoration: none; border-radius: 6px; font-weight: bold;">
                   View in Admin Dashboard →
                </a>
              </div>
              
              <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
              <p style="font-size: 12px; color: #666;">
                This is an automated notification sent to all admins.<br>
                Tikhat Foods Admin System
              </p>
            </div>
          </body>
        </html>
        """

        message = Mail(
            from_email=f"Tikhat Foods Admin <{from_email}>",
            to_emails=admin_email,
            subject=subject,
            html_content=html
        )

        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        if response.status_code == 202:
            print(f"[OK] Withdrawal decision notification sent to admin: {admin_email}")
            return True

        print(f"[ERROR] SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"[ERROR] Failed to send withdrawal decision admin email: {e}")
        return False


