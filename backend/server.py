from http import client
from fastapi import FastAPI, APIRouter, Request, Cookie, Depends, HTTPException, status, File, UploadFile, Form
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from pathlib import Path
import re
import os
import logging
import uuid
import bcrypt
import jwt
import requests
from functools import lru_cache
import time
from bson import ObjectId
from services.finance import calculate_and_post_profits
from utils.utils import hash_password, create_jwt_token, serialize_doc, decode_jwt_token, verify_password, JWT_EXPIRATION_DAYS, get_current_user, get_current_admin
from services.referral import pay_referral_reward
from config.config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_VERIFY_SERVICE_SID, db
from services.arbitrage import fetch_arbitrage_data
from models.transaction import Transaction
from models.user_models import UserCreate, UserResponse, User, CreatedByInfo
from routers.auth_router import api_router as loginRouter
from routers.kyc_routes import kyc_router, admin_kyc_approve_router
from routers.deposit_router import deposit_router
from routers.wallets_router import wallets_router
from routers.beneficiary_router import beneficiary_router, admin_beneficiary_router
from routers.withdrawal_router import withdrawals_router, admin_withdrawals_router
from routers.earning_routes import earning_router
from routers.mlm_router import mlm_router
from routers.notification_router import notification_router, ws_router
from routers.support_router import support_router
from models.deposit_models import Deposit, DepositCreate, DepositResponse
from pymongo import ReturnDocument
import os
import firebase_admin
from firebase_admin import credentials
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from io import BytesIO
import base64
from pytz import timezone as pytz_timezone
from contextlib import asynccontextmanager
from controllers.earning_controller import (
    process_daily_earnings_controller,
    send_daily_earnings_emails_controller
)
# Security
security = HTTPBearer()
scheduler = AsyncIOScheduler()
IST = pytz_timezone('Asia/Kolkata')


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan with daily earnings + email scheduler"""
    
    # Initialize Firebase Admin
    try:
        if not firebase_admin._apps:
            cred_path = os.environ.get("FIREBASE_CREDENTIALS_PATH", "firebase-service-account.json")
            if os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred)
                print(f"✅ FIREBASE ADMIN INITIALIZED using {cred_path}")
            else:
                print(f"⚠️ FIREBASE CREDENTIALS NOT FOUND AT {cred_path}. Push notifications may fail.")
    except Exception as e:
        print(f"❌ Failed to initialize Firebase Admin: {e}")

    job = scheduler.add_job(
        process_daily_earnings_controller,
        trigger=CronTrigger(
            hour=18,
            minute=00,
            timezone=IST
        ),
        id="daily_earnings_and_emails",
        replace_existing=True
    )

    scheduler.start()

    current_time = datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S %Z")
    next_run = job.next_run_time.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S %Z")

    print(f"\n{'='*70}")
    print("✅ SCHEDULER STARTED")
    print(f"{'='*70}")
    print(f"⏰ Current Time : {current_time}")
    print(f"📅 Next Job Run: {next_run} (Earnings + Emails)")
    print(f"{'='*70}\n")

    yield

    scheduler.shutdown()
    print("\n🛑 Scheduler stopped\n")


# Create FastAPI app
app = FastAPI(title="Tikhat API", lifespan=lifespan)
api_router = APIRouter(prefix="/api")

# Add WebSocket router (needs to be at app level)
app.include_router(ws_router)

# ==================== MODELS ====================


class Plan(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    minDeposit: float
    maxMonthlyReturnPercent: float
    lockInDays: int
    withdrawalSchedule: List[int]  # [1] or [1, 15]
    freeCapitalWithdrawalsPerYear: int
    perks: List[str] = []

class PlanResponse(BaseModel):
    id: str
    name: str
    minDeposit: float
    maxMonthlyReturnPercent: float
    lockInDays: int
    withdrawalSchedule: List[int]
    freeCapitalWithdrawalsPerYear: int
    perks: List[str]

class Wallet(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    capitalBalance: float = 0.0
    tradingBalance: float = 0.0  # Profit from investments
    networkBalance: float = 0.0  # MLM commissions and referral rewards
    earningsBalance: float = 0.0  # Legacy field (kept for backward compatibility)
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class WalletResponse(BaseModel):
    capitalBalance: float
    tradingBalance: float
    networkBalance: float
    earningsBalance: float  # For backward compatibility
    totalBalance: float
    updatedAt: datetime

class TransactionResponse(BaseModel):
    id: str
    type: str
    direction: str
    amount: float
    referenceType: str
    referenceId: str
    meta: Dict[str, Any]
    createdAt: datetime

class AdminConfig(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    key: str
    value: Any
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ArbitrageTick(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime
    asset: str
    marketA: str
    priceA: float
    marketB: str
    priceB: float
    spreadPercent: float
    volumeFlag: Optional[str] = None

class ArbitrageResponse(BaseModel):
    timestamp: datetime
    asset: str
    marketA: str
    priceA: float
    marketB: str
    priceB: float
    spreadPercent: float
    volumeFlag: Optional[str]

class Beneficiary(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    type: str  # UPI, BANK
    upiId: Optional[str] = None
    accountNumber: Optional[str] = None
    ifsc: Optional[str] = None
    name: str
    verified: bool = False
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BeneficiaryCreate(BaseModel):
    type: str
    upiId: Optional[str] = None
    accountNumber: Optional[str] = None
    ifsc: Optional[str] = None
    name: str

class BeneficiaryResponse(BaseModel):
    id: str
    type: str
    upiId: Optional[str]
    accountNumber: Optional[str]
    ifsc: Optional[str]
    name: str
    verified: bool
    createdAt: datetime


class PerformancePeriod(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    planId: str
    periodStart: datetime
    periodEnd: datetime
    performancePercent: float  # Admin-set performance %
    status: str = "draft"  # draft, active, closed
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PerformancePeriodCreate(BaseModel):
    planId: str
    periodStart: datetime
    periodEnd: datetime
    performancePercent: float

class PerformancePeriodResponse(BaseModel):
    id: str
    planId: str
    planName: str
    periodStart: datetime
    periodEnd: datetime
    performancePercent: float
    status: str
    createdAt: datetime
    updatedAt: datetime

class ProfitPayout(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    depositId: str
    userId: str
    periodId: str
    planId: str
    profitAmount: float
    status: str = "posted"  # posted, reversed
    creditedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProfitPayoutResponse(BaseModel):
    id: str
    depositId: str
    userId: str
    periodId: str
    planId: str
    profitAmount: float
    status: str
    creditedAt: datetime

class Commission(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    earnerUserId: str  # User receiving commission
    sourceUserId: str  # User whose profit generated this commission
    level: int  # 1-10
    periodId: str
    profitPayoutId: str
    amount: float
    status: str = "posted"  # posted, reversed
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CommissionResponse(BaseModel):
    id: str
    earnerUserId: str
    earnerName: str
    sourceUserId: str
    sourceName: str
    level: int
    periodId: str
    amount: float
    status: str
    createdAt: datetime

class WithdrawalRequest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    type: str  # capital, earnings
    amount: float
    beneficiaryId: str
    status: str = "pending"  # pending, approved, rejected, paid
    scheduledDate: Optional[datetime] = None
    processedAt: Optional[datetime] = None
    remarks: Optional[str] = None
    paymentReference: Optional[str] = None
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class WithdrawalRequestCreate(BaseModel):
    type: str
    amount: float
    beneficiaryId: str

class WithdrawalResponse(BaseModel):
    id: str
    userId: str
    userName: str
    userEmail: str
    type: str
    amount: float
    beneficiaryId: Optional[str] = None
    status: str
    scheduledDate: Optional[datetime] = None
    processedAt: Optional[datetime] = None
    remarks: Optional[str] = None
    paymentReference: Optional[str] = None
    createdAt: datetime

class WithdrawalApproval(BaseModel):
    status: str  # approved, rejected
    remarks: Optional[str] = None
    paymentReference: Optional[str] = None

class CapitalWithdrawalCounter(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    planId: str
    usedCount: int = 0
    periodStartRolling: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SupportTicket(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    category: str  # KYC, Deposits, Withdrawals, Commissions, Rewards, Other
    title: str
    message: str
    status: str = "open"  # open, pending, resolved, closed
    assignedTo: Optional[str] = None
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SupportTicketCreate(BaseModel):
    category: str
    title: str
    message: str

class SupportTicketReply(BaseModel):
    message: str

class SupportTicketResponse(BaseModel):
    id: str

class TicketMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    ticketId: str
    userId: str
    message: str
    isAdmin: bool = False
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    userId: str
    userName: str
    userEmail: str
    category: str
    title: str
    message: str
    status: str
    assignedTo: Optional[str]
    createdAt: datetime
    updatedAt: datetime

class Milestone(BaseModel):
    level: int
    title: str

from models.audit_log import AuditLog

class Notification(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))

class StoredArbitrageTrade(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    pair: str
    dex_a: str
    dex_b: str
    buy_price: float
    sell_price: float
    price_difference_pct: float
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BankDetails(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    accountHolderName: str
    bankName: str
    bankBranch: str
    accountNumber: str
    ifscCode: str
    status: str = "pending"  # pending, approved, rejected
    remarks: Optional[str] = None
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BankDetailsUpdate(BaseModel):
    accountHolderName: str
    bankName: str
    bankBranch: str
    accountNumber: str
    ifscCode: str

class TransferRequest(BaseModel):
    fromBalance: str  # trading, network
    toBalance: str  # capital
    amount: float

    userId: Optional[str] = None  # None for broadcast
    title: str
    message: str
    type: str  # info, success, warning, error
    read: bool = False
    expiresAt: Optional[datetime] = None
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    profitSharePercent: float
    cashRewardUsd: float
    physicalReward: str
    imageUrl: str
    isActive: bool = True


# ==================== AUTH ENDPOINTS ====================


#for login
app.include_router(loginRouter)


@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(current_user: Dict = Depends(get_current_user)):
    """Get current user"""
    return UserResponse(**current_user)

# class PasswordReset(BaseModel):
#     email: EmailStr
#     newPassword: str

# @api_router.post("/auth/reset-password")
# async def reset_password(reset_data: PasswordReset):
#     """Reset user password (simplified - no OTP for MVP)"""
#     user = await db.users.find_one({"email": reset_data.email})
#     if not user:
#         # Don't reveal if email exists
#         return {"message": "If this email exists, password has been reset successfully"}
    
#     # Update password
#     await db.users.update_one(
#         {"email": reset_data.email},
#         {"$set": {"passwordHash": hash_password(reset_data.newPassword)}}
#     )
    
#     return {"message": "Password reset successfully. You can now login with your new password."}


# ==================== TWILIO OTP ENDPOINTS ====================

class OTPRequest(BaseModel):
    phone_number: str
    channel: str = "sms"  # sms or email

class OTPVerify(BaseModel):
    phone_number: str
    code: str

@api_router.post("/otp/send")
async def send_otp(request: OTPRequest):
    """Send OTP via Twilio Verify"""
    try:
        verification = twilio_client.verify.v2.services(TWILIO_VERIFY_SERVICE_SID).verifications.create(
            to=request.phone_number,
            channel=request.channel
        )
        return {"status": verification.status, "message": "OTP sent successfully"}
    except Exception as e:
        logging.error(f"Twilio send OTP error: {str(e)}")
        raise HTTPException(status_code=400, detail="Failed to send OTP. Please check phone number format.")

@api_router.post("/otp/verify")
async def verify_otp(request: OTPVerify):
    """Verify OTP code via Twilio"""
    try:
        check = twilio_client.verify.v2.services(TWILIO_VERIFY_SERVICE_SID).verification_checks.create(
            to=request.phone_number,
            code=request.code
        )
        return {"valid": check.status == "approved", "status": check.status}
    except Exception as e:
        logging.error(f"Twilio verify OTP error: {str(e)}")
        raise HTTPException(status_code=400, detail="Invalid OTP code")

    """Reset user password (simplified - no OTP for MVP)"""
    user = await db.users.find_one({"email": reset_data.email})
    if not user:
        # Don't reveal if email exists
        return {"message": "If this email exists, password has been reset successfully"}
    
    # Update password
    await db.users.update_one(
        {"email": reset_data.email},
        {"$set": {"passwordHash": hash_password(reset_data.newPassword)}}
    )
    
    return {"message": "Password reset successfully. You can now login with your new password."}


# ==================== USER ENDPOINTS ====================

@api_router.get("/users/me", response_model=UserResponse)
async def get_user_profile(current_user: Dict = Depends(get_current_user)):
    """Get user profile"""
    return UserResponse(**current_user)

# ==================== PLANS ENDPOINTS ====================


@api_router.get("/users/referrer")
async def get_referrer_info(current_user: Dict = Depends(get_current_user)):
    """Get current user's referrer information"""
    if not current_user.get('referrerId'):
        return None
    
    referrer = await db.users.find_one({"id": current_user['referrerId']})
    if not referrer:
        return None
    
    return {
        "name": referrer['name'],
        "email": referrer['email'],
        "phone": referrer['phone']
    }


