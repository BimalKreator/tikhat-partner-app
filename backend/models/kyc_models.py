import uuid
import re
from typing import Optional, List, Annotated
from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator, HttpUrl

# ------------------------------------------------------------
#  Master KYC model (used for MongoDB persistence)
# ------------------------------------------------------------


class KYC(BaseModel):
    """
    Unified KYC model for submission, storage, and approval lifecycle.
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    userId: Optional[str] = None

    # Aadhaar (12 digits) and PAN (uppercase, strict 10-char format)
    aadhaarNumber: Optional[Annotated[str, Field(pattern=r"^\d{12}$")]] = None
    panNumber: Optional[Annotated[str, Field(pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$")]] = None

    # # Masked display fields
    # aadhaarMasked: Optional[str] = None
    # panMasked: Optional[str] = None

    # Uploaded document URLs
    documents: Optional[List[str]] = Field(default_factory=list)
    selfieUrl: Optional[str] = None

    # KYC processing status
    status: str = Field(
        default="Not Started",
        pattern="^(Not Started|Pending|Approved|Rejected)$"
    )
    remarks: Optional[str] = None

    # Metadata
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Validators (Pydantic v2)
    @field_validator("panNumber")
    def validate_pan(cls, v):
        if v:
            v = v.upper()
            if not re.match(r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$", v):
                raise ValueError("Invalid PAN format (e.g., ABCDE1234F).")
        return v

    @field_validator("aadhaarNumber")
    def validate_aadhaar(cls, v):
        if v and not re.match(r"^\d{12}$", v):
            raise ValueError("Invalid Aadhaar number (must be exactly 12 digits).")
        return v
# ------------------------------------------------------------
#  Model for KYC document URLs
# ------------------------------------------------------------
class KYCDocUrls(BaseModel):
    aadhaar_front: HttpUrl
    aadhaar_back: HttpUrl
    pan_card: HttpUrl
    selfie: HttpUrl

# ------------------------------------------------------------
#  Request model for user KYC submission
# ------------------------------------------------------------
class KYCSubmit(BaseModel):
    """
    KYC submission model — used when user submits Aadhaar & PAN.
    """
    aadhaarNumber: Annotated[str, Field(pattern=r"^\d{12}$")]
    panNumber: Annotated[str, Field(pattern=r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$")]
    # new: documents uploaded to S3 — required 4 urls
    documents: KYCDocUrls

    @field_validator("panNumber")
    def validate_pan(cls, v):
        v = v.upper()
        if not re.match(r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$", v):
            raise ValueError("Invalid PAN format (e.g., ABCDE1234F).")
        return v


# ------------------------------------------------------------
#  Request model for admin approval/rejection
# ------------------------------------------------------------
class KYCApproval(BaseModel):
    """
    KYC approval model — used by admin for updating status & remarks.
    """
    status: Annotated[str, Field(pattern="^(Approved|Rejected)$")]
    remarks: Optional[str] = None


# ------------------------------------------------------------
#  Request model for presigned URL generation
# ------------------------------------------------------------
class PresignRequestItem(BaseModel):
    name: str          # "aadhaar_front" | "aadhaar_back" | "pan_card" | "selfie"
    filename: str


#------------------------------------------------------------
#  Request model for multiple presigned URL requests
#------------------------------------------------------------
class PresignRequest(BaseModel):
    files: List[PresignRequestItem]

