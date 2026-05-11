"""
Test commission calculation with referral network
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from pathlib import Path
import uuid
import bcrypt
from datetime import datetime, timezone, timedelta

ROOT_DIR = Path(__file__).parent
load_dotenv('.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'tradeict_network')]

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

async def create_referral_chain():
    """Create a 3-level referral chain: User A -> User B -> User C"""
    print("Creating referral chain...")
    
    # Create User A (top of chain)
    user_a = {
        "id": str(uuid.uuid4()),
        "name": "User A (Level 0)",
        "email": "usera@test.com",
        "phone": "+919999999901",
        "passwordHash": hash_password("password123"),
        "kycStatus": "Approved",
        "referralCode": "USERA001",
        "referrerId": None,
        "role": "user",
        "planTierBadge": None,
        "createdAt": datetime.now(timezone.utc)
    }
    await db.users.insert_one(user_a)
    await db.wallets.insert_one({
        "id": str(uuid.uuid4()),
        "userId": user_a['id'],
        "capitalBalance": 0.0,
        "earningsBalance": 0.0,
        "updatedAt": datetime.now(timezone.utc)
    })
    print(f"✓ Created User A: {user_a['email']} (Referral: {user_a['referralCode']})")
    
    # Create User B (referred by A)
    user_b = {
        "id": str(uuid.uuid4()),
        "name": "User B (Level 1)",
        "email": "userb@test.com",
        "phone": "+919999999902",
        "passwordHash": hash_password("password123"),
        "kycStatus": "Approved",
        "referralCode": "USERB001",
        "referrerId": user_a['id'],
        "role": "user",
        "planTierBadge": None,
        "createdAt": datetime.now(timezone.utc)
    }
    await db.users.insert_one(user_b)
    await db.wallets.insert_one({
        "id": str(uuid.uuid4()),
        "userId": user_b['id'],
        "capitalBalance": 0.0,
        "earningsBalance": 0.0,
        "updatedAt": datetime.now(timezone.utc)
    })
    print(f"✓ Created User B: {user_b['email']} (Referred by A)")
    
    # Create User C (referred by B)
    user_c = {
        "id": str(uuid.uuid4()),
        "name": "User C (Level 2)",
        "email": "userc@test.com",
        "phone": "+919999999903",
        "passwordHash": hash_password("password123"),
        "kycStatus": "Approved",
        "referralCode": "USERC001",
        "referrerId": user_b['id'],
        "role": "user",
        "planTierBadge": None,
        "createdAt": datetime.now(timezone.utc)
    }
    await db.users.insert_one(user_c)
    await db.wallets.insert_one({
        "id": str(uuid.uuid4()),
        "userId": user_c['id'],
        "capitalBalance": 0.0,
        "earningsBalance": 0.0,
        "updatedAt": datetime.now(timezone.utc)
    })
    print(f"✓ Created User C: {user_c['email']} (Referred by B)")
    
    # Create active deposit for User C
    prime_plan_id = "6d8099f2-45ef-4930-b600-561e943b32cd"
    deposit = {
        "id": str(uuid.uuid4()),
        "userId": user_c['id'],
        "planId": prime_plan_id,
        "amount": 200000,  # ₹2,00,000
        "transactionId": "TESTCHAIN001",
        "proofUrl": None,
        "startDate": datetime.now(timezone.utc),
        "lockInEndDate": datetime.now(timezone.utc) + timedelta(days=30),
        "status": "active",
        "createdAt": datetime.now(timezone.utc)
    }
    await db.deposits.insert_one(deposit)
    print(f"✓ Created active deposit for User C: ₹2,00,000")
    
    return {
        'user_a': user_a,
        'user_b': user_b,
        'user_c': user_c,
    }

async def main():
    print("=" * 60)
    print("Testing Commission Calculation with Referral Network")
    print("=" * 60)
    
    users = await create_referral_chain()
    
    print("\n" + "=" * 60)
    print("Referral Chain Created:")
    print("User C (makes deposit) -> User B (L1) -> User A (L2)")
    print("=" * 60)
    print("\nNext Steps:")
    print("1. Close the performance period via admin")
    print("2. User C will get ₹10,000 profit (5% of ₹2,00,000)")
    print("3. User B will get ₹1,000 commission (10% of ₹10,000) as L1")
    print("4. User A will get ₹900 commission (9% of ₹10,000) as L2")
    print("=" * 60)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(main())
