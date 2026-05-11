from typing import Optional
import uuid
from pydantic import BaseModel, Field, EmailStr, validator
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta


class Wallet(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    capitalBalance: float = 0.0
    tradingBalance: float = 0.0
    networkBalance: float = 0.0
    earningsBalance: float = 0.0

    # NEW FIELD
    planId: Optional[str] = None  # Prime / Premium / or None for "No Plan"
    planName: Optional[str] = None  # "No Plan", "Prime", "Premium"
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class WalletResponse(BaseModel):
    capitalBalance: float
    tradingBalance: float
    networkBalance: float
    earningsBalance: float  # For backward compatibility
    totalBalance: float
    updatedAt: datetime
    planId: Optional[str] = None  # Prime / Premium / or None for "No Plan"
    planName: Optional[str] = "No plan"  # "No Plan", "Prime", "Premium"

class TransferRequest(BaseModel):
    fromBalance: str  # 'trading' or 'network'
    toBalance: str    # must be 'capital'
    amount: float


class TransferResponse(BaseModel):
    success: bool
    message: str
    fromBalance: str
    toBalance: str
    amount: float
    newCapitalBalance: float
    newSourceBalance: float
    transactionId: str