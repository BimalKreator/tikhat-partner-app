from fastapi import APIRouter, Depends
from controllers.kyc_controller import submit_kyc_controller, get_kyc_status_controller, approve_kyc, admin_list_kyc_with_docs
from models.kyc_models import KYCSubmit, KYCApproval, PresignRequest
from controllers.kyc_presign_controller import generate_presigned_put
from fastapi import HTTPException
from utils.utils import get_current_user, get_current_admin

kyc_router = APIRouter(prefix="/api/kyc", tags=["KYC"])
admin_kyc_approve_router = APIRouter(prefix="/api/admin/kyc", tags=["Admin KYC"])

@kyc_router.post("/submit")
async def submit_kyc(
    kyc_data: KYCSubmit,
    current_user: dict = Depends(get_current_user)
):
    """Submit KYC documents with Aadhaar & PAN validation."""
    return await submit_kyc_controller(kyc_data, current_user)

@kyc_router.get("/status")
async def get_kyc_status(current_user: dict = Depends(get_current_user)):
    return await get_kyc_status_controller(current_user)

@admin_kyc_approve_router.post("/{kyc_id}/approve")
async def approve_kyc_route(
    kyc_id: str,
    approval_data: KYCApproval,
    current_admin: dict = Depends(get_current_admin)
):
    return await approve_kyc(kyc_id, approval_data, current_admin)


@kyc_router.post("/presign")
async def presign_files(
    payload: PresignRequest,
    current_user: dict = Depends(get_current_user),
):
    if len(payload.files) != 4:
        raise HTTPException(400, "Exactly 4 files required")

    allowed = {"aadhaar_front", "aadhaar_back", "pan_card", "selfie"}
    uploads = []

    for f in payload.files:
        if f.name not in allowed:
            raise HTTPException(400, f"Invalid file {f.name}")

        uploads.append(
            generate_presigned_put(
                current_user["id"],
                f.name,
                f.filename,
            )
        )

    return {"uploads": uploads}



# ---------- ADMIN KYC (LIST + IMAGES) ----------

# SINGLE controller for getting KYC list + image URLs
@admin_kyc_approve_router.get("")
async def list_kyc_with_images(
    status: str = "Pending",
    current_admin: dict = Depends(get_current_admin),
):
    """
    Get KYC list with documents (presigned GET URLs).
    status: Pending | Approved | Rejected | All
    """
    return await admin_list_kyc_with_docs(status)


# Note: Ensure that the frontend uploads all 4 required documents in one request.