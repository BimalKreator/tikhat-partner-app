# backend/controllers/beneficiary_controller.py

from datetime import datetime, timezone
from fastapi import HTTPException, status
from typing import Any, Dict, Optional, List, Set
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
import os
import uuid
import boto3
from urllib.parse import urlparse
import logging

from models.beneficiary_models import (
    Beneficiary,
    BeneficiaryResponse,
    BeneficiaryDocUrls,
)
from services.notification_service import notification_manager

logger = logging.getLogger(__name__)

async def get_all_admins(db):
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
        logger.exception(f"Error fetching admins: {e}")
        return []

async def notify_admins_beneficiary(user_name: str, btype: str, action: str, db):
    try:
        admins = await get_all_admins(db)
        for admin in admins:
            await notification_manager.notify_user(
                user_id=admin["id"],
                title="Bank Account Update",
                body=f"User {user_name} has {action} their {btype} details.",
                type="bank",
                link="/admin/bank-details"
            )
    except Exception as e:
        logger.exception(f"Error notifying admins for beneficiary: {e}")

from config.config import (
    R2_ACCOUNT_ID,
    R2_ACCESS_KEY_ID,
    R2_SECRET_ACCESS_KEY,
    R2_BUCKET_NAME,
    R2_PUBLIC_URL,
    R2_PRESIGN_EXPIRY
)

# Cloudflare R2 endpoint URL
R2_ENDPOINT_URL = f"https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com" if R2_ACCOUNT_ID else None

def _create_r2_client():
    """Create a boto3 S3 client configured for Cloudflare R2."""
    if not all([R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET_NAME]):
        raise HTTPException(
            status_code=500,
            detail="Cloudflare R2 is not fully configured on server"
        )

    return boto3.client(
        "s3",
        endpoint_url=R2_ENDPOINT_URL,
        aws_access_key_id=R2_ACCESS_KEY_ID,
        aws_secret_access_key=R2_SECRET_ACCESS_KEY,
        region_name="auto",
    )


def make_beneficiary_key(user_id: str, doc_name: str, filename: str) -> str:
    """
    Build R2 key for beneficiary documents.
    """
    ext = filename.split(".")[-1] if "." in filename else "jpg"
    return f"beneficiaries/{user_id}/{doc_name}-{uuid.uuid4().hex}.{ext}"


def generate_beneficiary_presigned_put(
    user_id: str,
    doc_name: str,
    filename: str,
    content_type: str,
) -> Dict:
    """
    Generate presigned PUT URL for beneficiary document upload using R2.
    """
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id is required")

    if not R2_BUCKET_NAME:
        raise HTTPException(
            status_code=500, detail="R2 Storage is not configured on server"
        )

    key = make_beneficiary_key(user_id, doc_name, filename)

    params = {
        "Bucket": R2_BUCKET_NAME,
        "Key": key,
        "ContentType": content_type,
    }
    
    try:
        r2 = _create_r2_client()
        put_url = r2.generate_presigned_url(
            ClientMethod="put_object",
            Params=params,
            ExpiresIn=R2_PRESIGN_EXPIRY,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate presigned URL: {str(e)}",
        )

    public_url = f"{R2_PUBLIC_URL}/{key}" if R2_PUBLIC_URL else f"{R2_ENDPOINT_URL}/{R2_BUCKET_NAME}/{key}"
    
    return {
        "key": key,
        "put_url": put_url,
        "public_url": public_url,
        "content_type": content_type,
    }


def generate_beneficiary_presigned_get_from_url(
    url: str, expires: int = None
) -> Optional[str]:
    """
    Take a stored public_url and generate a temporary signed GET URL using R2.
    """
    if not url:
        return None

    if not R2_BUCKET_NAME:
        raise HTTPException(
            status_code=500, detail="R2 Storage is not configured on server"
        )

    if expires is None:
        expires = R2_PRESIGN_EXPIRY

    try:
        parsed = urlparse(url)
        # Extract key from path
        key = parsed.path.lstrip("/")
        
        # If public URL contains the bucket name in path, strip it
        if key.startswith(f"{R2_BUCKET_NAME}/"):
            key = key[len(R2_BUCKET_NAME) + 1:]

        r2 = _create_r2_client()
        get_url = r2.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": R2_BUCKET_NAME, "Key": key},
            ExpiresIn=expires,
        )
        return get_url
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate presigned GET URL: {str(e)}",
        )


# -------------------------------------------------------------------
# Helpers
# -------------------------------------------------------------------


