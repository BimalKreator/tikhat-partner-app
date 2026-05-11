import re
from datetime import datetime, timezone
from fastapi import HTTPException, status
from config.config import db
from models.kyc_models import KYC, KYCSubmit, KYCApproval
from .kyc_presign_controller import S3_PUBLIC_PREFIX, generate_presigned_get_from_url
import traceback
import uuid
from typing import  Any, List
from services.notification_service import notification_manager

async def get_all_admins():
    """Get all admin users from database"""
    try:
        admins = await db.users.find(
            {"role": "admin"},
            {"id": 1, "_id": 1, "name": 1, "email": 1}
        ).to_list(length=None)
        
        for admin in admins:
            admin["id"] = admin.get("id") or str(admin.get("_id"))
            
        return admins
    except Exception as e:
        print(f"Error fetching admins: {e}")
        return []


# async def submit_kyc_controller(kyc_data: KYCSubmit, current_user: dict):
#     """Handles user KYC submission with validation and DB update."""
#     aadhaar_pattern = r"^\d{12}$"
#     pan_pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$"

#     # Aadhaar validation
#     if not re.match(aadhaar_pattern, kyc_data.aadhaarNumber):
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Invalid Aadhaar Number. It must be exactly 12 digits."
#         )

#     # PAN validation
#     if not re.match(pan_pattern, kyc_data.panNumber.upper()):
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Invalid PAN format (ABCDE1234F)."
#         )

#     # ✅ Check if Aadhaar or PAN already exists for another user
#     duplicate_kyc = await db.kyc.find_one({
#         "$or": [
#             {"aadhaarNumber": kyc_data.aadhaarNumber},
#             {"panNumber": kyc_data.panNumber.upper()}
#         ],
#         "userId": {"$ne": current_user["id"]}  # exclude same user
#     })

#     if duplicate_kyc:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Aadhaar or PAN is already registered with another user."
#         )

#     # ✅ Check if current user already submitted (for resubmission)
#     existing_kyc = await db.kyc.find_one({"userId": current_user["id"]})
#     now = datetime.now(timezone.utc)

#     # Create or update KYC entry
#     kyc_entry = KYC(
#         userId=current_user["id"],
#         aadhaarNumber=kyc_data.aadhaarNumber,
#         panNumber=kyc_data.panNumber.upper(),
#         status="Pending",
#         createdAt=existing_kyc["createdAt"] if existing_kyc else now,
#         updatedAt=now
#     )

#     # Update or insert
#     if existing_kyc:
#         await db.kyc.update_one(
#             {"userId": current_user["id"]},
#             {"$set": kyc_entry.dict()}
#         )
#         msg = "KYC updated successfully"
#     else:
#         await db.kyc.insert_one(kyc_entry.dict())
#         msg = "KYC submitted successfully"

#     # ✅ Update user's KYC status
#     await db.users.update_one(
#         {"id": current_user["id"]},
#         {"$set": {"kycStatus": "Pending"}}
#     )

#     return {"message": msg, "status": "Pending"}


async def get_kyc_status_controller(current_user: dict):
    """Return masked KYC details for user dashboard."""
    kyc = await db.kyc.find_one({"userId": current_user["id"]})
    if not kyc:
        return {
            "status": "Not Started",
            "remarks": None,
            "aadhaarMasked": None,
            "panMasked": None,
            "updatedAt": None,
        }

    aadhaar = kyc.get("aadhaarNumber")
    aadhaar_masked = f"XXXX-XXXX-{aadhaar[-4:]}" if aadhaar else None

    pan = kyc.get("panNumber")
    pan_masked = f"{pan[:3]}XXXX{pan[-1]}" if pan else None

    return {
        "status": kyc.get("status", "Pending"),
        "remarks": kyc.get("remarks"),
        "aadhaarMasked": aadhaar_masked,
        "panMasked": pan_masked,
        "updatedAt": kyc.get("updatedAt", datetime.now(timezone.utc)),
    }

async def approve_kyc(
    kyc_id: str,
    approval_data: KYCApproval,
    current_admin: dict,
):
    """Approve or reject KYC by admin."""
    kyc = await db.kyc.find_one({"id": kyc_id})
    if not kyc:
        raise HTTPException(404, "KYC not found")

    now = datetime.now(timezone.utc)

    # Update KYC document
    await db.kyc.update_one(
        {"id": kyc_id},
        {"$set": {
            "status": approval_data.status,
            "remarks": approval_data.remarks,
            "updatedAt": now
        }},
    )

    # Reflect status in user collection
    await db.users.update_one(
        {"id": kyc["userId"]},
        {"$set": {"kycStatus": approval_data.status}},
    )

    # Notify user
    body_msg = f"Your KYC has been {approval_data.status.lower()}."
    if approval_data.remarks:
        body_msg += f" Remarks: {approval_data.remarks}"
        
    await notification_manager.notify_user(
        user_id=kyc["userId"],
        title=f"KYC {approval_data.status}",
        body=body_msg,
        type="kyc_status",
        link="/kyc"
    )

    return {"message": f"KYC {approval_data.status.lower()} successfully"}


