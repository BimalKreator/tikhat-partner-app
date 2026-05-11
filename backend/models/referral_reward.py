from pydantic import BaseModel, Field
from datetime import datetime, timezone
import uuid
from typing import Optional

class ReferralReward(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    referrerId: str
    referredUserId: str
    planType: str  # Prime, Premium
    amountUsd: float
    paidAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    notes: Optional[str] = None
