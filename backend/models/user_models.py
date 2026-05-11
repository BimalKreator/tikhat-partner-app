import uuid
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta

class CreatedByInfo(BaseModel):
    userId: str
    name: str
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    phone: str
    passwordHash: str
    kycStatus: str = "Not Started"  # Not Started, Pending, Approved, Rejected
    referralCode: str  # Will be set to phone number
    referrerId: Optional[str] = None
    role: str = "user"  # user, admin
    planTierBadge: Optional[str] = None
    status: str = "pending"  # pending, approved, rejected, suspended
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    taiId: Optional[str] = None
    seq: Optional[str]
    earningPercentage: Optional[float] = None
    createdBy: Optional[CreatedByInfo] = None  # Track who created the user
    
class UserCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str
    referralCode: Optional[str] = None
    createdAt: Optional[datetime] = None  # Optional custom date for admin creation
    earningPercentage: Optional[float] = None  # Optional earning % for admin creation

class UserLogin(BaseModel):
    email: EmailStr
    password: str

# NEW: OTP Login Models
class LoginOTPRequest(BaseModel):
    """Step 1: Send OTP after validating email/password"""
    email: EmailStr
    password: str

class VerifyLoginOTPRequest(BaseModel):
    """Step 2: Verify OTP and complete login"""
    email: EmailStr
    otp: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    phone: str
    kycStatus: str
    referralCode: str
    referrerId: Optional[str]
    role: str
    planTierBadge: Optional[str]
    createdAt: datetime
    taiId: Optional[str]
    seq: Optional[str]
    createdBy: Optional[CreatedByInfo] = None  # Track who created the user

# OTP Models - Only email required, phone fetched from DB
class SendOTPRequest(BaseModel):
    email: EmailStr
    verificationType: str = "password_reset"  # password_reset, phone_verification, email_verification

class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str
    verificationType: str = "password_reset"

class PasswordReset(BaseModel):
    email: EmailStr
    otp: str
    newPassword: str

# OTP Storage Model (for database)
class OTPRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    phone: str
    otp: str
    verificationType: str
    expiresAt: datetime
    isUsed: bool = False
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