# async def submit_kyc_controller(kyc_data: KYCSubmit, current_user: dict):
#     """Handles user KYC submission with validation and DB update."""
#     aadhaar_pattern = r"^\d{12}$"
#     pan_pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$"

#     # Aadhaar validation
#     if not re.match(aadhaar_pattern, kyc_data.aadhaarNumber):
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Invalid Aadhaar Number. It must be exactly 12 digits."
#         )

#     # PAN validation
#     pan_up = kyc_data.panNumber.upper()
#     if not re.match(pan_pattern, pan_up):
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Invalid PAN format (ABCDE1234F)."
#         )

#     # Check duplicates (exclude current user)
#     duplicate_kyc = await db.kyc.find_one({
#         "$or": [
#             {"aadhaarNumber": kyc_data.aadhaarNumber},
#             {"panNumber": pan_up}
#         ],
#         "userId": {"$ne": current_user["id"]}
#     })
#     if duplicate_kyc:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Aadhaar or PAN is already registered with another user."
#         )

#     # Validate documents payload existence (pydantic enforces, double-check)
#     docs = kyc_data.documents
#     # Map expected keys -> fields in db
#     try:
#         aadhaar_front = docs.aadhaar_front
#         aadhaar_back = docs.aadhaar_back
#         pan_card = docs.pan_card
#         selfie = docs.selfie
#     except Exception:
#         raise HTTPException(status.HTTP_400_BAD_REQUEST, "documents object must contain aadhaar_front, aadhaar_back, pan_card, selfie")

#     # Optional safety: ensure URLs are from your S3 bucket (prevent external links)
#     if S3_PUBLIC_PREFIX:
#         for name, url in [
#             ("aadhaar_front", aadhaar_front),
#             ("aadhaar_back", aadhaar_back),
#             ("pan_card", pan_card),
#             ("selfie", selfie),
#         ]:
#             if not isinstance(url, str) or not url.startswith(S3_PUBLIC_PREFIX):
#                 raise HTTPException(
#                     status_code=status.HTTP_400_BAD_REQUEST,
#                     detail=f"Invalid or unauthorized URL provided for {name}."
#                 )

#     # Existing KYC (for update)
#     existing_kyc = await db.kyc.find_one({"userId": current_user["id"]})
#     now = datetime.now(timezone.utc)

#     # Build KYC entry to persist
#     kyc_entry = KYC(
#         userId=current_user["id"],
#         aadhaarNumber=kyc_data.aadhaarNumber,
#         panNumber=pan_up,
#         status="Pending",
#         documents=[aadhaar_front, aadhaar_back, pan_card],
#         selfieUrl=selfie,
#         createdAt=existing_kyc["createdAt"] if existing_kyc and existing_kyc.get("createdAt") else now,
#         updatedAt=now
#     )

#     # Insert or update
#     if existing_kyc:
#         await db.kyc.update_one(
#             {"userId": current_user["id"]},
#             {"$set": kyc_entry.dict()}
#         )
#         msg = "KYC updated successfully"
#     else:
#         await db.kyc.insert_one(kyc_entry.dict())
#         msg = "KYC submitted successfully"

#     # Update user's kycStatus
#     await db.users.update_one(
#         {"id": current_user["id"]},
#         {"$set": {"kycStatus": "Pending"}}
#     )

#     return {"message": msg, "status": "Pending"}

