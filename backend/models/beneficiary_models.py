from pydantic import BaseModel, Field, field_validator, model_validator, HttpUrl
from typing import Optional, Literal, List
from datetime import datetime, timezone
import uuid
import re

# -------------------------
# Constants / regex
# -------------------------
IFSC_REGEX = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")
# basic UPI id pattern — intentionally conservative
UPI_REGEX = re.compile(r"^[\w.\-]{2,}@[a-zA-Z]{2,}$")


# -------------------------
# Document URL model (like KYCDocUrls)
# -------------------------
class BeneficiaryDocUrls(BaseModel):
    """
    Optional document URLs for verifying beneficiary details.
    - For BANK: passbook / cheque / statement
    - For UPI: screenshot of UPI handle / QR
    All fields are optional; you can enforce "required" in the route if needed.
    """
    bank_passbook: Optional[HttpUrl] = None
    cancelled_cheque: Optional[HttpUrl] = None
    bank_statement: Optional[HttpUrl] = None
    upi_screenshot: Optional[HttpUrl] = None

# -------------------------
# Base + Create Models
# -------------------------
class BeneficiaryBase(BaseModel):
    type: Literal["UPI", "BANK"]
    name: str

    model_config = {
        "extra": "forbid",
    }


class BeneficiaryCreateUPI(BeneficiaryBase):
    type: Literal["UPI"] = "UPI"
    upiId: str
    documentation: Optional[BeneficiaryDocUrls] = None  # e.g., screenshot of UPI ID

    @field_validator("upiId")
    def validate_upi(cls, v: str):
        if not isinstance(v, str) or not UPI_REGEX.match(v):
            raise ValueError("Invalid UPI id format (e.g. username@bank).")
        return v


class BeneficiaryCreateBank(BeneficiaryBase):
    type: Literal["BANK"] = "BANK"
    accountNumber: str
    ifsc: str
    bankName: Optional[str] = None
    branchName: Optional[str] = None
    documentation: Optional[BeneficiaryDocUrls] = None  # e.g., bank passbook scan
    @field_validator("ifsc")
    def validate_ifsc(cls, v: str):
        if not isinstance(v, str) or not IFSC_REGEX.match(v):
            raise ValueError("Invalid IFSC code (format: 4 letters, 0, 6 alnum).")
        return v

    @field_validator("accountNumber")
    def validate_account_number(cls, v: str):
        # basic checks; optionally add more rules (length, digits-only)
        if not isinstance(v, str) or len(v.strip()) < 6:
            raise ValueError("Invalid account number.")
        return v.strip()


# -------------------------
# DB Model (stored shape)
# -------------------------
class Beneficiary(BaseModel):
    bankdetailId: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: str

    type: Literal["UPI", "BANK"]
    name: str

    # Dynamic (optional) fields that cover both types
    upiId: Optional[str] = None
    accountNumber: Optional[str] = None
    ifsc: Optional[str] = None
    bankName: Optional[str] = None
    branchName: Optional[str] = None
    documentation: Optional[BeneficiaryDocUrls] = None  # e.g., URL or file reference
    # approval state
    status: str = Field(
        default="Pending",
        pattern="^(Pending|Approved|Rejected)$"
    )
    remarks: Optional[str] = None

    verified: bool = False
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


    # Ensure DB object is consistent after creation
    @model_validator(mode="after")
    def validate_consistency(self):
        if self.type == "UPI":
            if not self.upiId:
                raise ValueError("upiId is required for type=UPI.")
            if not UPI_REGEX.match(self.upiId):
                raise ValueError("Invalid upiId format.")
            # clear bank fields if present accidentally
            self.accountNumber = None
            self.ifsc = None
            self.bankName = None
            self.branchName = None
        else:  # BANK
            if not self.accountNumber or not self.ifsc:
                raise ValueError("accountNumber and ifsc are required for type=BANK.")
            if not IFSC_REGEX.match(self.ifsc):
                raise ValueError("Invalid IFSC code.")
            # clear UPI field if present
            self.upiId = None
        return self

# -------------------------
# Response Model (what API returns)
# -------------------------
class BeneficiaryResponse(BaseModel):
    bankdetailId: str
    type: Literal["UPI", "BANK"]
    name: str

    upiId: Optional[str]
    accountNumber: Optional[str]
    ifsc: Optional[str]
    bankName: Optional[str]
    branchName: Optional[str]
    documentation: Optional[BeneficiaryDocUrls]
    status: str
    remarks: Optional[str]
    verified: bool
    createdAt: datetime
    updatedAt: datetime


class BeneficiaryPresignItem(BaseModel):
    name: Literal[
        "bank_passbook",
        "cancelled_cheque",
        "bank_statement",
        "upi_screenshot"
    ]
    filename: str
    content_type: str


class BeneficiaryPresignRequest(BaseModel):
    files: List[BeneficiaryPresignItem]

class BeneficiaryApproval(BaseModel):
    status: Literal["Approved", "Rejected"]
    remarks: Optional[str] = None


