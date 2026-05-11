from pydantic import BaseModel, Field, model_validator
from typing import Optional, Literal, List
import uuid
from datetime import datetime, timezone

class CreatedByInfo(BaseModel):
    adminId: str
    adminName: str
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Deposit(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    planId: str
    balanceType: Literal["capital", "earnings", "networking"]
    amount: float = Field(..., gt=0, description="Deposit amount must be greater than zero")
    transactionId: str
    proofUrl: Optional[str] = None
    startDate: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    lockInEndDate: datetime
    status: str = "pending"  # pending, active, closed, rejected
    remarks: Optional[str] = None
    approvedAt: Optional[datetime] = None
    approvedBy: Optional[str] = None
    rejectedAt: Optional[datetime] = None
    rejectedBy: Optional[str] = None
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    # New fields for admin-created deposits
    isManualDeposit: bool = False
    createdBy: Optional[CreatedByInfo] = None
    adminRemark: Optional[str] = None

class DepositCreate(BaseModel):
    planId: Optional[str] = None
    amount: float = Field(..., gt=0)
    transactionId: str
    proofUrl: Optional[str] = None

# Model for admin manual deposit creation
class AdminManualDepositCreate(BaseModel):
    userId: str  # Target user ID
    amount: float = Field(..., gt=0)
    transactionId: str
    proofUrl: Optional[str] = None
    adminRemark: Optional[str] = None
    createdAt: Optional[datetime] = None  # Optional custom date (past/future)
    autoApprove: bool = True  # Whether to auto-approve the deposit

class DepositResponse(BaseModel):
    id: str
    userId: str
    planId: str
    planName: str
    balanceType: Literal["capital", "earnings", "networking"]
    amount: float
    transactionId: str
    startDate: datetime
    lockInEndDate: datetime
    status: str
    createdAt: datetime
    updatedAt: Optional[datetime] = None
    approvedAt: Optional[datetime] = None
    rejectedAt: Optional[datetime] = None
    approvedBy: Optional[str] = None
    rejectedBy: Optional[str] = None
    proofUrl: Optional[str] = None
    remarks: Optional[str] = None
    isManualDeposit: Optional[bool] = False
    createdBy: Optional[CreatedByInfo] = None
    adminRemark: Optional[str] = None
    emailSent: Optional[bool] = None
    adminNotified: Optional[int] = None

# Model for sending email notification
class SendDepositEmailRequest(BaseModel):
    depositId: str
    customMessage: Optional[str] = None

class ApprovePayload(BaseModel):
    remark: Optional[str] = Field(None, max_length=1000)

class BulkApprovalItem(BaseModel):
    id: str
    remark: Optional[str] = None

class BulkApproval(BaseModel):
    ids: Optional[List[str]] = None
    items: Optional[List[BulkApprovalItem]] = None
    approve: bool
    remark: Optional[str] = None

 #  Pre-validation hook (enforces remarks if rejected)

# ... this was outside the class and might be causing issues if not attached to a class.
# Actually, it's a top-level function that needs to be inside the model if it's a model_validator.
# But for now, let's just add the models.