async def submit_kyc_controller(kyc_data: KYCSubmit, current_user: dict):
    """
    Handles user KYC submission with validation and DB update.
    Stores documents as a dict map and ensures an 'id' on the KYC doc.
    """
    # --- debug prints: incoming payload & user ---
    try:
        payload_dump = kyc_data.model_dump() if hasattr(kyc_data, "model_dump") else kyc_data.dict()
    except Exception:
        payload_dump = str(kyc_data)
    print("DEBUG: submit_kyc_controller called")
    print("DEBUG: current_user:", current_user)
    print("DEBUG: incoming kyc_data:", payload_dump)
    # --- end debug prints ---
    aadhaar_pattern = r"^\d{12}$"
    pan_pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]$"

    # Basic validation (should already be enforced by Pydantic)
    if not re.match(aadhaar_pattern, kyc_data.aadhaarNumber):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid Aadhaar Number. It must be exactly 12 digits.")
    pan_up = kyc_data.panNumber.upper()
    if not re.match(pan_pattern, pan_up):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid PAN format (ABCDE1234F).")

    # Duplicate check (exclude current user)
    duplicate_kyc = await db.kyc.find_one({
        "$or": [
            {"aadhaarNumber": kyc_data.aadhaarNumber},
            {"panNumber": pan_up}
        ],
        "userId": {"$ne": current_user["id"]}
    })
    if duplicate_kyc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Aadhaar or PAN is already registered with another user.")

    # Extract URLs from pydantic object
    docs = kyc_data.documents
    aadhaar_front = str(docs.aadhaar_front)
    aadhaar_back = str(docs.aadhaar_back)
    pan_card = str(docs.pan_card)
    selfie = str(docs.selfie)

    # Optional: ensure urls start with your S3 prefix if S3_PUBLIC_PREFIX set
    if S3_PUBLIC_PREFIX:
        checks = [
            ("aadhaar_front", aadhaar_front),
            ("aadhaar_back", aadhaar_back),
            ("pan_card", pan_card),
            ("selfie", selfie),
        ]
        for name, url in checks:
            if not isinstance(url, str) or not url.startswith(S3_PUBLIC_PREFIX):
                raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid or unauthorized URL for {name}")

    now = datetime.now(timezone.utc)
    new_id = str(uuid.uuid4())

    # Build document map (clear, keyed)
    documents_map = {
        "aadhaar_front": aadhaar_front,
        "aadhaar_back": aadhaar_back,
        "pan_card": pan_card,
        "selfie": selfie
    }

    # Upsert: setOnInsert for id & createdAt, set for everything else
    try:
        res = await db.kyc.update_one(
            {"userId": current_user["id"]},
            {
                "$set": {
                    "aadhaarNumber": kyc_data.aadhaarNumber,
                    "panNumber": pan_up,
                    "status": "Pending",
                    "documents": documents_map,
                    "updatedAt": now,
                },
                "$setOnInsert": {
                    "userId": current_user["id"],
                    "id": new_id,
                    "createdAt": now,
                }
            },
            upsert=True
        )
        # fetch the saved doc
        kyc_doc = await db.kyc.find_one({"userId": current_user["id"]})
        if not kyc_doc:
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Failed to read back KYC document after upsert")

        # Update user's kycStatus in users collection
        await db.users.update_one({"id": current_user["id"]}, {"$set": {"kycStatus": "Pending"}})

        # Notify Admins
        admins = await get_all_admins()
        user_name = current_user.get("name", "User")
        for admin in admins:
            await notification_manager.notify_user(
                user_id=admin["id"],
                title="New KYC Submission",
                body=f"User {user_name} has submitted KYC for review.",
                type="kyc",
                link="/admin/kyc"
            )

        return {"message": "KYC submitted/updated successfully", "kycId": kyc_doc.get("id"), "status": "Pending"}
    except Exception as e:
        print("ERROR: DB operation failed:", e)
        traceback.print_exc()
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, f"DB error: {str(e)}")
    
def _normalize_admin_status(status: str) -> str | None:
    """
    Normalize status string or return None for 'all'.
    Allowed: Pending, Approved, Rejected, All
    """
    if not status:
        return "Pending"

    s = status.strip().lower()
    if s in ("all", "any"):
        return None
    if s in ("pending", "approved", "rejected"):
        return s.capitalize()

    raise HTTPException(
        status_code=400,
        detail="Invalid status. Use Pending, Approved, Rejected or All.",
    )


async def admin_list_kyc_with_docs(status: str) -> List[dict[str, Any]]:
    """
    SINGLE admin controller:
    - filter by status (Pending / Approved / Rejected / All)
    - join with users collection to get name/email/phone
    - return documents with presigned GET URLs.
    """
    norm_status = _normalize_admin_status(status)
    query: dict[str, Any] = {}
    if norm_status:
        query["status"] = norm_status

    # get kyc docs
    docs = await db.kyc.find(query).sort("updatedAt", -1).to_list(length=500)

    if not docs:
        return []

    # collect userIds
    user_ids = [d.get("userId") for d in docs if d.get("userId")]
    unique_user_ids = list({uid for uid in user_ids if uid})

    # fetch users in one shot
    users = await db.users.find(
        {"id": {"$in": unique_user_ids}},
        {"id": 1, "name": 1, "fullName": 1, "email": 1, "phone": 1},
    ).to_list(length=len(unique_user_ids))

    user_map: dict[str, dict[str, Any]] = {u["id"]: u for u in users}

    result: List[dict[str, Any]] = []

    for doc in docs:
        raw_docs = doc.get("documents", {}) or {}

        signed_docs = {
            "aadhaar_front": generate_presigned_get_from_url(raw_docs.get("aadhaar_front")),
            "aadhaar_back": generate_presigned_get_from_url(raw_docs.get("aadhaar_back")),
            "pan_card": generate_presigned_get_from_url(raw_docs.get("pan_card")),
            "selfie": generate_presigned_get_from_url(raw_docs.get("selfie")),
        }

        user = user_map.get(doc.get("userId"), {})  # might be {}

        result.append(
            {
                "id": doc.get("id"),
                "userId": doc.get("userId"),
                # pick fullName > name > None
                "userName": user.get("fullName") or user.get("name"),
                "userEmail": user.get("email"),
                "userPhone": user.get("phone"),
                "aadhaarNumber": doc.get("aadhaarNumber"),
                "panNumber": doc.get("panNumber"),
                "status": doc.get("status"),
                "remarks": doc.get("remarks"),
                "createdAt": doc.get("createdAt"),
                "updatedAt": doc.get("updatedAt"),
                "documents": signed_docs,
            }
        )

    return result


