import uuid
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime, timezone

class MLMSubscription(BaseModel):
    """MLM Subscription linked to a deposit"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    depositId: str  # Links to the capital deposit
    planId: str
    currentLevel: int = 1
    currentTitle: str = "Associate"
    profitSharePercent: float = 10.0
    totalDirectReferrals: int = 0
    totalTeamSize: int = 0
    totalTeamBusiness: float = 0.0  # Sum of all downline deposits
    isActive: bool = True
    activatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MLMReward(BaseModel):
    """Rewards earned at each level"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str
    mlmSubscriptionId: str
    level: int
    title: str
    profitSharePercent: float
    cashRewardUsd: float
    physicalReward: str
    achievedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    claimed: bool = False
    claimedAt: Optional[datetime] = None

class MLMEarning(BaseModel):
    """Daily MLM earnings from team"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str  # User who earns
    mlmSubscriptionId: str
    fromUserId: str  # Team member who generated profit
    fromDepositId: str  # Deposit that generated profit
    date: datetime
    baseNetProfit: float  # Net profit from team member's deposit
    profitSharePercent: float  # User's current level percentage
    mlmEarning: float  # Actual MLM earning (baseNetProfit * profitSharePercent)
    level: int  # User's current level when earning
    balanceType: str = "networking"
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MLMTeamMember(BaseModel):
    """Represents a team member in the hierarchy"""
    userId: str
    name: str
    email: str
    phone: str
    level: int  # Distance from sponsor (1 = direct, 2 = indirect, etc.)
    joinedAt: datetime
    totalBusiness: float
    isActive: bool
    currentMLMLevel: int
    currentMLMTitle: str

class MLMSubscriptionCreate(BaseModel):
    """Create MLM subscription (triggered after deposit approval)"""
    depositId: Optional[str] = None

class MLMSubscriptionResponse(BaseModel):
    id: str
    userId: str
    depositId: str
    currentLevel: int
    currentTitle: str
    profitSharePercent: float
    totalDirectReferrals: int
    totalTeamSize: int
    totalTeamBusiness: float
    isActive: bool
    nextLevel: Optional[Dict] = None  # Next level requirements
    activatedAt: datetime

class MLMDashboardResponse(BaseModel):
    subscription: MLMSubscriptionResponse
    teamMembers: List[MLMTeamMember]
    monthlyEarnings: float
    totalEarnings: float
    rewardsEarned: List[MLMReward]
    nextReward: Optional[Dict] = None