@api_router.get("/plans", response_model=List[PlanResponse])
async def get_plans():
    """Get all investment plans"""
    plans = await db.plans.find().to_list(100)
    return [PlanResponse(**plan) for plan in plans]

# ==================== EARNINGS ENDPOINTS ====================
# Add this with other router includes
api_router.include_router(earning_router)
api_router.include_router(notification_router)
# ==================== DEPOSITS ENDPOINTS ====================
app.include_router(deposit_router)
app.include_router(support_router)


@api_router.get("/deposits", response_model=List[DepositResponse])
async def get_deposits(current_user: Dict = Depends(get_current_user)):
    """Get user deposits"""
    deposits = await db.deposits.find({"userId": current_user['id']}).sort("createdAt", -1).to_list(100)
    
    # Enrich with plan names
    result = []
    for deposit in deposits:
        plan = await db.plans.find_one({"id": deposit['planId']})
        result.append(DepositResponse(
            **deposit,
            planName=plan['name'] if plan else 'Unknown'
        ))
    
    return result

class ApprovePayload(BaseModel):
    remark: Optional[str] = Field(None, max_length=1000)

# @api_router.post("/admin/deposits/{deposit_id}/approve")
# async def approve_deposit(
#     deposit_id: str,
#     payload: ApprovePayload,
#     current_admin: Dict = Depends(get_current_admin),
# ):
#     """Approve a deposit and trigger referral reward if applicable.
#        Idempotent: safe to call multiple times.
#     """
#     deposit = await db.deposits.find_one({"id": deposit_id})
#     if not deposit:
#         raise HTTPException(status_code=404, detail="Deposit not found")

#     # If already active -> idempotent response (no double processing)
#     if deposit.get("status") == "active":
#         return {"message": "Deposit already approved", "depositId": deposit_id}

#     # Get plan
#     plan = await db.plans.find_one({"id": deposit.get("planId")})
#     if not plan:
#         raise HTTPException(status_code=404, detail="Plan not found")

#     now = datetime.now(timezone.utc)

#     # Persist remark + approval metadata atomically
#     update_payload = {
#         "$set": {
#             "status": "active",
#             "approvedAt": now,
#             "approvedBy": {
#                 "adminId": current_admin.get("id"),
#                 "adminName": current_admin.get("name"),
#             },
#             "updatedAt": now
#         }
#     }
#     # Save remark to deposit if provided
#     if payload.remark is not None:
#         update_payload["$set"]["remark"] = payload.remark

#     await db.deposits.update_one({"id": deposit_id}, update_payload)

#     # Credit capital balance (only once; guarded by earlier status check)
#     await db.wallets.update_one(
#         {"userId": deposit["userId"]},
#         {
#             "$inc": {"capitalBalance": deposit["amount"]},
#             "$set": {"updatedAt": now}
#         }
#     )

#     # Create transaction record (include remark)
#     transaction = Transaction(
#         userId=deposit["userId"],
#         type="capital",
#         direction="credit",
#         amount=deposit["amount"],
#         referenceType="deposit",
#         referenceId=deposit_id,
#         meta={
#             "planId": deposit.get("planId"),
#             "transactionId": deposit.get("transactionId"),
#             "remark": payload.remark or deposit.get("remark") or ""
#         }
#     )
#     await db.transactions.insert_one(transaction.dict())

#     # Pay referral reward — ensure this function is idempotent or only pays once
#     await pay_referral_reward(deposit["userId"], plan["name"])

#     # Audit log
#     audit = AuditLog(
#         adminId=current_admin.get("id"),
#         adminName=current_admin.get("name"),
#         action="approve_deposit",
#         resourceType="deposit",
#         resourceId=deposit_id,
#         changes={
#             "status": "active",
#             "remark": payload.remark
#         },
#         timestamp=now
#     )
#     await db.audit_logs.insert_one(audit.model_dump())

#     return {"message": "Deposit approved successfully", "depositId": deposit_id}

# # ==================== DEPOSITS ADMIN ENDPOINTS ==================== Govind
# @api_router.post("/admin/deposits/{deposit_id}/reject")
# async def reject_deposit(
#     deposit_id: str,
#     current_admin: Dict = Depends(get_current_admin)
# ):
#     """Reject a deposit request"""
#     deposit = await db.deposits.find_one({"id": deposit_id})
#     if not deposit:
#         raise HTTPException(status_code=404, detail="Deposit not found")

