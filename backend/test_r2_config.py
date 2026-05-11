"""
Test script to verify Cloudflare R2 configuration and connectivity
Run this from the backend directory: python test_r2_config.py
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from config.config import (
    R2_ACCOUNT_ID,
    R2_ACCESS_KEY_ID,
    R2_SECRET_ACCESS_KEY,
    R2_BUCKET_NAME,
    R2_PUBLIC_URL,
    R2_PRESIGN_EXPIRY
)
from controllers.kyc_presign_controller import _create_r2_client, generate_presigned_put

def test_r2_configuration():
    """Test R2 configuration variables"""
    print("=" * 60)
    print("CLOUDFLARE R2 CONFIGURATION TEST")
    print("=" * 60)
    
    print("\n1. Checking Configuration Variables:")
    print(f"   R2_ACCOUNT_ID: {'[OK] Set' if R2_ACCOUNT_ID else '[MISSING]'}")
    print(f"   R2_ACCESS_KEY_ID: {'[OK] Set' if R2_ACCESS_KEY_ID else '[MISSING]'}")
    print(f"   R2_SECRET_ACCESS_KEY: {'[OK] Set' if R2_SECRET_ACCESS_KEY else '[MISSING]'}")
    print(f"   R2_BUCKET_NAME: {R2_BUCKET_NAME if R2_BUCKET_NAME else '[MISSING]'}")
    print(f"   R2_PUBLIC_URL: {R2_PUBLIC_URL if R2_PUBLIC_URL else '[MISSING]'}")
    print(f"   R2_PRESIGN_EXPIRY: {R2_PRESIGN_EXPIRY} seconds")
    
    if not all([R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET_NAME]):
        print("\n[FAILED] Some configuration variables are missing!")
        return False
    
    print("\n2. Testing R2 Client Creation:")
    try:
        client = _create_r2_client()
        print("   [OK] R2 client created successfully")
    except Exception as e:
        print(f"   [FAILED] Failed to create R2 client: {e}")
        return False
    
    print("\n3. Testing Bucket Access:")
    try:
        # Try to list objects in the bucket (just to verify access)
        response = client.list_objects_v2(Bucket=R2_BUCKET_NAME, MaxKeys=1)
        print(f"   [OK] Successfully accessed bucket: {R2_BUCKET_NAME}")
        print(f"   [OK] Bucket contains {response.get('KeyCount', 0)} objects (showing max 1)")
    except Exception as e:
        print(f"   [FAILED] Failed to access bucket: {e}")
        return False
    
    print("\n4. Testing Presigned URL Generation:")
    try:
        test_result = generate_presigned_put(
            user_id="test_user_123",
            doc_name="test_document",
            filename="test.jpg"
        )
        print("   [OK] Presigned PUT URL generated successfully")
        print(f"   [OK] Key: {test_result['key']}")
        print(f"   [OK] PUT URL: {test_result['put_url'][:80]}...")
        print(f"   [OK] Public URL: {test_result['public_url']}")
    except Exception as e:
        print(f"   [FAILED] Failed to generate presigned URL: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("[SUCCESS] ALL TESTS PASSED - R2 is configured correctly!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = test_r2_configuration()
    sys.exit(0 if success else 1)
