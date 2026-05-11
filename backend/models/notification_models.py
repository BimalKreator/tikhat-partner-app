import uuid
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, timezone

class DeviceToken(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    fcm_token: str
    device_type: Optional[str] = "unknown"
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Notification(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str
    body: str
    type: str  # deposit, withdrawal, kyc, earning, etc.
    link: Optional[str] = None  # Frontend route to navigate on click
    is_read: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class NotificationResponse(BaseModel):
    id: str
    title: str
    body: str
    type: str
    link: Optional[str] = None
    is_read: bool
    created_at: datetime

class UnreadCountResponse(BaseModel):
    unread_count: int