#     # Prevent reprocessing
#     if deposit.get("status") in ["active", "rejected"]:
#         raise HTTPException(status_code=400, detail=f"Deposit already {deposit['status']}")

#     # Update status to rejected
#     await db.deposits.update_one(
#         {"id": deposit_id},
#         {"$set": {
#             "status": "rejected",
#             "rejectedAt": datetime.now(timezone.utc),
#             "rejectedBy": current_admin["email"]
#         }}
#     )

#     # Optional audit record
#     transaction = Transaction(
#         userId=deposit['userId'],
#         type="capital",
#         direction="none",
#         amount=deposit['amount'],
#         referenceType="deposit_reject",
# The individual approve/reject endpoints are moved to deposit_router.py
# They were previously around line 800-1033.



# Admin approve/reject logic moved to deposit_controller.py and deposit_router.py


# ========================================
# EMAIL NOTIFICATION FUNCTION
# ========================================
async def send_deposit_status_email(
    email: str,
    name: str,
    deposit_id: str,
    amount: float,
    plan_name: str,
    status: str,
    transaction_id: str = None,
    remark: str = None
) -> bool:
    """Send deposit approval/rejection email"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("⚠️ SendGrid not configured")
            return False

        # Format amount
        amount_formatted = f"₹{amount:,.2f}"

        if status == "approved":
            subject = "Deposit Approved – Tikhat Foods"
            status_color = "#10b981"
            status_icon = "✅"
            status_text = "Approved & Activated"
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: {status_color};">{status_icon} Deposit {status_text}</h2>
                  <p>Hi {name},</p>
                  <p>Great news! Your deposit has been approved and your investment is now active.</p>
                  
                  <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Deposit Amount:</td>
                        <td style="padding: 8px 0; text-align: right; font-size: 20px; color: {status_color};">{amount_formatted}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Plan:</td>
                        <td style="padding: 8px 0; text-align: right;">{plan_name}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Deposit ID:</td>
                        <td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{deposit_id}</td>
                      </tr>
                      {f'<tr><td style="padding: 8px 0; font-weight: bold;">Transaction ID:</td><td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{transaction_id}</td></tr>' if transaction_id else ''}
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                        <td style="padding: 8px 0; text-align: right; color: {status_color}; font-weight: bold;">{status_text}</td>
                      </tr>
                    </table>
                  </div>
                  
                  {f'<div style="background-color: #dbeafe; padding: 15px; border-left: 4px solid #3b82f6; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Note:</strong> {remark}</p></div>' if remark else ''}
                  
                  <div style="background-color: #ecfdf5; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0; color: #059669;"><strong>✓ Your capital balance has been credited</strong></p>
                    <p style="margin: 10px 0 0 0; font-size: 14px;">You can now track your investment returns in your wallet.</p>
                  </div>
                  
                  <p>Thank you for investing with Tikhat Foods!</p>
                  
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
            subject = "Deposit Status Update – Tikhat Foods"
            status_color = "#dc2626"
            status_icon = "✕"
            status_text = "Rejected"
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: {status_color};">{status_icon} Deposit {status_text}</h2>
                  <p>Hi {name},</p>
                  <p>Unfortunately, your deposit request could not be approved at this time.</p>
                  
                  <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Deposit Amount:</td>
                        <td style="padding: 8px 0; text-align: right; font-size: 20px;">{amount_formatted}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Plan:</td>
                        <td style="padding: 8px 0; text-align: right;">{plan_name}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Deposit ID:</td>
                        <td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{deposit_id}</td>
                      </tr>
                      {f'<tr><td style="padding: 8px 0; font-weight: bold;">Transaction ID:</td><td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{transaction_id}</td></tr>' if transaction_id else ''}
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                        <td style="padding: 8px 0; text-align: right; color: {status_color}; font-weight: bold;">{status_text}</td>
                      </tr>
                    </table>
                  </div>
                  
                  {f'<div style="background-color: #fee2e2; padding: 15px; border-left: 4px solid #dc2626; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Reason:</strong> {remark}</p></div>' if remark else ''}
                  
                  <div style="background-color: #fef3c7; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0; color: #d97706;"><strong>What to do next:</strong></p>
                    <ul style="margin: 10px 0 0 0; padding-left: 20px;">
                      <li>Please verify your payment details and try again</li>
                      <li>Ensure the transaction ID and amount match your payment</li>
                      <li>Contact our support team if you need assistance</li>
                    </ul>
                  </div>
                  
                  <p>If you believe this is an error, please contact our support team with your deposit details.</p>
                  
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
            print(f"✅ Deposit status email sent to {email}")
            return True

        print(f"❌ SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"❌ Failed to send deposit email: {e}")
        return False


async def generate_deposit_receipt_pdf(
    receipt_id: str,
    partner_name: str,
    partner_id: str,
    plan_name: str,
    payment_type: str,
    payment_datetime: datetime,
    payment_mode: str,
    amount: float,
) -> BytesIO:
    """Generate PDF receipt for deposit approval"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c5f2d'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    header_style = ParagraphStyle(
        'Header',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#666666'),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    # Company Header
    company_info = f"""
    <b>TIKHAT FOODS</b><br/>
    2/53 B, Swarn Jayanti Vihar, Koyla Nagar, Kanpur - 208011<br/>
    +91 91403 17009, 88409 97648<br/>
    support@tikhat.in | www.tikhat.in
    """
    elements.append(Paragraph(company_info, header_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Title
    elements.append(Paragraph("Payment Receipt", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Thank you message
    thank_you_style = ParagraphStyle(
        'ThankYou',
        parent=styles['Normal'],
        fontSize=11,
        alignment=TA_CENTER,
        spaceAfter=20,
        textColor=colors.HexColor('#333333')
    )
    elements.append(Paragraph(
        "Thank you for partnering with Tikhat Foods. Here is the payment confirmation receipt.",
        thank_you_style
    ))
    elements.append(Spacer(1, 0.3*inch))
    
    # Receipt details table
    formatted_datetime = payment_datetime.strftime("%d/%m/%Y %H:%M")
    formatted_amount = f"₹{amount:,.2f}"
    
    receipt_data = [
        ['Receipt No.', receipt_id],
        ['Partner Name', partner_name],
        ['Partner ID', partner_id],
        ['Plan', plan_name],
        ['Payment Type', payment_type],
        ['Payment Date & Time', formatted_datetime],
        ['Payment Mode', payment_mode.upper()],
        ['Total Amount Paid', formatted_amount],
    ]
    
    receipt_table = Table(receipt_data, colWidths=[2.5*inch, 4*inch])
    receipt_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#333333')),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#cccccc')),
        ('BACKGROUND', (1, -1), (1, -1), colors.HexColor('#e8f5e9')),
        ('FONTNAME', (1, -1), (1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (1, -1), (1, -1), 14),
        ('TEXTCOLOR', (1, -1), (1, -1), colors.HexColor('#2c5f2d')),
    ]))
    
    elements.append(receipt_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # Terms and Conditions
    terms_title_style = ParagraphStyle(
        'TermsTitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2c5f2d'),
        spaceAfter=10,
        fontName='Helvetica-Bold'
    )
    
    terms_style = ParagraphStyle(
        'Terms',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#666666'),
        spaceAfter=6,
        leading=12
    )
    
    elements.append(Paragraph("Terms and Conditions", terms_title_style))
    
    terms = [
        "<b>Payment Posting:</b> Payment to your account is subject to credit settlement by your bank and will be posted within a maximum of 2 working days.",
        "<b>Taxes:</b> The above amount is inclusive of applicable Taxes.",
        "<b>Jurisdiction:</b> All claims are subject to the exclusive jurisdiction of Kanpur courts only.",
        "<b>Discrepancies:</b> If you find any discrepancy, please reach out to us at: support@tikhat.in."
    ]
    
    for term in terms:
        elements.append(Paragraph(term, terms_style))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Footer disclaimer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#999999'),
        alignment=TA_CENTER,
        leading=10
    )
    
    footer_text = """
    This is a system-generated receipt and does not require signature. Any unauthorized use, disclosure,
    dissemination or copying of this receipt is strictly prohibited and may be unlawful.
    """
    elements.append(Paragraph(footer_text, footer_style))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    return buffer


async def send_deposit_status_email_with_pdf(
    email: str,
    name: str,
    deposit_id: str,
    amount: float,
    plan_name: str,
    status: str,
    transaction_id: str = None,
    remark: str = None,
    payment_datetime: datetime = None,
    payment_mode: str = "UPI",
    partner_id: str = None
) -> bool:
    """Send deposit approval/rejection email with PDF attachment"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("⚠️ SendGrid not configured")
            return False

        # Format amount
        amount_formatted = f"₹{amount:,.2f}"
        
        # Generate PDF for approved deposits
        pdf_attachment = None
        if status == "approved":
            receipt_pdf_buffer = await generate_deposit_receipt_pdf(
                receipt_id=deposit_id,
                partner_name=name,
                partner_id=partner_id or deposit_id,
                plan_name=plan_name,
                payment_type="Partner On-boarding",
                payment_datetime=payment_datetime or datetime.now(),
                payment_mode=payment_mode,
                amount=amount
            )
            
            # Convert PDF to base64 for email attachment
            pdf_base64 = base64.b64encode(receipt_pdf_buffer.read()).decode()
            pdf_attachment = {
                'content': pdf_base64,
                'type': 'application/pdf',
                'filename': f'tikhat_receipt_{deposit_id}.pdf',
                'disposition': 'attachment'
            }

        if status == "approved":
            subject = "Deposit Approved – Tikhat Foods"
            status_color = "#10b981"
            status_icon = "✅"
            status_text = "Approved & Activated"
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: {status_color};">{status_icon} Deposit {status_text}</h2>
                  <p>Hi {name},</p>
                  <p>Great news! Your deposit has been approved and your investment is now active.</p>
                  
                  <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Deposit Amount:</td>
                        <td style="padding: 8px 0; text-align: right; font-size: 20px; color: {status_color};">{amount_formatted}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Plan:</td>
                        <td style="padding: 8px 0; text-align: right;">{plan_name}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Deposit ID:</td>
                        <td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{deposit_id}</td>
                      </tr>
                      {f'<tr><td style="padding: 8px 0; font-weight: bold;">Transaction ID:</td><td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{transaction_id}</td></tr>' if transaction_id else ''}
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                        <td style="padding: 8px 0; text-align: right; color: {status_color}; font-weight: bold;">{status_text}</td>
                      </tr>
                    </table>
                  </div>
                  
                  {f'<div style="background-color: #dbeafe; padding: 15px; border-left: 4px solid #3b82f6; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Note:</strong> {remark}</p></div>' if remark else ''}
                  
                  <div style="background-color: #ecfdf5; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0; color: #059669;"><strong>✓ Your capital balance has been credited</strong></p>
                    <p style="margin: 10px 0 0 0; font-size: 14px;">You can now track your investment returns in your wallet.</p>
                  </div>
                  
                  <div style="background-color: #fff4e6; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ff9800;">
                    <p style="margin: 0; color: #e65100;"><strong>📎 Payment Receipt Attached</strong></p>
                    <p style="margin: 10px 0 0 0; font-size: 14px;">Your official payment receipt is attached to this email as a PDF.</p>
                  </div>
                  
                  <p>Thank you for investing with Tikhat Foods!</p>
                  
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
            subject = "Deposit Status Update – Tikhat Foods"
            status_color = "#dc2626"
            status_icon = "✕"
            status_text = "Rejected"
            
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: {status_color};">{status_icon} Deposit {status_text}</h2>
                  <p>Hi {name},</p>
                  <p>Unfortunately, your deposit request could not be approved at this time.</p>
                  
                  <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <table style="width: 100%; border-collapse: collapse;">
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Deposit Amount:</td>
                        <td style="padding: 8px 0; text-align: right; font-size: 20px;">{amount_formatted}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Plan:</td>
                        <td style="padding: 8px 0; text-align: right;">{plan_name}</td>
                      </tr>
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Deposit ID:</td>
                        <td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{deposit_id}</td>
                      </tr>
                      {f'<tr><td style="padding: 8px 0; font-weight: bold;">Transaction ID:</td><td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{transaction_id}</td></tr>' if transaction_id else ''}
                      <tr>
                        <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                        <td style="padding: 8px 0; text-align: right; color: {status_color}; font-weight: bold;">{status_text}</td>
                      </tr>
                    </table>
                  </div>
                  
                  {f'<div style="background-color: #fee2e2; padding: 15px; border-left: 4px solid #dc2626; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Reason:</strong> {remark}</p></div>' if remark else ''}
                  
                  <div style="background-color: #fef3c7; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <p style="margin: 0; color: #d97706;"><strong>What to do next:</strong></p>
                    <ul style="margin: 10px 0 0 0; padding-left: 20px;">
                      <li>Please verify your payment details and try again</li>
                      <li>Ensure the transaction ID and amount match your payment</li>
                      <li>Contact our support team if you need assistance</li>
                    </ul>
                  </div>
                  
                  <p>If you believe this is an error, please contact our support team with your deposit details.</p>
                  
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
        
        # Add PDF attachment for approved deposits
        if pdf_attachment:
            message.attachment = Attachment(
                file_content=FileContent(pdf_attachment['content']),
                file_type=FileType(pdf_attachment['type']),
                file_name=FileName(pdf_attachment['filename']),
                disposition=Disposition(pdf_attachment['disposition'])
            )

        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        if response.status_code == 202:
            print(f"✅ Deposit status email sent to {email}")
            if pdf_attachment:
                print(f"📎 PDF receipt attached: {pdf_attachment['filename']}")
            return True

        print(f"❌ SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"❌ Failed to send deposit email: {e}")
        return False



# ==================== WALLET ENDPOINTS ====================

app.include_router(wallets_router)

# @api_router.post("/wallets/transfer")
# async def transfer_balance(
#     transfer_data: TransferRequest,
#     current_user: Dict = Depends(get_current_user)
# ):
#     """Transfer from trading/network balance to capital balance"""
#     wallet = await db.wallets.find_one({"userId": current_user['id']})
#     if not wallet:
#         raise HTTPException(status_code=404, detail="Wallet not found")
    
#     # Validate source balance
#     if transfer_data.fromBalance == 'trading':
#         if wallet.get('tradingBalance', 0) < transfer_data.amount:
#             raise HTTPException(status_code=400, detail="Insufficient trading balance")
#     elif transfer_data.fromBalance == 'network':
#         if wallet.get('networkBalance', 0) < transfer_data.amount:
#             raise HTTPException(status_code=400, detail="Insufficient network balance")
#     else:
#         raise HTTPException(status_code=400, detail="Invalid source balance")
    
#     # Only allow transfer to capital
#     if transfer_data.toBalance != 'capital':
#         raise HTTPException(status_code=400, detail="Can only transfer to capital balance")
    
#     # Perform transfer
#     update_dict = {
#         "capitalBalance": wallet.get('capitalBalance', 0) + transfer_data.amount,
#         "updatedAt": datetime.now(timezone.utc)
#     }
    
#     if transfer_data.fromBalance == 'trading':
#         update_dict['tradingBalance'] = wallet.get('tradingBalance', 0) - transfer_data.amount
#     else:
#         update_dict['networkBalance'] = wallet.get('networkBalance', 0) - transfer_data.amount
    
#     await db.wallets.update_one(
#         {"userId": current_user['id']},
#         {"$set": update_dict}
#     )
    
#     # Create transaction
#     transaction = Transaction(
#         userId=current_user['id'],
#         type="capital",
#         direction="credit",
#         amount=transfer_data.amount,
#         referenceType="transfer",
#         referenceId=str(uuid.uuid4()),
#         meta={"from": transfer_data.fromBalance, "to": "capital"}
#     )


# ==================== BANK DETAILS ENDPOINTS ====================

@api_router.get("/config/bank-details")
async def get_public_bank_details():
    """Get bank details for deposits (public)"""
    return {
        "bank_account_name": "Tikhat Foods",
        "bank_name": "Bank of Baroda",
        "bank_branch": "Sarai Maswanpur Branch, Kanpur",
        "bank_account_number": "28050200000673",
        "bank_ifsc": "BARB0SAPRBS",
        "upi_id": ""  # Add your UPI ID if you have one
    }
# @api_router.get("/config/bank-details")
# async def get_public_bank_details():
#     """Get bank details for deposits (public)"""
#     configs = await db.admin_config.find({"key": {"$in": ["bank_account_name", "bank_account_number", "bank_ifsc", "bank_name", "bank_branch", "upi_id"]}}).to_list(10)
#     return {config['key']: config['value'] for config in configs}
    


app.include_router(beneficiary_router)
app.include_router(admin_beneficiary_router)

# ==================== ARBITRAGE TRADES STORAGE ====================

@api_router.get("/arbitrage/stored")
async def get_stored_arbitrage_trades(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    dex: Optional[str] = None,
    token: Optional[str] = None,
    min_profit: float = 0.0,
    max_profit: float = 0.5,  # Changed to 0.5%
    limit: int = 100
):
    """Get stored arbitrage trades with filters"""
    query = {
        "price_difference_pct": {"$gte": min_profit, "$lte": max_profit}
    }
    
    if start_date:
        query['timestamp'] = {"$gte": datetime.fromisoformat(start_date.replace('Z', '+00:00'))}
    if end_date:
        if 'timestamp' in query:
            query['timestamp']['$lte'] = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        else:
            query['timestamp'] = {"$lte": datetime.fromisoformat(end_date.replace('Z', '+00:00'))}
    
    if dex:
        query['$or'] = [{"dex_a": {"$regex": dex, "$options": "i"}}, {"dex_b": {"$regex": dex, "$options": "i"}}]
    
    if token:
        query['pair'] = {"$regex": token, "$options": "i"}
    
    trades = await db.arbitrage_trades.find(query).sort("timestamp", -1).limit(limit).to_list(limit)
    
    # Remove MongoDB _id to avoid serialization error
    result = [{k: v for k, v in trade.items() if k != '_id'} for trade in trades]
    
    return result

@api_router.get("/arbitrage/stats")
async def get_arbitrage_stats():
    """Get arbitrage statistics for last month"""
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    
    trades = await db.arbitrage_trades.find({
        "timestamp": {"$gte": thirty_days_ago},
        "price_difference_pct": {"$gte": 0.0, "$lte": 1.0}
    }).to_list(10000)
    
    if len(trades) == 0:
        return {"avgProfit": 0, "highestProfit": 0, "count": 0}
    
    profits = [t['price_difference_pct'] for t in trades]
    
    return {
        "avgProfit": sum(profits) / len(profits),
        "highestProfit": max(profits),
        "count": len(trades)
    }

    await db.transactions.insert_one(transaction.dict())
    
    return {"message": "Transfer successful", "amount": transfer_data.amount}

# ==================== TRANSACTIONS ENDPOINTS ====================

# @api_router.get("/transactions", response_model=List[TransactionResponse])
# async def get_transactions(
#     type: Optional[str] = None,
#     current_user: Dict = Depends(get_current_user)
# ):
#     """Get user transactions"""
#     query = {"userId": current_user['id']}
#     if type:
#         query['type'] = type
    
#     transactions = await db.transactions.find(query).sort("createdAt", -1).limit(100).to_list(100)
#     return [TransactionResponse(**txn) for txn in transactions]
@api_router.get("/transactions", response_model=List[TransactionResponse])
async def get_transactions(
    type: Optional[str] = None,
    current_user: Dict = Depends(get_current_user)
):
    """Get user transactions"""
    query = {"userId": current_user['id']}
    if type:
        query['type'] = type
    
    transactions = await db.transactions.find(query).sort("createdAt", -1).limit(100).to_list(100)
    
    # Sanitize meta to hide admin-only fields from users
    for txn in transactions:
        if 'meta' in txn and isinstance(txn['meta'], dict):
            txn['meta'].pop('isManualDeposit', None)
            txn['meta'].pop('createdBy', None)
            if 'adminRemark' in txn['meta']:
                txn['meta']['remark'] = txn['meta'].pop('adminRemark')
    
    # Get only pending deposits for the same user
    pending_deposits = await db.deposits.find({
        "userId": current_user['id'],
        "status": "pending"  # Only fetch pending deposits
    }).sort("createdAt", -1).to_list(100)
    
    # Transform deposits to match transaction format
    for deposit in pending_deposits:
        deposit['type'] = 'deposit'
        deposit['direction'] = 'credit'
        deposit['description'] = f"Deposit - {deposit.get('balanceType', 'capital')}"
        deposit['referenceType'] = 'deposit'
        deposit['referenceId'] = str(deposit.get('_id'))
        deposit['meta'] = {
            'planId': deposit.get('planId'),
            'balanceType': deposit.get('balanceType'),
            'transactionId': deposit.get('transactionId'),
            'lockInEndDate': deposit.get('lockInEndDate'),
            'status': deposit.get('status')  # Include status in meta
        }
    
    # Combine and sort by createdAt
    all_transactions = transactions + pending_deposits
    all_transactions.sort(key=lambda x: x.get('createdAt', ''), reverse=True)
    
    return [TransactionResponse(**txn) for txn in all_transactions[:100]]
# ==================== KYC ENDPOINTS ====================

#KYC submission with strong validation - Govind

#for kyc Submit
app.include_router(kyc_router)


# ==================== ARBITRAGE ENDPOINTS ====================

@api_router.get("/arbitrage/opportunities")
async def get_arbitrage_opportunities():
    """Get arbitrage opportunities (proxy to external API)"""
    data = fetch_arbitrage_data()
    
    # Transform data to our format if needed
    if isinstance(data, list):
        return data
    elif isinstance(data, dict) and 'opportunities' in data:
        return data['opportunities']
    else:
        return []

# ==================== BENEFICIARY ENDPOINTS ====================
# Beneficiary routes are included via beneficiary_router above
# ==================== ADMIN ENDPOINTS ====================

#for KYC approve/reject - Govind
app.include_router(admin_kyc_approve_router)

@api_router.get("/admin/config")
async def get_admin_config(current_admin: Dict = Depends(get_current_admin)):
    """Get admin configuration"""
    configs = await db.admin_config.find().to_list(100)
    return {config['key']: config['value'] for config in configs}

@api_router.post("/admin/config")
async def set_admin_config(
    key: str,
    value: Any,
    current_admin: Dict = Depends(get_current_admin)
):
    """Set admin configuration"""
    await db.admin_config.update_one(
        {"key": key},
        {"$set": {"value": value, "updatedAt": datetime.now(timezone.utc)}},
        upsert=True
    )
    
    return {"message": "Configuration updated successfully"}


# ==================== PERFORMANCE PERIOD ENDPOINTS ====================

@api_router.post("/admin/performance-periods", response_model=PerformancePeriodResponse)
async def create_performance_period(
    period_data: PerformancePeriodCreate,
    current_admin: Dict = Depends(get_current_admin)
):
    """Create a new performance period"""
    # Get plan
    plan = await db.plans.find_one({"id": period_data.planId})
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    # Validate performance percent
    if period_data.performancePercent > plan['maxMonthlyReturnPercent']:
        raise HTTPException(
            status_code=400,
            detail=f"Performance percent cannot exceed plan maximum of {plan['maxMonthlyReturnPercent']}%"
        )
    
    # Create period
    period = PerformancePeriod(**period_data.dict())
    await db.performance_periods.insert_one(period.dict())
    
    return PerformancePeriodResponse(
        **period.dict(),
        planName=plan['name']
    )

@api_router.get("/admin/performance-periods", response_model=List[PerformancePeriodResponse])
async def get_performance_periods(current_admin: Dict = Depends(get_current_admin)):
    """Get all performance periods"""
    periods = await db.performance_periods.find().sort("createdAt", -1).to_list(100)
    
    result = []
    for period in periods:
        plan = await db.plans.find_one({"id": period['planId']})
        result.append(PerformancePeriodResponse(
            **period,
            planName=plan['name'] if plan else 'Unknown'
        ))
    
    return result

@api_router.post("/admin/performance-periods/{period_id}/close")
async def close_performance_period(
    period_id: str,
    current_admin: Dict = Depends(get_current_admin)
):
    """Close a performance period and post profits"""
    period = await db.performance_periods.find_one({"id": period_id})
    if not period:
        raise HTTPException(status_code=404, detail="Performance period not found")
    
    if period['status'] == 'closed':
        raise HTTPException(status_code=400, detail="Period already closed")
    
    # Post profits and commissions
    result = await calculate_and_post_profits(period_id)
    
    # Update period status
    await db.performance_periods.update_one(
        {"id": period_id},
        {"$set": {"status": "closed", "updatedAt": datetime.now(timezone.utc)}}
    )
    
    return {
        "message": "Performance period closed successfully",
        **result
    }

# ==================== PROFIT PAYOUT ENDPOINTS ====================

@api_router.get("/payouts/profits", response_model=List[ProfitPayoutResponse])
async def get_profit_payouts(current_user: Dict = Depends(get_current_user)):
    """Get user's profit payouts"""
    payouts = await db.profit_payouts.find({"userId": current_user['id']}).sort("creditedAt", -1).to_list(100)
    return [ProfitPayoutResponse(**payout) for payout in payouts]

# ==================== COMMISSION ENDPOINTS ====================

@api_router.get("/commissions", response_model=List[CommissionResponse])
async def get_commissions(current_user: Dict = Depends(get_current_user)):
    """Get user's commission earnings"""
    commissions = await db.commissions.find({"earnerUserId": current_user['id']}).sort("createdAt", -1).to_list(100)
    
    result = []
    for comm in commissions:
        # Get source user name
        source_user = await db.users.find_one({"id": comm['sourceUserId']})
        result.append(CommissionResponse(
            **comm,
            earnerName=current_user['name'],
            sourceName=source_user['name'] if source_user else 'Unknown'
        ))
    
    return result

@api_router.get("/commissions/by-level")
async def get_commissions_by_level(current_user: Dict = Depends(get_current_user)):
    """Get commission earnings grouped by level"""
    commissions = await db.commissions.find({"earnerUserId": current_user['id']}).to_list(1000)
    
    # Group by level
    by_level = {}
    for level in range(1, 11):
        level_commissions = [c for c in commissions if c['level'] == level]
        total = sum(c['amount'] for c in level_commissions)
        by_level[f"L{level}"] = {
            "level": level,
            "count": len(level_commissions),
            "total": total
        }
    
    return by_level




# ==================== WITHDRAWAL ENDPOINTS ====================
app.include_router(withdrawals_router)

app.include_router(admin_withdrawals_router)

@api_router.post("/admin/withdrawals/{withdrawal_id}/approve")
async def approve_withdrawal(
    withdrawal_id: str,
    approval_data: WithdrawalApproval,
    current_admin: Dict = Depends(get_current_admin)
):
    """Approve or reject withdrawal request"""
    withdrawal = await db.withdrawal_requests.find_one({"id": withdrawal_id})
    if not withdrawal:
        raise HTTPException(status_code=404, detail="Withdrawal request not found")
    
    if withdrawal['status'] != 'pending':
        raise HTTPException(status_code=400, detail="Withdrawal already processed")
    
    # Update withdrawal status
    update_data = {
        "status": approval_data.status,
        "remarks": approval_data.remarks,
        "processedAt": datetime.now(timezone.utc)
    }
    
    if approval_data.status == 'approved':
        # If marking as paid, add payment reference
        if approval_data.paymentReference:
            update_data['status'] = 'paid'
            update_data['paymentReference'] = approval_data.paymentReference
            
            # Deduct from wallet
            wallet = await db.wallets.find_one({"userId": withdrawal['userId']})
            if wallet:
                if withdrawal['type'] == 'capital':
                    new_balance = wallet['capitalBalance'] - withdrawal['amount']
                    await db.wallets.update_one(
                        {"userId": withdrawal['userId']},
                        {"$set": {"capitalBalance": new_balance, "updatedAt": datetime.now(timezone.utc)}}
                    )
                else:
                    new_balance = wallet['earningsBalance'] - withdrawal['amount']
                    await db.wallets.update_one(
                        {"userId": withdrawal['userId']},
                        {"$set": {"earningsBalance": new_balance, "updatedAt": datetime.now(timezone.utc)}}
                    )
                
                # Create transaction
                transaction = Transaction(
                    userId=withdrawal['userId'],
                    type=withdrawal['type'],
                    direction='debit',
                    amount=withdrawal['amount'],
                    referenceType='withdrawal',
                    referenceId=withdrawal_id,
                    meta={'paymentReference': approval_data.paymentReference}
                )
                await db.transactions.insert_one(transaction.dict())
    
    await db.withdrawal_requests.update_one(
        {"id": withdrawal_id},
        {"$set": update_data}
    )
    
    return {"message": f"Withdrawal {approval_data.status} successfully"}


@api_router.get("/mlm/network-tree")
async def get_network_tree(current_user: Dict = Depends(get_current_user)):
    """Get user's referral network tree (10 levels) with capital balances"""
    
    async def get_level_referrals(user_ids, level):
        """Recursively get referrals at each level"""
        if level > 10 or not user_ids:
            return []
        
        referrals = []
        next_level_ids = []
        
        for user_id in user_ids:
            # Get direct referrals of this user
            direct_refs = await db.users.find({"referrerId": user_id}).to_list(100)
            
            for ref in direct_refs:
                # Get wallet to show capital balance
                wallet = await db.wallets.find_one({"userId": ref['id']})
                capital = wallet.get('capitalBalance', 0) if wallet else 0
                
                referrals.append({
                    "id": ref['id'],
                    "name": ref['name'],
                    "email": ref['email'],
                    "phone": ref['phone'],
                    "capitalBalance": capital,
                    "level": level,
                    "kycStatus": ref.get('kycStatus', 'Not Started')
                })
                
                next_level_ids.append(ref['id'])
        
        # Get next level recursively
        if next_level_ids:
            next_level = await get_level_referrals(next_level_ids, level + 1)
            referrals.extend(next_level)
        
        return referrals
    
    # Start from current user
    tree = await get_level_referrals([current_user['id']], 1)
    
    # Group by level
    by_level = {}
    for i in range(1, 11):
        by_level[f"L{i}"] = [r for r in tree if r['level'] == i]
    
    return {
        "total_network": len(tree),
        "by_level": by_level,
        "all_referrals": tree
    }

# ==================== SUPPORT TICKET ENDPOINTS ====================
# Moved to routers/support_router.py + controllers/support_controller.py


# ==================== MLM ENDPOINTS ====================

@api_router.get("/mlm/settings")
async def get_mlm_settings():
    """Get MLM settings"""
    # Return default settings (can be made configurable via AdminConfig later)
    return {
        "commission_rates": COMMISSION_RATES,
        "referral_reward": {
            "prime": 100,
            "premium": 300,
            "requireKycApproved": True,
            "currency": "USD"
        }
    }

@api_router.get("/mlm/earnings-summary")
async def get_mlm_earnings_summary(current_user: Dict = Depends(get_current_user)):
    """Get MLM earnings summary for user"""
    # Get direct referrals
    direct_referrals = await db.users.find({"referrerId": current_user['id']}).to_list(100)
    
    # Count by plan type
    prime_count = 0
    premium_count = 0
    
    for referral in direct_referrals:
        # Check if they have deposits
        deposits = await db.deposits.find({"userId": referral['id'], "status": "active"}).to_list(10)
        if deposits:
            # Get plan for first deposit
            first_deposit = deposits[0]
            plan = await db.plans.find_one({"id": first_deposit['planId']})
            if plan:
                if plan['name'] == 'Prime':
                    prime_count += 1
                elif plan['name'] == 'Premium':
                    premium_count += 1
    
    # Get referral rewards paid
    referral_rewards = await db.referral_rewards.find({"referrerId": current_user['id']}).to_list(100)
    total_referral_rewards_usd = sum(r['amountUsd'] for r in referral_rewards)


# ==================== BULK OPERATIONS ENDPOINTS ====================

class BulkUserAction(BaseModel):
    user_ids: List[str]
    action: str  # approve, activate, deactivate, delete

@api_router.post("/admin/users/bulk-action")
async def bulk_user_action(
    action_data: BulkUserAction,
    current_admin: Dict = Depends(get_current_admin)
):
    """Perform bulk action on multiple users"""
    count = 0
    
    for user_id in action_data.user_ids:
        try:
            if action_data.action == 'approve':
                await db.users.update_one({"id": user_id}, {"$set": {"status": "approved"}})
            elif action_data.action == 'activate':
                await db.users.update_one({"id": user_id}, {"$set": {"active": True}})
            elif action_data.action == 'deactivate':
                await db.users.update_one({"id": user_id}, {"$set": {"active": False}})
            elif action_data.action == 'delete':
                await db.users.delete_one({"id": user_id})
            count += 1
        except Exception as e:
            logging.error(f"Bulk action error for user {user_id}: {str(e)}")
    
    # Audit log
    audit = AuditLog(
        adminId=current_admin['id'],
        adminName=current_admin['name'],
        action=f"bulk_{action_data.action}",
        resourceType="users",
        resourceId=",".join(action_data.user_ids),
        changes={"action": action_data.action, "count": count}
    )
    await db.audit_logs.insert_one(audit.model_dump())
    
    return {"message": f"Bulk {action_data.action} completed for {count} users"}

class BulkApproval(BaseModel):
    ids: List[str]
    approve: bool

@api_router.post("/admin/kyc/bulk-approve")
async def bulk_kyc_approve(
    approval_data: BulkApproval,
    current_admin: Dict = Depends(get_current_admin)
):
    """Bulk approve/reject KYC requests"""
    status = "Approved" if approval_data.approve else "Rejected"
    count = 0
    
    for kyc_id in approval_data.ids:
        kyc = await db.kyc.find_one({"id": kyc_id})
        if kyc:
            await db.kyc.update_one({"id": kyc_id}, {"$set": {"status": status, "updatedAt": datetime.now(timezone.utc)}})
            await db.users.update_one({"id": kyc['userId']}, {"$set": {"kycStatus": status}})
            count += 1
    
    return {"message": f"Bulk KYC {status.lower()} completed for {count} requests"}

# Bulk deposits approve/reject moved to deposit_router.py


# ==================== BALANCE CONTROL ENDPOINTS ====================

class BalanceAdjustment(BaseModel):
    user_id: str
    balance_type: str  # capital, trading, network
    amount: float
    action: str  # add, remove, freeze, unfreeze
    notes: str

@api_router.post("/admin/balances/adjust")
async def adjust_user_balance(
    adjustment: BalanceAdjustment,
    current_admin: Dict = Depends(get_current_admin)
):
    """Adjust user balance (add/remove/freeze)"""
    wallet = await db.wallets.find_one({"userId": adjustment.user_id})
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    if adjustment.action in ['add', 'remove']:
        amount = adjustment.amount if adjustment.action == 'add' else -adjustment.amount
        field = f"{adjustment.balance_type}Balance"
        
        await db.wallets.update_one(
            {"userId": adjustment.user_id},
            {"$inc": {field: amount}, "$set": {"updatedAt": datetime.now(timezone.utc)}}
        )
        
        # Create transaction
        transaction = Transaction(
            userId=adjustment.user_id,
            type=adjustment.balance_type,
            direction='credit' if adjustment.action == 'add' else 'debit',
            amount=abs(amount),
            referenceType='admin_adjustment',
            referenceId=str(uuid.uuid4()),
            meta={"notes": adjustment.notes, "admin": current_admin['name']}
        )
        await db.transactions.insert_one(transaction.dict())
    
    # Audit log
    audit = AuditLog(
        adminId=current_admin['id'],
        adminName=current_admin['name'],
        action='balance_adjustment',
        resourceType='wallet',
        resourceId=adjustment.user_id,
        changes={"type": adjustment.balance_type, "action": adjustment.action, "amount": adjustment.amount}
    )
    await db.audit_logs.insert_one(audit.model_dump())
    
    return {"message": "Balance adjusted successfully"}

    
    # Get commissions by level
    commissions = await db.commissions.find({"earnerUserId": current_user['id']}).to_list(1000)
    
    per_level_commissions = []
    for level in range(1, 11):
        level_commissions = [c for c in commissions if c['level'] == level]
        total_earned = sum(c['amount'] for c in level_commissions)
        
        # Last 30 days (handle timezone-aware comparison)
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        last_30d = 0
        for c in level_commissions:
            created = c.get('createdAt')
            if created:
                # Ensure timezone-aware comparison
                if isinstance(created, str):
                    created = datetime.fromisoformat(created.replace('Z', '+00:00'))
                elif created.tzinfo is None:
                    created = created.replace(tzinfo=timezone.utc)
                if created >= thirty_days_ago:
                    last_30d += c['amount']
        
        per_level_commissions.append({
            "level": level,
            "rate": COMMISSION_RATES[level - 1],
            "total_earned": total_earned,
            "last_30d": last_30d,
            "lifetime": total_earned
        })
    
    # Total commission
    commission_lifetime = sum(c['amount'] for c in commissions)
    commission_30d = 0
    for c in commissions:
        created = c.get('createdAt')
        if created:
            if isinstance(created, str):
                created = datetime.fromisoformat(created.replace('Z', '+00:00'))
            elif created.tzinfo is None:
                created = created.replace(tzinfo=timezone.utc)
            if created >= thirty_days_ago:
                commission_30d += c['amount']
    
    return {
        "direct_referrals": {
            "prime_count": prime_count,
            "premium_count": premium_count,
            "total_paid_usd": total_referral_rewards_usd,
            "pending_count": len(direct_referrals) - len(referral_rewards)
        },
        "per_level_commissions": per_level_commissions,
        "totals": {
            "commission_lifetime": commission_lifetime,
            "commission_30d": commission_30d,
            "referral_rewards_lifetime": total_referral_rewards_usd
        }
    }
app.include_router(mlm_router)


# ==================== ADMIN USERS ENDPOINTS ====================

# Replace the above commented function with this optimized version -govind
@api_router.get("/admin/users")
async def get_all_users(
    search: Optional[str] = None,
    current_admin: Dict = Depends(get_current_admin)
):
    """Get all users with optional search"""

    query = {}
    if search:
        query = {
            "$or": [
                {"name": {"$regex": search, "$options": "i"}},
                {"email": {"$regex": search, "$options": "i"}},
                {"phone": {"$regex": search, "$options": "i"}},
                {"referralCode": {"$regex": search, "$options": "i"}}
            ]
        }

    try:
        users = (
            await db.users.find(query)
            .sort("createdAt", -1)
            .limit(100)
            .to_list(100)
        )

        result = []

        for user in users:
            # avoid ObjectId serialization
            user_dict = {k: v for k, v in user.items() if k != "_id"}

            # consistent userId
            user_id = user.get("id") or (
                str(user["_id"]) if user.get("_id") is not None else None
            )
            if not user_id:
                continue  # skip broken user docs silently

            wallet = await db.wallets.find_one({"userId": user_id})

            capital = 0
            earnings = 0
            lockin_period = "weekly"
            if wallet:
                capital = wallet.get("capitalBalance", 0) or 0
                earnings = wallet.get("earningsBalance", 0) or 0
                lockin_period = wallet.get("earningsLockInPeriod", "weekly")

            deposits = await db.deposits.find(
                {"userId": user_id, "status": "active"}
            ).to_list(100)

            total_invested = sum(
                (d.get("amount", 0) or 0) for d in deposits
            )

            result.append({
                **user_dict,
                "capitalBalance": capital,
                "earningsBalance": earnings,
                "earningsLockInPeriod": lockin_period,
                "totalInvested": total_invested,
                "activeDeposits": len(deposits),
            })

        return result

    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")

# generator: atomic per-year incremental TAI id
async def generate_tai_id():
    year = datetime.now().year
    counter_id = f"TFP_{year}"

    # Atomically increment and return the document
    result = await db.counters.find_one_and_update(
        {"_id": counter_id},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=ReturnDocument.AFTER
    )

    seq_num = result.get("seq", 1)
    return f"TFP{year}{seq_num}"

# @api_router.post("/admin/users/{user_id}/toggle-active")
# async def toggle_user_active(
#     user_id: str,
#     active: bool,
#     current_admin: Dict = Depends(get_current_admin)
# ):
#     """Activate or deactivate a user — assign taiId when activated."""
#     user = await db.users.find_one({"id": user_id})
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")

#     new_status = "approved" if active else "pending"
#     update_data = {"active": active, "status": new_status}

#     # Assign taiId when activating and no taiId exists yet
#     tai_id_assigned = None
#     if active and not user.get("taiId"):
#         tai_id_assigned = await generate_tai_id()
#         update_data["taiId"] = tai_id_assigned

#     await db.users.update_one({"id": user_id}, {"$set": update_data})

#     # Audit log
#     audit = AuditLog(
#         adminId=current_admin['id'],
#         adminName=current_admin['name'],
#         action="toggle_user_active",
#         resourceType="user",
#         resourceId=user_id,
#         changes=update_data
#     )
#     await db.audit_logs.insert_one(audit.model_dump())

#     return {
#         "message": f"User {'activated' if active else 'deactivated'} successfully",
#         "status": new_status,
#         "taiId": tai_id_assigned or user.get("taiId")
#     }
@api_router.post("/admin/users/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: str,
    active: bool,
    current_admin: Dict = Depends(get_current_admin)
):
    """Activate or deactivate a user — assign taiId when activated."""
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    new_status = "approved" if active else "pending"
    update_data = {"active": active, "status": new_status}

    # Assign taiId when activating and no taiId exists yet
    tai_id_assigned = None
    if active and not user.get("taiId"):
        tai_id_assigned = await generate_tai_id()
        update_data["taiId"] = tai_id_assigned

    await db.users.update_one({"id": user_id}, {"$set": update_data})

    # Send email notification
    email_sent = False
    if user.get("email"):
        email_sent = await send_user_status_email(
            email=user["email"],
            name=user.get("name", "User"),
            active=active,
            tai_id=tai_id_assigned or user.get("taiId")
        )

    # Audit log
    audit = AuditLog(
        adminId=current_admin['id'],
        adminName=current_admin['name'],
        action="toggle_user_active",
        resourceType="user",
        resourceId=user_id,
        changes=update_data
    )
    await db.audit_logs.insert_one(audit.model_dump())

    return {
        "message": f"User {'activated' if active else 'deactivated'} successfully",
        "status": new_status,
        "taiId": tai_id_assigned or user.get("taiId"),
        "emailSent": email_sent
    }


async def send_user_status_email(email: str, name: str, active: bool, tai_id: str = None) -> bool:
    """Send account activation/deactivation email"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("⚠️ SendGrid not configured")
            return False

        if active:
            subject = "Account Activated – Welcome to Tikhat Foods!"
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: #10b981;">🎉 Your Account is Now Active!</h2>
                  <p>Hi {name},</p>
                  <p>Great news! Your Tikhat Foods account has been activated.</p>
                  {f'<div style="background-color: #f3f4f6; padding: 15px; border-radius: 5px; margin: 20px 0;"><p style="margin: 0;"><strong>Your TAI ID:</strong> <span style="font-size: 18px; color: #4F46E5;">{tai_id}</span></p></div>' if tai_id else ''}
                  <p>You can now:</p>
                  <ul>
                    <li>Access all features</li>
                    <li>Place orders</li>
                    <li>Manage your profile</li>
                  </ul>
                  <p style="margin-top: 30px;">Welcome to the Tikhat Foods family!</p>
                  <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                  <p style="font-size: 12px; color: #666;">
                    Best regards,<br>
                    Tikhat Foods Team
                  </p>
                </div>
              </body>
            </html>
            """
        else:
            subject = "Account Status Update – Tikhat Foods"
            html = f"""
            <html>
              <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
                  <h2 style="color: #dc2626;">Account Deactivated</h2>
                  <p>Hi {name},</p>
                  <p>Your Tikhat Foods account has been temporarily deactivated.</p>
                  <p>If you believe this is an error or would like to reactivate your account, please contact our support team.</p>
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
            print(f"✅ Status email sent to {email}")
            return True

        print(f"❌ SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"❌ Failed to send status email: {e}")
        return False


@api_router.post("/admin/users/create")
async def admin_create_user(
    user_data: UserCreate,
    current_admin: Dict = Depends(get_current_admin)
):
    """Admin creates a new user (non-admin only)"""

    # Prevent creation of another admin via frontend/admin panel
    if hasattr(user_data, "role") and user_data.role.lower() == "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin accounts can only be created via backend service, not from the admin panel"
        )

    # Check if email already exists
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    # Check if phone already exists
    existing_phone = await db.users.find_one({"phone": user_data.phone})
    if existing_phone:
        raise HTTPException(status_code=400, detail="Phone number already exists")

    # Use admin's phone number as referral code
    referral_code = current_admin.get('phone', str(uuid.uuid4())[:8])

    # Get the next sequence number for TAI ID
    counter = await db.counters.find_one_and_update(
        {"_id": "user_seq"},
        {"$inc": {"seq": 1}},
        upsert=True,
        return_document=True
    )
    seq = counter["seq"]
    
    # Use custom createdAt if provided, else default to current time
    user_created_at = user_data.createdAt if user_data.createdAt else datetime.now(timezone.utc)
    
    # Create createdBy info to track who created this user
    created_by_info = CreatedByInfo(
        userId=current_admin.get('id'),
        name=current_admin.get('name', 'Admin'),
        createdAt=datetime.now(timezone.utc)  # When admin created this user
    )
    
    user = User(
        name=user_data.name,
        email=user_data.email,
        phone=user_data.phone,
        passwordHash=hash_password(user_data.password),
        referrerId=current_admin.get('id'),
        referralCode=referral_code,
        kycStatus="Approved",
        status="approved",
        active=True,
        role="user",
        seq=str(seq),
        createdAt=user_created_at,  # Use custom or default date
        createdBy=created_by_info,  # Track who created this user
    )

    await db.users.insert_one(user.dict())

    # Set earningPercentage if provided
    if user_data.earningPercentage is not None:
        earning_pct = user_data.earningPercentage
        if 0 <= earning_pct <= 100:
            await db.users.update_one(
                {"id": user.id},
                {"$set": {"earningPercentage": earning_pct}}
            )

    # Create wallet
    wallet = Wallet(userId=user.id)
    await db.wallets.insert_one(wallet.dict())

    # Audit log
    audit = AuditLog(
        adminId=current_admin['id'],
        adminName=current_admin['name'],
        action="create_user",
        resourceType="user",
        resourceId=user.id,
        changes={
            "email": user.email,
            "name": user.name,
            "referralCode": referral_code,
            "createdBy": current_admin.get('name'),
            "customCreatedAt": str(user_created_at),
            "earningPercentage": user_data.earningPercentage
        }
    )
    await db.audit_logs.insert_one(audit.model_dump())

    return {
        "message": "User created successfully",
        "referralCode": referral_code,
        "user": UserResponse(**user.dict())
    }



@api_router.post("/admin/users/{user_id}/approve-registration")
async def approve_user_registration(
    user_id: str,
    approve: bool,
    current_admin: Dict = Depends(get_current_admin)
):
    """Approve or reject user registration"""
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    new_status = "approved" if approve else "rejected"
    
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"status": new_status}}
    )
    
    # Audit log
    audit = AuditLog(
        adminId=current_admin['id'],
        adminName=current_admin['name'],
        action="approve_user_registration",
        resourceType="user",
        resourceId=user_id,
        changes={"status": new_status}
    )
    await db.audit_logs.insert_one(audit.model_dump())
    
    return {"message": f"User registration {'approved' if approve else 'rejected'} successfully"}

class UpdateUserRoleRequest(BaseModel):
    role: str  # user, admin, subadmin

@api_router.post("/admin/users/{user_id}/update-role")
async def update_user_role(
    user_id: str,
    role_data: UpdateUserRoleRequest,
    current_admin: Dict = Depends(get_current_admin)
):
    """Update user role (user, admin, subadmin)"""
    user = await db.users.find_one({"id": user_id})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Validate role
    valid_roles = ["user", "admin", "subadmin"]
    new_role = role_data.role.lower()
    if new_role not in valid_roles:
        raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of: {', '.join(valid_roles)}")
    
    old_role = user.get("role", "user")
    
    # Update user role
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"role": new_role}}
    )
    
    # Audit log
    audit = AuditLog(
        adminId=current_admin['id'],
        adminName=current_admin['name'],
        action="update_user_role",
        resourceType="user",
        resourceId=user_id,
        changes={"oldRole": old_role, "newRole": new_role}
    )
    await db.audit_logs.insert_one(audit.model_dump())
    
    return {
        "message": f"User role updated from '{old_role}' to '{new_role}' successfully",
        "role": new_role
    }

# ==================== ADMIN DEPOSITS ENDPOINTS ====================

# All Admin Deposit endpoints are now handled by deposit_router.py

# Admin Deposit endpoints are now in deposit_router.py

    
# ==================== SYSTEM SETTINGS ENDPOINTS ====================

@api_router.get("/admin/system/stats")
async def get_system_stats(current_admin: Dict = Depends(get_current_admin)):
    """Get system statistics for dashboard"""
    total_users = await db.users.count_documents({})
    kyc_pending = await db.kyc.count_documents({"status": "Pending"})
    kyc_approved = await db.kyc.count_documents({"status": "Approved"})
    
    # Get total invested
    active_deposits = await db.deposits.find({"status": "active"}).to_list(1000)
    total_invested = sum(d['amount'] for d in active_deposits)
    
    # Get pending withdrawals
    pending_withdrawals = await db.withdrawal_requests.count_documents({"status": "pending"})
    approved_withdrawals = await db.withdrawal_requests.count_documents({"status": "approved"})
    
    return {
        "totalUsers": total_users,
        "kycPending": kyc_pending,
        "kycApproved": kyc_approved,
        "totalInvested": total_invested,
        "totalDeposits": len(active_deposits),
        "pendingWithdrawals": pending_withdrawals,
        "approvedWithdrawals": approved_withdrawals
    }

@api_router.get("/admin/audit-logs")
async def get_audit_logs(
    limit: int = 100,
    current_admin: Dict = Depends(get_current_admin)
):
    """Get audit logs"""
    logs = await db.audit_logs.find().sort("createdAt", -1).limit(limit).to_list(limit)
    return logs


# CORS middleware - MUST be added before including routers
allowed_origins = os.environ.get("CORS_ORIGINS")

if allowed_origins:
    origins = allowed_origins.split(",")
else:
    origins = [
        "https://partner.tikhat.in",
        "https://tikhat-partner.vercel.app",
        "https://tikhatpartner.onrender.com",
        "http://localhost:3000",
        "http://localhost:8000",
        "http://localhost:5173",
    ]
print("CORS allowed origins:", origins)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include router
app.include_router(api_router)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)



# Background task removed - using on-demand fetching with caching instead

# @app.on_event("startup")
# async def startup_event():
#     logging.info("Tradeict Network API started")

# @app.on_event("shutdown")
# async def shutdown_db_client():
#     client.close()

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Tradeict Network API"}