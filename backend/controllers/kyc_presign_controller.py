import os
import uuid
from typing import Dict, Optional
from fastapi import HTTPException
import boto3
from urllib.parse import urlparse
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

# Public URL prefix for R2 bucket
S3_PUBLIC_PREFIX = R2_PUBLIC_URL  # Keep variable name for backward compatibility


def _create_r2_client():
    """
    Create a boto3 S3 client configured for Cloudflare R2.
    R2 is S3-compatible, so we use boto3's S3 client with custom endpoint.
    """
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
        region_name="auto",  # R2 uses 'auto' as region
    )


def make_key(user_id: str, doc_name: str, filename: str) -> str:
    """
    Generate a unique S3 key for the uploaded file.
    Format: kyc/{user_id}/{doc_name}-{uuid}.{ext}
    """
    ext = filename.split(".")[-1] if "." in filename else "jpg"
    return f"kyc/{user_id}/{doc_name}-{uuid.uuid4().hex}.{ext}"


def generate_presigned_put(user_id: str, doc_name: str, filename: str) -> Dict:
    """
    Generate a presigned PUT URL for uploading a file to Cloudflare R2.
    
    Args:
        user_id: The user's ID
        doc_name: Document type (e.g., 'aadhaar_front', 'pan_card')
        filename: Original filename
    
    Returns:
        Dict with 'key', 'put_url', 'public_url', and 'content_type'
    """
    if not user_id:
        raise HTTPException(400, "user_id required")
    
    if not R2_BUCKET_NAME:
        raise HTTPException(500, "R2 Storage not configured")

    key = make_key(user_id, doc_name, filename)
    
    # Determine content type from filename (case-insensitive)
    ext = filename.lower().split(".")[-1] if "." in filename else "jpg"
    content_type_map = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "gif": "image/gif",
        "webp": "image/webp",
        "pdf": "application/pdf"
    }
    content_type = content_type_map.get(ext, "image/jpeg")

    try:
        r2_client = _create_r2_client()
        # Sign the URL with the determined Content-Type
        put_url = r2_client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": R2_BUCKET_NAME,
                "Key": key,
                "ContentType": content_type,
            },
            ExpiresIn=R2_PRESIGN_EXPIRY,
        )
    except Exception as e:
        print(f"❌ Error generating presigned PUT URL: {str(e)}")
        raise HTTPException(500, f"Failed to generate upload URL: {str(e)}")

    # Construct public URL
    public_url = f"{R2_PUBLIC_URL}/{key}" if R2_PUBLIC_URL else f"{R2_ENDPOINT_URL}/{R2_BUCKET_NAME}/{key}"

    return {
        "key": key,
        "put_url": put_url,
        "public_url": public_url,
        "content_type": content_type,  # Return this so frontend can use the EXACT same value
    }


def generate_presigned_get_from_url(url: str, expires: int = None) -> Optional[str]:
    """
    Take a stored public_url and generate a temporary signed GET URL.
    
    Args:
        url: The stored public URL (e.g., from R2_PUBLIC_URL/kyc/...)
        expires: Expiration time in seconds (default: R2_PRESIGN_EXPIRY)
    
    Returns:
        Presigned GET URL or None if url is empty
    """
    if not url:
        return None

    if not R2_BUCKET_NAME:
        raise HTTPException(status_code=500, detail="R2 Storage is not configured on server")

    if expires is None:
        expires = R2_PRESIGN_EXPIRY

    try:
        # Parse the URL to extract the key
        parsed = urlparse(url)
        # Remove leading slash and bucket name if present
        key = parsed.path.lstrip("/")
        
        # If the path includes the bucket name, remove it
        if key.startswith(f"{R2_BUCKET_NAME}/"):
            key = key[len(R2_BUCKET_NAME) + 1:]

        r2_client = _create_r2_client()
        get_url = r2_client.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": R2_BUCKET_NAME, "Key": key},
            ExpiresIn=expires,
        )
        return get_url
    except Exception as e:
        print(f"❌ Error generating presigned GET URL: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate presigned GET URL: {str(e)}"
        )
