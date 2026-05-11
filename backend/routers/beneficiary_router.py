from typing import Union, List, Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from utils.utils import get_current_user
from config.config import db
from models.beneficiary_models import (
    BeneficiaryCreateUPI,
    BeneficiaryCreateBank,
    BeneficiaryResponse,
    BeneficiaryPresignRequest,
    BeneficiaryApproval,
)
from controllers.beneficiary_controller import (
    create_or_update_beneficiary,
    get_bank_details,
    generate_beneficiary_presigned_put,
    approve_beneficiary,
    list_beneficiaries_admin,
)

beneficiary_router = APIRouter(prefix="/api", tags=["Beneficiary"])

CreateBeneficiaryUnion = Union[BeneficiaryCreateUPI, BeneficiaryCreateBank]


@beneficiary_router.post(
    "/bank-details",
    response_model=BeneficiaryResponse,
)
async def upsert_beneficiary(
    data: CreateBeneficiaryUnion,
    current_user=Depends(get_current_user),
):
    return await create_or_update_beneficiary(data, current_user, db)


@beneficiary_router.get("/bank-details", response_model=List[BeneficiaryResponse])
async def get_beneficiary_details_all(
    current_user=Depends(get_current_user),
):
    """
    Returns: [] or [{...}, {...}] only for the current user (mobile profile).
    """
    items = await get_bank_details(current_user, db)
    return items


@beneficiary_router.post("/bank-details/presign")
async def presign_beneficiary_files(
    payload: BeneficiaryPresignRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Generate presigned PUT URLs for beneficiary documents.

    Allowed names:
      - bank_passbook
      - cancelled_cheque
      - bank_statement
      - upi_screenshot
    """
    if not payload.files:
        raise HTTPException(status_code=400, detail="At least 1 file is required")

    allowed_names = {
        "bank_passbook",
        "cancelled_cheque",
        "bank_statement",
        "upi_screenshot",
    }

    uploads = []

    for item in payload.files:
        if item.name not in allowed_names:
            raise HTTPException(
                status_code=400, detail=f"Invalid file name {item.name}"
            )

        presigned = generate_beneficiary_presigned_put(
            user_id=current_user["id"],
            doc_name=item.name,
            filename=item.filename,
            content_type=item.content_type,
        )
        uploads.append(presigned)

    return {"uploads": uploads}


admin_beneficiary_router = APIRouter(prefix="/api/admin", tags=["Admin Beneficiaries"])


@admin_beneficiary_router.get("/bank-details")
async def admin_list_beneficiaries(
    status: Optional[str] = Query("Pending"),
    current_user: dict = Depends(get_current_user),
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    return await list_beneficiaries_admin(status_filter=status, db=db)


@admin_beneficiary_router.post(
    "/bank-details/{bankdetail_id}/approve",
    response_model=BeneficiaryResponse,
)
async def admin_approve_beneficiary(
    bankdetail_id: str,
    payload: BeneficiaryApproval,
    current_user: dict = Depends(get_current_user),
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    return await approve_beneficiary(
        bankdetail_id=bankdetail_id,
        approval_status=payload.status,
        remarks=payload.remarks,
        db=db,
    )

