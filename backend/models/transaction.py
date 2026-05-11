from pydantic import BaseModel, Field
from typing import Dict, Any
from datetime import datetime, timezone
import uuid


class Transaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    type: str  # capital, earnings
    direction: str  # credit, debit
    amount: float
    referenceType: str  # deposit, profit, commission, withdrawal
    referenceId: str
    meta: Dict[str, Any] = {}
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