def _sign_documentation_docs(
    docs: Optional[Dict[str, Any]]
) -> Optional[Dict[str, Any]]:
    """
    Given a documentation dict like:
      {
        "bank_passbook": "https://bucket.s3.region.amazonaws.com/beneficiaries/...",
        "upi_screenshot": "https://..."
      }
    return same shape with presigned GET URLs.
    """
    if not docs:
        return docs

    signed: Dict[str, Any] = {}
    for key, url in docs.items():
        if not url:
            signed[key] = None
            continue

        try:
            signed[key] = generate_beneficiary_presigned_get_from_url(url)
        except HTTPException:
            # propagate structured S3 config errors
            raise
        except Exception as e:
            logger.exception(
                "Failed to presign documentation URL for %s: %s", key, e
            )
            # fail-soft: keep key but no URL
            signed[key] = None

    return signed


def _sanitize_mongo_doc(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Convert a raw Mongo document to a plain dict, removing _id and ensuring
    bankdetailId is filled.
    """
    if not doc:
        return None

    sanitized = dict(doc)

    # Normalize _id -> use as id fallback, then drop
    if "_id" in sanitized:
        _id_val = sanitized["_id"]
        if isinstance(_id_val, ObjectId) and not sanitized.get("id"):
            sanitized["id"] = str(_id_val)
        sanitized.pop("_id", None)

    # Ensure bankdetailId exists
    if not sanitized.get("bankdetailId"):
        if sanitized.get("id"):
            sanitized["bankdetailId"] = str(sanitized["id"])
        else:
            sanitized["bankdetailId"] = str(uuid.uuid4())

    return sanitized


def raise_http_error(
    code: int,
    message: str,
    field: Optional[str] = None,
    extra: Optional[Dict[str, Any]] = None,
):
    payload: Dict[str, Any] = {"message": message}
    if field:
        payload["field"] = field
    if extra:
        payload.update(extra)
    raise HTTPException(status_code=code, detail=payload)


# -------------------------------------------------------------------
# Create / Update (user)
# -------------------------------------------------------------------


async def create_or_update_beneficiary(data: Any, current_user: dict, db):
    """
    Create or update a user's beneficiary (UPI or BANK).
    Structured errors: detail = {"message": "...", "field": "upiId" }
    """
    user_id = current_user.get("id")
    if not user_id:
        raise_http_error(status.HTTP_401_UNAUTHORIZED, "Authentication required.")

    # validate name matches authenticated user's name (case-insensitive)
    provided_name = (getattr(data, "name", "") or "").strip()
    user_name = (current_user.get("name", "") or "").strip()
    if provided_name.lower() != user_name.lower():
        raise_http_error(
            status.HTTP_403_FORBIDDEN,
            "Provided beneficiary name must match your account name.",
            field="name",
        )

    now = datetime.now(timezone.utc)

    btype = getattr(data, "type", None)
    if btype not in ("UPI", "BANK"):
        raise_http_error(
            status.HTTP_400_BAD_REQUEST, "Invalid beneficiary type.", field="type"
        )

    query = {"userId": user_id, "type": btype}

    documentation = getattr(data, "documentation", None)

    # -----------------------------
    # UPI beneficiary
    # -----------------------------
    if btype == "UPI":
        normalized_upi = (getattr(data, "upiId", "") or "").strip().lower()
        if not normalized_upi:
            raise_http_error(
                status.HTTP_400_BAD_REQUEST, "UPI ID is required.", field="upiId"
            )

        # Check for existing conflict across collection
        conflict = await db.beneficiaries.find_one({"upiId": normalized_upi})
        if conflict:
            owner_id = conflict.get("userId")
            # If someone else owns this UPI -> conflict
            if owner_id != user_id:
                raise_http_error(
                    status.HTTP_409_CONFLICT,
                    "This UPI ID is already used by another account.",
                    field="upiId",
                )
            # If same user but different beneficiary type or record -> conflict
            if conflict.get("type") != "UPI":
                raise_http_error(
                    status.HTTP_409_CONFLICT,
                    "This UPI ID is already used with another beneficiary.",
                    field="upiId",
                )

        existing = await db.beneficiaries.find_one(query)

        try:
            # ----- UPDATE path -----
            if existing:
                # If changing UPI ensure no other doc has it
                if (existing.get("upiId") or "").strip().lower() != normalized_upi:
                    other = await db.beneficiaries.find_one(
                        {
                            "upiId": normalized_upi,
                            "_id": {"$ne": existing.get("_id")},
                        }
                    )
                    if other:
                        raise_http_error(
                            status.HTTP_409_CONFLICT,
                            "This UPI ID is already used.",
                            field="upiId",
                        )

                update_fields: Dict[str, Any] = {
                    "name": data.name,
                    "upiId": normalized_upi,
                    "updatedAt": now,
                    # any edit -> send back to pending
                    "status": "Pending",
                    "verified": False,
                    "remarks": None,
                }

                if documentation is not None:
                    if isinstance(documentation, BeneficiaryDocUrls):
                        # mode="json" converts HttpUrl -> str
                        update_fields["documentation"] = documentation.model_dump(
                            mode="json"
                        )
                    elif isinstance(documentation, dict):
                        # ensure nested values are plain str
                        update_fields["documentation"] = {
                            k: (str(v) if v is not None else None)
                            for k, v in documentation.items()
                        }
                    else:
                        # last fallback – try to coerce
                        d = dict(documentation)
                        update_fields["documentation"] = {
                            k: (str(v) if v is not None else None)
                            for k, v in d.items()
                        }

                await db.beneficiaries.update_one(query, {"$set": update_fields})
                updated_raw = await db.beneficiaries.find_one(query)
                updated = _sanitize_mongo_doc(updated_raw)
                
                # Notify Admins
                await notify_admins_beneficiary(user_name, "UPI", "updated", db)
                # Notify User
                await notification_manager.notify_user(
                    user_id=user_id,
                    title="UPI Updated",
                    body="Your UPI has been updated and is pending review.",
                    type="bank_status",
                    link="/profile"
                )
                
                return BeneficiaryResponse(**updated)

            # ----- CREATE path -----
            beneficiary = Beneficiary(
                userId=user_id,
                type="UPI",
                name=data.name,
                upiId=normalized_upi,
                documentation=documentation,
                status="Pending",
                verified=False,
                createdAt=now,
                updatedAt=now,
            )
            # CRITICAL: dump in JSON mode so HttpUrl becomes str
            insert_doc = beneficiary.model_dump(mode="json")
            try:
                await db.beneficiaries.insert_one(insert_doc)
            except DuplicateKeyError:
                raise_http_error(
                    status.HTTP_409_CONFLICT,
                    "This UPI ID is already used.",
                    field="upiId",
                )

            created_raw = await db.beneficiaries.find_one(
                {"bankdetailId": insert_doc["bankdetailId"]}
            )
            created = _sanitize_mongo_doc(created_raw)
            
            # Notify Admins
            await notify_admins_beneficiary(user_name, "UPI", "added", db)
            # Notify User
            await notification_manager.notify_user(
                user_id=user_id,
                title="UPI Added",
                body="Your UPI has been submitted and is pending review.",
                type="bank_status",
                link="/profile"
            )
            
            try:
                return BeneficiaryResponse(**created)
            except Exception:
                # Fallback if sanitize failed for some reason
                return BeneficiaryResponse(**insert_doc)

        except HTTPException:
            raise
        except Exception as e:
            logger.exception("create_or_update_beneficiary (UPI) failed")
            raise_http_error(
                status.HTTP_500_INTERNAL_SERVER_ERROR,
                "Internal server error.",
                extra={"error": str(e)},
            )

    # -----------------------------
    # BANK beneficiary
    # -----------------------------
    acct = (getattr(data, "accountNumber", "") or "").strip()
    ifsc = (getattr(data, "ifsc", "") or "").strip().upper()
    if not acct or not ifsc:
        raise_http_error(
            status.HTTP_400_BAD_REQUEST,
            "Account number and IFSC are required.",
            field="accountNumber",
        )

    normalized_acct = acct.replace(" ", "")

    conflict = await db.beneficiaries.find_one({"accountNumber": normalized_acct})
    if conflict:
        owner_id = conflict.get("userId")
        if owner_id != user_id:
            raise_http_error(
                status.HTTP_409_CONFLICT,
                "This account number is already used by another account.",
                field="accountNumber",
            )
        if conflict.get("type") != "BANK":
            raise_http_error(
                status.HTTP_409_CONFLICT,
                "This account number is already used with another beneficiary.",
                field="accountNumber",
            )

    existing = await db.beneficiaries.find_one(query)

    try:
        # ----- UPDATE path -----
        if existing:
            if (existing.get("accountNumber") or "").strip() != normalized_acct:
                other = await db.beneficiaries.find_one(
                    {
                        "accountNumber": normalized_acct,
                        "_id": {"$ne": existing.get("_id")},
                    }
                )
                if other:
                    raise_http_error(
                        status.HTTP_409_CONFLICT,
                        "This account number is already used.",
                        field="accountNumber",
                    )

            update_fields: Dict[str, Any] = {
                "name": data.name,
                "accountNumber": normalized_acct,
                "ifsc": ifsc,
                "bankName": getattr(data, "bankName", None),
                "branchName": getattr(data, "branchName", None),
                "updatedAt": now,
                # any edit -> send back to pending
                "status": "Pending",
                "verified": False,
                "remarks": None,
            }

            if documentation is not None:
                if isinstance(documentation, BeneficiaryDocUrls):
                    update_fields["documentation"] = documentation.model_dump(
                        mode="json"
                    )
                elif isinstance(documentation, dict):
                    update_fields["documentation"] = {
                        k: (str(v) if v is not None else None)
                        for k, v in documentation.items()
                    }
                else:
                    d = dict(documentation)
                    update_fields["documentation"] = {
                        k: (str(v) if v is not None else None)
                        for k, v in d.items()
                    }

            await db.beneficiaries.update_one(query, {"$set": update_fields})
            updated_raw = await db.beneficiaries.find_one(query)
            updated = _sanitize_mongo_doc(updated_raw)
            
            # Notify Admins
            await notify_admins_beneficiary(user_name, "Bank", "updated", db)
            # Notify User
            await notification_manager.notify_user(
                user_id=user_id,
                title="Bank Account Updated",
                body="Your Bank Account has been updated and is pending review.",
                type="bank_status",
                link="/profile"
            )
            
            return BeneficiaryResponse(**updated)

        # ----- CREATE path -----
        beneficiary = Beneficiary(
            userId=user_id,
            type="BANK",
            name=data.name,
            accountNumber=normalized_acct,
            ifsc=ifsc,
            bankName=getattr(data, "bankName", None),
            branchName=getattr(data, "branchName", None),
            documentation=documentation,
            status="Pending",
            verified=False,
            createdAt=now,
            updatedAt=now,
        )
        # CRITICAL: JSON mode so HttpUrl -> str
        insert_doc = beneficiary.model_dump(mode="json")
        try:
            await db.beneficiaries.insert_one(insert_doc)
        except DuplicateKeyError:
            raise_http_error(
                status.HTTP_409_CONFLICT,
                "This account number is already used.",
                field="accountNumber",
            )

        created_raw = await db.beneficiaries.find_one(
            {"bankdetailId": insert_doc["bankdetailId"]}
        )
        created = _sanitize_mongo_doc(created_raw)
        
        # Notify Admins
        await notify_admins_beneficiary(user_name, "Bank", "added", db)
        # Notify User
        await notification_manager.notify_user(
            user_id=user_id,
            title="Bank Account Added",
            body="Your Bank Account has been submitted and is pending review.",
            type="bank_status",
            link="/profile"
        )
        
        try:
            return BeneficiaryResponse(**created)
        except Exception:
            return BeneficiaryResponse(**insert_doc)

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("create_or_update_beneficiary (BANK) failed")
        raise_http_error(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Internal server error.",
            extra={"error": str(e)},
        )


# -------------------------------------------------------------------
# User GET – list own beneficiaries (mobile profile)
# -------------------------------------------------------------------


async def get_bank_details(
    current_user: Dict[str, Any],
    db,
) -> List[Dict[str, Any]]:
    """
    Return all beneficiary documents for the current user as a list (may be empty).
    Used by mobile Profile: GET /bank-details (no status filter).
    """
    user_id = current_user["id"]

    cursor = db.beneficiaries.find({"userId": user_id}).sort("createdAt", -1)
    raw_list = await cursor.to_list(length=None)

    results: List[Dict[str, Any]] = []
    for raw in raw_list:
        sanitized = _sanitize_mongo_doc(raw)
        if not sanitized:
            continue

        documentation = sanitized.get("documentation") or {}
        signed_docs = _sign_documentation_docs(documentation)

        results.append(
            {
                "bankdetailId": sanitized.get("bankdetailId"),
                "id": sanitized.get("id"),
                "type": sanitized.get("type"),
                "name": sanitized.get("name"),
                "accountNumber": sanitized.get("accountNumber"),
                "ifsc": sanitized.get("ifsc"),
                "bankName": sanitized.get("bankName"),
                "branchName": sanitized.get("branchName"),
                "upiId": sanitized.get("upiId"),
                # IMPORTANT: signed URLs, not raw S3 URLs
                "documentation": signed_docs,
                "status": sanitized.get("status", "Pending"),
                "remarks": sanitized.get("remarks"),
                "verified": bool(sanitized.get("verified", False)),
                "createdAt": sanitized.get("createdAt"),
                "updatedAt": sanitized.get("updatedAt"),
            }
        )

    return results


# -------------------------------------------------------------------
# Admin list – queue & history for AdminBankAccount.js
# -------------------------------------------------------------------


async def list_beneficiaries_admin(
    status_filter: Optional[str],
    db,
) -> List[Dict[str, Any]]:
    """
    Admin listing with user info.

    - status_filter: "Pending", "Approved", "Rejected" or None (no filter)
    """
    query: Dict[str, Any] = {}
    if status_filter:
        query["status"] = status_filter

    cursor = db.beneficiaries.find(query).sort("createdAt", -1)
    raw_list = await cursor.to_list(length=None)

    if not raw_list:
        return []

    # collect userIds and fetch user info
    user_ids: Set[str] = set()
    for raw in raw_list:
        uid = raw.get("userId")
        if uid:
            user_ids.add(uid)

    user_map: Dict[str, Dict[str, Any]] = {}
    if user_ids:
        users_cursor = db.users.find({"id": {"$in": list(user_ids)}})
        users = await users_cursor.to_list(length=None)
        for u in users:
            user_map[u["id"]] = u

    results: List[Dict[str, Any]] = []
    for raw in raw_list:
        sanitized = _sanitize_mongo_doc(raw)
        if not sanitized:
            continue

        uid = sanitized.get("userId")
        user = user_map.get(uid, {})

        documentation = sanitized.get("documentation") or {}
        signed_docs = _sign_documentation_docs(documentation)

        results.append(
            {
                "bankdetailId": sanitized.get("bankdetailId"),
                "id": sanitized.get("id"),
                "userId": uid,
                "userName": user.get("name"),
                "userEmail": user.get("email"),
                "userPhone": user.get("phone"),
                "taiId": user.get("taiId"),  # may be None if not yet added
                "type": sanitized.get("type"),
                "name": sanitized.get("name"),
                "accountNumber": sanitized.get("accountNumber"),
                "ifsc": sanitized.get("ifsc"),
                "bankName": sanitized.get("bankName"),
                "branchName": sanitized.get("branchName"),
                "upiId": sanitized.get("upiId"),
                # IMPORTANT: signed URLs
                "documentation": signed_docs,
                "status": sanitized.get("status", "Pending"),
                "remarks": sanitized.get("remarks"),
                "verified": bool(sanitized.get("verified", False)),
                "createdAt": sanitized.get("createdAt"),
                "updatedAt": sanitized.get("updatedAt"),
            }
        )

    return results


# -------------------------------------------------------------------
# Admin approve / reject
# -------------------------------------------------------------------


async def approve_beneficiary(
    bankdetail_id: str,
    approval_status: str,
    remarks: Optional[str],
    db,
) -> BeneficiaryResponse:
    """
    Admin: approve or reject a beneficiary by bankdetailId.
    """
    if approval_status not in ("Approved", "Rejected"):
        raise_http_error(
            status.HTTP_400_BAD_REQUEST,
            "Invalid status. Must be Approved or Rejected.",
            field="status",
        )

    raw = await db.beneficiaries.find_one({"bankdetailId": bankdetail_id})
    if not raw:
        raise_http_error(
            status.HTTP_404_NOT_FOUND,
            "Beneficiary not found.",
        )

    now = datetime.now(timezone.utc)
    verified = approval_status == "Approved"

    await db.beneficiaries.update_one(
        {"bankdetailId": bankdetail_id},
        {
            "$set": {
                "status": approval_status,
                "remarks": remarks,
                "verified": verified,
                "updatedAt": now,
            }
        },
    )

    updated_raw = await db.beneficiaries.find_one({"bankdetailId": bankdetail_id})
    updated = _sanitize_mongo_doc(updated_raw)
    
    # Notify User
    btype = updated.get("type", "Bank/UPI")
    body_msg = f"Your {btype} account has been {approval_status.lower()}."
    if remarks:
        body_msg += f" Remarks: {remarks}"
        
    await notification_manager.notify_user(
        user_id=raw.get("userId"),
        title=f"Bank Account {approval_status}",
        body=body_msg,
        type="bank_status",
        link="/profile"
    )
    
    return BeneficiaryResponse(**updated)











#---------------------------------