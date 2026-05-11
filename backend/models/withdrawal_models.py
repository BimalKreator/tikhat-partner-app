from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime, timezone


class WithdrawalRequest(BaseModel):
    # No uuid default; Mongo Atlas will use _id
    id: Optional[str] = None

    userId: str
    type: str  # "capital", "earnings", "networking"
    amount: float
    beneficiaryId: Optional[str] = None # Optional for manual admin withdrawals
    status: str = "pending"  # pending, approved, rejected, paid
    scheduledDate: Optional[datetime] = None
    processedAt: Optional[datetime] = None
    remarks: Optional[str] = None
    paymentReference: Optional[str] = None
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    # New fields for admin tracking
    isManualWithdrawal: bool = False
    createdBy: Optional[Dict] = None # {adminId, adminName, createdAt}
    adminRemark: Optional[str] = None


class AdminManualWithdrawalCreate(BaseModel):
    userId: str
    type: str # capital, earnings, networking
    amount: float
    remarks: Optional[str] = None
    createdAt: Optional[datetime] = None
    autoApprove: bool = True
    paymentReference: Optional[str] = None


class WithdrawalRequestCreate(BaseModel):
    type: str
    amount: float
    beneficiaryId: str

class BeneficiarySnapshot(BaseModel):
    id: Optional[str] = None
    bankdetailId: Optional[str] = None
    userId: Optional[str] = None
    type: Optional[str] = None  # BANK | UPI
    name: Optional[str] = None
    accountNumber: Optional[str] = None
    ifsc: Optional[str] = None
    bankName: Optional[str] = None
    branchName: Optional[str] = None
    upiId: Optional[str] = None
    verified: Optional[bool] = None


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
    isManualWithdrawal: bool = False

    # extra fields for UI
    actualBalance: Optional[float] = None
    withdrawableBalance: Optional[float] = None

    # NEW: nested beneficiary snapshot
    beneficiary: Optional[BeneficiarySnapshot] = None


class WithdrawalApproval(BaseModel):
    status: str  # approved, rejected
    remarks: Optional[str] = None
    paymentReference: Optional[str] = None




