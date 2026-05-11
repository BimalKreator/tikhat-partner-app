import logging
from datetime import datetime, timezone
from config.config import db
from models.referral_reward import ReferralReward
from models.transaction import Transaction
COMMISSION_USD = {"Premium": 300, "Basic": 100}


async def pay_referral_reward(referred_user_id: str, plan_name: str):
    """Pay one-time referral reward to referrer"""
    # Get referred user
    referred_user = await db.users.find_one({"id": referred_user_id})
    if not referred_user or not referred_user.get('referrerId'):
        return  # No referrer
    
    # Check if already paid
    existing_reward = await db.referral_rewards.find_one({"referredUserId": referred_user_id})
    if existing_reward:
        return  # Already paid, idempotent
    
    # Determine reward amount
    reward_amount = 300 if plan_name == 'Premium' else 100  # USD
    
    # Check KYC requirement (default: true)
    if referred_user['kycStatus'] != 'Approved':
        return  # Wait for KYC approval
    
    # Create referral reward record
    reward = ReferralReward(
        referrerId=referred_user['referrerId'],
        referredUserId=referred_user_id,
        planType=plan_name,
        amountUsd=reward_amount,
        notes=f"One-time reward for referring {referred_user['name']} ({plan_name})"
    )
    await db.referral_rewards.insert_one(reward.dict())
    
    # Credit to referrer's network balance (referral rewards)
    # Since app uses USD, no conversion needed
    amount_usd = reward_amount  # Direct USD amount
    
    await db.wallets.update_one(
        {"userId": referred_user['referrerId']},
        {"$inc": {"networkBalance": amount_usd, "earningsBalance": amount_usd}, "$set": {"updatedAt": datetime.now(timezone.utc)}}
    )
    
    # Create transaction
    transaction = Transaction(
        userId=referred_user['referrerId'],
        type="earnings",
        direction="credit",
        amount=amount_usd,
        referenceType="referral_reward",
        referenceId=reward.id,
        meta={
            "referredUserId": referred_user_id,
            "referredUserName": referred_user['name'],
            "planType": plan_name,
            "amountUsd": reward_amount
        }
    )
    await db.transactions.insert_one(transaction.dict())
    
    logging.info(f"Paid referral reward: ${reward_amount} to {referred_user['referrerId']} for referring {referred_user['name']}")
