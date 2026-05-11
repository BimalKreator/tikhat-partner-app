from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime, timezone
import uuid

class AuditLog(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    adminId: str
    adminName: str
    action: str  # create_user, approve_kyc, approve_withdrawal, etc.
    resourceType: str  # user, kyc, withdrawal, deposit, etc.
    resourceId: str
    changes: Dict[str, Any] = {}
    ipAddress: Optional[str] = None
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
