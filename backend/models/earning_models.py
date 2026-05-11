from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timezone
from enum import Enum
import uuid

class PlanType(str, Enum):
    PRIME = "prime"
    PREMIUM = "premium"

class Earning(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    depositId: str
    planId: str
    planType: str
    date: datetime
    
    # Cost side
    cost: float
    costGst: float
    costPrice: float
    
    # Sales side
    sales: float
    salesGst: float
    salesPrice: float
    
    # Profit side
    grossProfit: float
    profitGst: float
    netProfit: float
    
    balanceType: str = "earning"
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EarningResponse(BaseModel):
    date: str
    sales: float
    cost: float
    grossProfit: float
    netProfit: float
    gst: dict

class EarningListResponse(BaseModel):
    success: bool
    data: list
    totals: Optional[dict] = None

class BackfillEarningsRequest(BaseModel):
    userId: str
    startDate: str  # YYYY-MM-DD
    endDate: str    # YYYY-MM-DD
