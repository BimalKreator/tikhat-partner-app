"""
Seed script for Tradeict Network
Populates initial data: Plans, AdminConfig, sample users
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
import uuid
import bcrypt
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ.get('DB_NAME', 'Tikhat_Foods')]

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

async def seed_plans():
    """Seed investment plans"""
    print("Seeding plans...")
    
    # Clear existing plans
    await db.plans.delete_many({})
    
    plans = [
        {
            "id": str(uuid.uuid4()),
            "name": "Prime",
            "minDeposit": 1000,  # $1,000
            "maxMonthlyReturnPercent": 6.0,
            "lockInDays": 30,
            "withdrawalSchedule": [1],  # 1st of every month
            "freeCapitalWithdrawalsPerYear": 5,
            "perks": [
                "Up to 6% monthly returns",
                "30-day lock-in period",
                "Withdrawals on 1st of every month",
                "5 free capital withdrawals per year",
                "Standard support"
            ]
        },
        {
            "id": str(uuid.uuid4()),
            "name": "Premium",
            "minDeposit": 5000,  # $5,000
            "maxMonthlyReturnPercent": 10.0,
            "lockInDays": 15,
            "withdrawalSchedule": [1, 15],  # 1st and 15th
            "freeCapitalWithdrawalsPerYear": 10,
            "perks": [
                "Up to 10% monthly returns",
                "15-day lock-in period",
                "Withdrawals on 1st and 15th of every month",
                "10 free capital withdrawals per year",
                "Priority support",
                "Exclusive investment insights"
            ]
        }
    ]
    
    await db.plans.insert_many(plans)
    print(f"[OK] Seeded {len(plans)} plans")
    return plans

async def seed_admin_config():
    """Seed admin configuration"""
    print("Seeding admin config...")
    
    # Clear existing config
    await db.admin_config.delete_many({})
    
    configs = [
        {
            "id": str(uuid.uuid4()),
            "key": "bank_account_name",
            "value": "Tradeict Network Pvt Ltd",
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "bank_account_number",
            "value": "1234567890123456",
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "bank_ifsc",
            "value": "HDFC0001234",
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "bank_name",
            "value": "HDFC Bank",
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "bank_branch",
            "value": "Mumbai Main Branch",
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "upi_id",
            "value": "tradeict@hdfc",
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "commissions_enabled",
            "value": True,
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "withdrawals_enabled",
            "value": True,
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "arbitrage_mode",
            "value": "live",  # live or mock
            "updatedAt": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "key": "maintenance_mode",
            "value": False,
            "updatedAt": datetime.now(timezone.utc)
        }
    ]
    
    await db.admin_config.insert_many(configs)
    print(f"[OK] Seeded {len(configs)} admin config items")

async def seed_admin_user():
    """Seed admin user"""
    print("Seeding admin user...")
    
    # Check if admin exists
    existing_admin = await db.users.find_one({"email": "admin@tradeict.com"})
    if existing_admin:
        print("[OK] Admin user already exists")
        return existing_admin
    
    admin_user = {
        "id": str(uuid.uuid4()),
        "name": "Admin User",
        "email": "admin@tradeict.com",
        "phone": "+919999999999",
        "passwordHash": hash_password("admin123"),  # Change in production!
        "kycStatus": "Approved",
        "referralCode": "ADMIN001",
        "referrerId": None,
        "role": "admin",
        "planTierBadge": None,
        "createdAt": datetime.now(timezone.utc)
    }
    
    await db.users.insert_one(admin_user)
    
    # Create wallet for admin
    admin_wallet = {
        "id": str(uuid.uuid4()),
        "userId": admin_user['id'],
        "capitalBalance": 0.0,
        "earningsBalance": 0.0,
        "updatedAt": datetime.now(timezone.utc)
    }
    await db.wallets.insert_one(admin_wallet)

    print(f"[OK] Seeded admin user (email: admin@tradeict.com, password: admin123)")
    return admin_user

async def seed_test_users(count=5):
    """Seed test users"""
    print(f"Seeding {count} test users...")
    
    users = []
    for i in range(1, count + 1):
        user = {
            "id": str(uuid.uuid4()),
            "name": f"Test User {i}",
            "email": f"user{i}@test.com",
            "phone": f"+9198765432{i:02d}",
            "passwordHash": hash_password("password123"),
            "kycStatus": "Approved" if i <= 3 else "Not Started",
            "referralCode": f"TEST{i:04d}",
            "referrerId": None,
            "role": "user",
            "planTierBadge": None,
            "createdAt": datetime.now(timezone.utc)
        }
        
        await db.users.insert_one(user)
        users.append(user)
        
        # Create wallet
        wallet = {
            "id": str(uuid.uuid4()),
            "userId": user['id'],
            "capitalBalance": 0.0,
            "earningsBalance": 0.0,
            "updatedAt": datetime.now(timezone.utc)
        }
        await db.wallets.insert_one(wallet)

    print(f"[OK] Seeded {count} test users (email: user1@test.com to user{count}@test.com, password: password123)")
    return users

async def main():
    """Main seed function"""
    print("=" * 50)
    print("Tradeict Network - Database Seeding")
    print("=" * 50)
    
    try:
        # Seed data
        await seed_plans()
        await seed_admin_config()
        await seed_admin_user()
        await seed_test_users(5)
        
        print("=" * 50)
        print("[OK] Seeding completed successfully!")
        print("=" * 50)
        print("\nLogin Credentials:")
        print("Admin: admin@tradeict.com / admin123")
        print("Users: user1@test.com to user5@test.com / password123")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n[ERROR] Error during seeding: {str(e)}")
        raise
    finally:
        client.close()

if __name__ == "__main__":
    asyncio.run(main())
