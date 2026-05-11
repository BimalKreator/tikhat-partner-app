from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from typing import Dict, Optional, List, Any
from sendgrid.helpers.mail import Mail, Email, To, Content, Attachment, FileContent, FileName, FileType, Disposition
from sendgrid import SendGridAPIClient
from models.deposit_models import Deposit, DepositCreate, DepositResponse, AdminManualDepositCreate, CreatedByInfo, SendDepositEmailRequest
from models.transaction import Transaction
from models.audit_log import AuditLog
from services.referral import pay_referral_reward
from services.notification_service import notification_manager
from config.config import db, SENDGRID_API_KEY, SENDGRID_FROM_EMAIL
from bson import ObjectId
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
import base64
import uuid
import os
import logging

# async def create_deposit_controller(
#     deposit_data: DepositCreate,
#     current_user: Dict
# ) -> DepositResponse:

#     # # ✅ KYC check
#     # if current_user.get("kycStatus") != "Approved":
#     #     raise HTTPException(
#     #         status_code=403,
#     #         detail="KYC approval required before starting a production cycle"
#     #     )

#     # ✅ Minimum deposit rule
#     if deposit_data.amount < 20000:
#         raise HTTPException(
#             status_code=400,
#             detail="Minimum production amount is ₹20,000"
#         )

#     prime_plan = await db.plans.find_one(
#         {"name": {"$regex": "^prime$", "$options": "i"}}
#     )
#     premium_plan = await db.plans.find_one(
#         {"name": {"$regex": "^premium$", "$options": "i"}}
#     )
#     print("from deposit",deposit_data)

#     if not prime_plan or not premium_plan:
#         raise HTTPException(
#             status_code=500,
#             detail="Plan configuration missing"
#         )

#     amount = deposit_data.amount

#     # ✅ Plan selection rules
#     if amount >= 500000:
#         selected_plan = premium_plan
#     else:
#         # Covers ₹20,000 – ₹4,99,999
#         selected_plan = prime_plan

#     plan_id = selected_plan["id"]
#     plan_name = selected_plan["name"]

#     # ✅ Fixed 40-day lock-in
#     lock_in_end = datetime.now(timezone.utc) + timedelta(days=40)

#     deposit = Deposit(
#         userId=current_user["id"],
#         planId=str(plan_id),
#         balanceType="capital",
#         amount=amount,
#         transactionId=deposit_data.transactionId,
#         proofUrl=deposit_data.proofUrl,
#         lockInEndDate=lock_in_end,
#     )

#     await db.deposits.insert_one(deposit.dict())

#     return DepositResponse(
#         **deposit.dict(),
#         planName=plan_name
#     )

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

def generate_deposit_email_html(user_name: str, deposit_data: dict) -> str:
    """Generate HTML email for deposit notification"""
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
            <h1 style="margin: 0; font-size: 28px;">💰 New Deposit Notification</h1>
            <p style="margin: 10px 0 0 0; font-size: 16px;">Tikhat Foods Partner Portal</p>
        </div>
        
        <div style="background-color: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px;">
            <h2 style="color: #2c3e50; margin-top: 0;">Hello!</h2>
            <p style="color: #555;">A new deposit has been created in the system.</p>
            
            <div style="background-color: white; padding: 20px; border-radius: 8px; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h3 style="color: #2c3e50; margin-top: 0;">Deposit Details</h3>
                
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Partner Name</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold;">{user_name}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Amount</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; color: #27ae60;">₹{deposit_data['amount']:,.2f}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Plan</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; text-transform: capitalize;">{deposit_data['plan_name']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Transaction ID</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; font-family: monospace;">{deposit_data['transaction_id']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Deposit ID</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; font-family: monospace;">{deposit_data['deposit_id']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Lock-in Period</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold;">40 days</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Lock-in End Date</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold;">{deposit_data['lock_in_end'].strftime('%d %b %Y')}</td>
                    </tr>
                    <tr>
                        <td style="padding: 12px 0; color: #7f8c8d;">Status</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; color: #3498db;">Pending Review</td>
                    </tr>
                </table>
            </div>
            
            <div style="margin-top: 20px; padding: 15px; background-color: #e8f5e9; border-left: 4px solid #4caf50; border-radius: 4px;">
                <p style="margin: 0; color: #2e7d32; font-size: 14px;">
                    <strong>Note:</strong> This deposit is currently pending review. 
                    The partner's wallet will be updated once the deposit is approved by an administrator.
                </p>
            </div>
        </div>
        
        <div style="text-align: center; margin-top: 30px; color: #7f8c8d; font-size: 12px;">
            <p>© 2024 Tikhat Foods. All rights reserved.</p>
            <p>This is an automated notification. Please do not reply.</p>
        </div>
    </body>
    </html>
    """
    
    return html_content

def generate_user_deposit_email_html(user_name: str, deposit_data: dict) -> str:
    """Generate HTML email for user deposit confirmation"""
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%); color: white; padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
            <h1 style="margin: 0; font-size: 28px;">✅ Deposit Submitted Successfully</h1>
            <p style="margin: 10px 0 0 0; font-size: 16px;">Tikhat Foods Partner Portal</p>
        </div>
        
        <div style="background-color: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px;">
            <h2 style="color: #2c3e50; margin-top: 0;">Hello, {user_name}!</h2>
            <p style="color: #555;">Thank you for your deposit. Your request has been submitted successfully and is pending review.</p>
            
            <div style="background-color: white; padding: 20px; border-radius: 8px; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h3 style="color: #2c3e50; margin-top: 0;">Your Deposit Details</h3>
                
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Amount</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; color: #27ae60;">₹{deposit_data['amount']:,.2f}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Plan</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; text-transform: capitalize;">{deposit_data['plan_name']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Transaction ID</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; font-family: monospace;">{deposit_data['transaction_id']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Deposit ID</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; font-family: monospace;">{deposit_data['deposit_id']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Lock-in Period</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold;">40 days</td>
                    </tr>
                    <tr>
                        <td style="padding: 12px 0; color: #7f8c8d;">Lock-in End Date</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold;">{deposit_data['lock_in_end'].strftime('%d %b %Y')}</td>
                    </tr>
                </table>
            </div>
            
            <div style="margin-top: 20px; padding: 15px; background-color: #fff3cd; border-left: 4px solid #ffc107; border-radius: 4px;">
                <p style="margin: 0; color: #856404; font-size: 14px;">
                    <strong>Next Steps:</strong> Your deposit is currently under review. 
                    Our team will verify your transaction and activate your capital within 24 hours.
                    You will receive another email once your deposit is approved.
                </p>
            </div>
            
            <div style="margin-top: 20px; padding: 15px; background-color: #e8f5e9; border-left: 4px solid #4caf50; border-radius: 4px;">
                <p style="margin: 0; color: #2e7d32; font-size: 14px;">
                    <strong>Need Help?</strong> Contact our support team at support@tikhatfoods.com
                    or call us at +91-XXXXXXXXXX for any assistance.
                </p>
            </div>
        </div>
        
        <div style="text-align: center; margin-top: 30px; color: #7f8c8d; font-size: 12px;">
            <p>© 2024 Tikhat Foods. All rights reserved.</p>
            <p>This is an automated confirmation email. Please do not reply.</p>
        </div>
    </body>
    </html>
    """
    
    return html_content

async def send_deposit_email(to_email: str, subject: str, html_content: str, is_admin: bool = False) -> bool:
    """Send deposit notification email using SendGrid"""
    try:
        if not SENDGRID_API_KEY or not SENDGRID_FROM_EMAIL:
            print("SendGrid not configured, skipping email")
            return False
            
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        
        from_email = Email(SENDGRID_FROM_EMAIL)
        to_email_obj = To(to_email)
        
        content = Content("text/html", html_content)
        mail = Mail(from_email, to_email_obj, subject, content)
        
        response = sg.client.mail.send.post(request_body=mail.get())
        
        if response.status_code in [200, 201, 202]:
            recipient_type = "admin" if is_admin else "user"
            print(f"✅ Deposit email sent successfully to {recipient_type}: {to_email}")
            return True
        else:
            print(f"❌ Failed to send email to {to_email}. Status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error sending deposit email to {to_email}: {str(e)}")
        return False



async def create_deposit_controller(
    deposit_data: DepositCreate,
    current_user: Dict
) -> DepositResponse:
    if deposit_data.amount < 20000:
        raise HTTPException(
            status_code=400,
            detail="Minimum production amount is ₹20,000"
        )

    prime_plan = await db.plans.find_one(
        {"name": {"$regex": "prime", "$options": "i"}}
    )
    premium_plan = await db.plans.find_one(
        {"name": {"$regex": "premium", "$options": "i"}}
    )

    print("Prime plan raw:", prime_plan)
    print("Premium plan raw:", premium_plan)

    if not prime_plan or not premium_plan:
        raise HTTPException(
            status_code=500,
            detail="Plan configuration missing"
        )

    amount = deposit_data.amount
    selected_plan = premium_plan if amount >= 500000 else prime_plan

    plan_id = selected_plan.get("id") or str(selected_plan["_id"])
    plan_name = selected_plan.get("name", "Unknown")

    lock_in_end = datetime.now(timezone.utc) + timedelta(days=40)

    import uuid
    deposit_id = str(uuid.uuid4())
    
    deposit = Deposit(
        id=deposit_id,
        userId=current_user["id"],
        planId=plan_id,
        balanceType="capital",
        amount=amount,
        transactionId=deposit_data.transactionId,
        proofUrl=deposit_data.proofUrl,
        lockInEndDate=lock_in_end,
        status="pending",
        createdAt=datetime.now(timezone.utc),
        updatedAt=datetime.now(timezone.utc)
    )

    await db.deposits.insert_one(deposit.dict())

    # ✅ STEP 1: Send email to user (kept email logic as legacy backup, but could be replaced)
    user_email_data = {
        "amount": amount,
        "plan_name": plan_name,
        "transaction_id": deposit_data.transactionId,
        "deposit_id": deposit_id,
        "lock_in_end": lock_in_end
    }
    
    user_html = generate_user_deposit_email_html(current_user.get("name", "Partner"), user_email_data)
    user_subject = f"Deposit Submitted Successfully - ₹{amount:,.2f}"
    
    user_email_sent = await send_deposit_email(
        to_email=current_user.get("email"),
        subject=user_subject,
        html_content=user_html,
        is_admin=False
    )
    
    # ✅ STEP 2: Unified Notification Service for Admins
    admins = await get_all_admins()
    admin_emails_sent = 0
    for admin in admins:
        await notification_manager.notify_user(
            user_id=admin["id"],
            title="New Deposit",
            body=f"User {current_user.get('name', 'Partner')} deposited ₹{amount:,.2f}",
            type="deposit",
            link="/admin/deposits"
        )
        
        admin_email = admin.get("email")
        if admin_email:
            # Keep email as extra backup or phased removal later
            admin_deposit_data = {
                "amount": amount,
                "plan_name": plan_name,
                "transaction_id": deposit_data.transactionId,
                "deposit_id": deposit_id,
                "lock_in_end": lock_in_end
            }
            admin_html = generate_deposit_email_html(current_user.get("name", "Unknown Partner"), admin_deposit_data)
            admin_subject = f"New Deposit: {current_user.get('name', 'Partner')} - ₹{amount:,.2f}"
            admin_email_sent = await send_deposit_email(
                to_email=admin_email,
                subject=admin_subject,
                html_content=admin_html,
                is_admin=True
            )
            if admin_email_sent:
                admin_emails_sent += 1

    print(f"\n{'='*70}")
    print(f"📧 DEPOSIT NOTIFICATIONS SENT")
    print(f"{'='*70}")
    print(f"✅ User email sent: {'Yes' if user_email_sent else 'No'}")
    print(f"✅ Admin push/websocket notified: {len(admins)}")
    print(f"{'='*70}")

    return DepositResponse(
        **deposit.dict(),
        planName=plan_name,
        emailSent=user_email_sent,
        adminNotified=admin_emails_sent
    )

# async def create_deposit_controller(
#     deposit_data: DepositCreate,
#     current_user: Dict
# ) -> DepositResponse:

#     if deposit_data.amount < 20000:
#         raise HTTPException(
#             status_code=400,
#             detail="Minimum production amount is ₹20,000"
#         )

#     prime_plan = await db.plans.find_one(
#         {"name": {"$regex": "prime", "$options": "i"}}
#     )
#     premium_plan = await db.plans.find_one(
#         {"name": {"$regex": "premium", "$options": "i"}}
#     )

#     print("Prime plan raw:", prime_plan)
#     print("Premium plan raw:", premium_plan)

#     if not prime_plan or not premium_plan:
#         raise HTTPException(
#             status_code=500,
#             detail="Plan configuration missing"
#         )

#     amount = deposit_data.amount
#     selected_plan = premium_plan if amount >= 500000 else prime_plan

#     plan_id = selected_plan.get("id") or str(selected_plan["_id"])
#     plan_name = selected_plan.get("name", "Unknown")

#     lock_in_end = datetime.now(timezone.utc) + timedelta(days=40)

#     deposit = Deposit(
#         userId=current_user["id"],
#         planId=plan_id,
#         balanceType="capital",
#         amount=amount,
#         transactionId=deposit_data.transactionId,
#         proofUrl=deposit_data.proofUrl,
#         lockInEndDate=lock_in_end,
#     )

#     await db.deposits.insert_one(deposit.dict())

#     return DepositResponse(
#         **deposit.dict(),
#         planName=plan_name
#     )


# ==================== ADMIN DEPOSIT FUNCTIONS ====================

async def admin_create_manual_deposit(
    deposit_data: AdminManualDepositCreate,
    current_admin: Dict
) -> dict:
    """Admin creates a manual deposit for a user (can use past/future dates)"""
    
    # Verify user exists
    user = await db.users.find_one({"id": deposit_data.userId})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get plan based on amount
    prime_plan = await db.plans.find_one({"name": {"$regex": "prime", "$options": "i"}})
    premium_plan = await db.plans.find_one({"name": {"$regex": "premium", "$options": "i"}})
    
    if not prime_plan or not premium_plan:
        raise HTTPException(status_code=500, detail="Plan configuration missing")
    
    amount = deposit_data.amount
    selected_plan = premium_plan if amount >= 500000 else prime_plan
    
    plan_id = selected_plan.get("id") or str(selected_plan["_id"])
    plan_name = selected_plan.get("name", "Unknown")
    
    # Use custom createdAt if provided, else current time
    deposit_created_at = deposit_data.createdAt if deposit_data.createdAt else datetime.now(timezone.utc)
    
    # Calculate lock-in end date (40 days from deposit date)
    lock_in_end = deposit_created_at + timedelta(days=40)
    
    # Create createdBy info
    created_by_info = CreatedByInfo(
        adminId=current_admin.get("id"),
        adminName=current_admin.get("name", "Admin"),
        createdAt=datetime.now(timezone.utc)
    )
    
    deposit_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    
    # Determine initial status
    initial_status = "active" if deposit_data.autoApprove else "pending"
    
    deposit = Deposit(
        id=deposit_id,
        userId=deposit_data.userId,
        planId=plan_id,
        balanceType="capital",
        amount=amount,
        transactionId=deposit_data.transactionId,
        proofUrl=deposit_data.proofUrl,
        startDate=deposit_created_at, # Matches custom date
        lockInEndDate=lock_in_end,
        status=initial_status,
        createdAt=deposit_created_at,
        updatedAt=now,
        isManualDeposit=True,
        createdBy=created_by_info,
        adminRemark=deposit_data.adminRemark,
        approvedAt=now if deposit_data.autoApprove else None,
        approvedBy=current_admin.get("name") if deposit_data.autoApprove else None
    )
    
    await db.deposits.insert_one(deposit.dict())
    
    # If auto-approve, update wallet immediately
    if deposit_data.autoApprove:
        await db.wallets.update_one(
            {"userId": deposit_data.userId},
            {
                "$inc": {"capitalBalance": amount},
                "$set": {"updatedAt": now}
            }
        )
        
        # Create transaction record
        transaction = Transaction(
            userId=deposit_data.userId,
            type="capital",
            direction="credit",
            amount=amount,
            referenceType="deposit", # User shouldn't know it's manual
            referenceId=deposit_id,
            meta={
                "planId": plan_id,
                "transactionId": deposit_data.transactionId,
                "remark": deposit_data.adminRemark or "" # Use generic 'remark' instead of 'adminRemark'
            },
            createdAt=deposit_created_at # Match the manual deposit date
        )
        await db.transactions.insert_one(transaction.dict())



    
    # Create audit log
    audit_doc = {
        "id": str(uuid.uuid4()),
        "adminId": current_admin.get("id"),
        "adminName": current_admin.get("name"),
        "action": "admin_create_deposit",
        "resourceType": "deposit",
        "resourceId": deposit_id,
        "changes": {
            "userId": deposit_data.userId,
            "userName": user.get("name"),
            "amount": amount,
            "planName": plan_name,
            "transactionId": deposit_data.transactionId,
            "customDate": str(deposit_created_at),
            "adminRemark": deposit_data.adminRemark,
            "autoApproved": deposit_data.autoApprove
        },
        "timestamp": now,
        "createdAt": now
    }
    await db.audit_logs.insert_one(audit_doc)
    
    # Notify user via WebSocket & FCM Push
    status_msg = "approved" if deposit_data.autoApprove else "submitted"
    await notification_manager.notify_user(
        user_id=deposit_data.userId,
        title="Deposit Added",
        body=f"A deposit of ₹{amount:,.2f} was {status_msg} on your account.",
        type="deposit_status",
        link="/funds"
    )

    return {
        "message": f"Deposit created successfully for {user.get('name')}",
        "depositId": deposit_id,
        "amount": amount,
        "planName": plan_name,
        "status": initial_status,
        "userName": user.get("name"),
        "userEmail": user.get("email"),
        "createdAt": str(deposit_created_at),
        "adminRemark": deposit_data.adminRemark
    }


async def delete_manual_deposit_ctrl(
    deposit_id: str,
    current_admin: Dict,
) -> dict:
    """Delete a manual deposit and revert changes if it was approved"""
    deposit = await db.deposits.find_one({"id": deposit_id})
    if not deposit:
        raise HTTPException(status_code=404, detail="Deposit not found")

    if not deposit.get("isManualDeposit"):
        raise HTTPException(status_code=400, detail="Only manual deposits can be deleted by this action")

    now = datetime.now(timezone.utc)
    user_id = deposit["userId"]
    amount = deposit["amount"]

    # Revert wallet balance and remove transaction records if it was active
    if deposit.get("status") == "active":
        await db.wallets.update_one(
            {"userId": user_id},
            {
                "$inc": {"capitalBalance": -amount},
                "$set": {"updatedAt": now}
            }
        )

        # Remove the original credit transaction record so the user never sees it
        # This makes the "mistake" completely invisible to the user
        await db.transactions.delete_many({"referenceId": deposit_id})


    # Create audit log
    audit_doc = {
        "id": str(uuid.uuid4()),
        "adminId": current_admin.get("id"),
        "adminName": current_admin.get("name"),
        "action": "admin_delete_deposit",
        "resourceType": "deposit",
        "resourceId": deposit_id,
        "changes": {
            "userId": user_id,
            "amount": amount,
            "status": deposit.get("status"),
            "transactionId": deposit.get("transactionId"),
            "isReverted": deposit.get("status") == "active"
        },
        "timestamp": now,
        "createdAt": now
    }
    await db.audit_logs.insert_one(audit_doc)

    # Delete the deposit
    await db.deposits.delete_one({"id": deposit_id})

    return {"message": "Manual deposit deleted and balance reverted successfully"}


async def get_all_deposits_controller(
    status: Optional[str] = None,
    search: Optional[str] = None,
    current_admin: Dict = None
) -> List[dict]:
    """Get all deposits with optional status and search filters"""
    
    query = {}
    if status and status != "all":
        query["status"] = status
    
    deposits = await db.deposits.find(query).sort("createdAt", -1).limit(200).to_list(200)
    
    result = []
    for deposit in deposits:
        # Remove MongoDB _id
        deposit_dict = {k: v for k, v in deposit.items() if k != '_id'}
        
        user = await db.users.find_one({"id": deposit['userId']})
        plan = await db.plans.find_one({"id": deposit.get('planId')})
        
        if user:
            # Apply search filter
            if search:
                search_lower = search.lower().strip()
                user_name = (user.get('name') or '').lower()
                user_tai_id = (user.get('taiId') or '').lower()
                user_email = (user.get('email') or '').lower()
                
                if not (search_lower in user_name or 
                        search_lower in user_tai_id or 
                        search_lower in user_email):
                    continue
            
            # Extract createdBy info for manual deposits
            created_by = deposit.get('createdBy', {})
            created_by_name = None
            if isinstance(created_by, dict) and created_by.get('adminName'):
                created_by_name = created_by.get('adminName')
            elif hasattr(created_by, 'adminName'): # In case it's a Pydantic object
                created_by_name = created_by.adminName
            
            result.append({
                **deposit_dict,
                "userName": user.get('name'),
                "userEmail": user.get('email'),
                "userPhone": user.get('phone'),
                "userTaiId": user.get('taiId'),
                "planName": plan.get('name') if plan else 'Unknown',
                "createdByName": created_by_name,
                "isManualDeposit": deposit.get('isManualDeposit', False),
                "adminRemark": deposit.get('adminRemark')
            })

    
    return result


def generate_manual_deposit_email_html(user_name: str, deposit_data: dict, admin_remark: str = None) -> str:
    """Generate HTML email for admin manual deposit notification"""
    
    remark_section = ""
    if admin_remark:
        remark_section = f"""
            <div style="margin-top: 20px; padding: 15px; background-color: #e3f2fd; border-left: 4px solid #2196f3; border-radius: 4px;">
                <p style="margin: 0; color: #1565c0; font-size: 14px;">
                    <strong>Admin Remark:</strong> {admin_remark}
                </p>
            </div>
        """
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%); color: white; padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
            <h1 style="margin: 0; font-size: 28px;">💰 Deposit Credited Successfully</h1>
            <p style="margin: 10px 0 0 0; font-size: 16px;">Tikhat Foods Partner Portal</p>
        </div>
        
        <div style="background-color: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px;">
            <h2 style="color: #2c3e50; margin-top: 0;">Hello, {user_name}!</h2>
            <p style="color: #555;">Great news! A deposit has been credited to your account.</p>
            
            <div style="background-color: white; padding: 20px; border-radius: 8px; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                <h3 style="color: #2c3e50; margin-top: 0;">Deposit Details</h3>
                
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Amount</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; color: #27ae60;">₹{deposit_data['amount']:,.2f}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Plan</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; text-transform: capitalize;">{deposit_data['plan_name']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Transaction ID</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; font-family: monospace;">{deposit_data['transaction_id']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Deposit ID</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; font-family: monospace;">{deposit_data['deposit_id']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Lock-in End Date</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold;">{deposit_data['lock_in_end']}</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #ecf0f1;">
                        <td style="padding: 12px 0; color: #7f8c8d;">Created By</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold;">{deposit_data.get('created_by', 'Admin')}</td>
                    </tr>
                    <tr>
                        <td style="padding: 12px 0; color: #7f8c8d;">Status</td>
                        <td style="padding: 12px 0; text-align: right; font-weight: bold; color: #27ae60;">ACTIVE</td>
                    </tr>
                </table>
            </div>
            
            {remark_section}
            
            <div style="margin-top: 20px; padding: 15px; background-color: #e8f5e9; border-left: 4px solid #4caf50; border-radius: 4px;">
                <p style="margin: 0; color: #2e7d32; font-size: 14px;">
                    <strong>✅ Your capital has been activated!</strong> You can now start earning returns on this investment.
                </p>
            </div>
        </div>
        
        <div style="text-align: center; margin-top: 30px; color: #7f8c8d; font-size: 12px;">
            <p>© 2024 Tikhat Foods. All rights reserved.</p>
            <p>This is an automated notification. Please do not reply.</p>
        </div>
    </body>
    </html>
    """
    
    return html_content


async def send_deposit_notification_email(
    deposit_id: str,
    custom_message: str = None
) -> dict:
    """Send email notification for a specific deposit"""
    
    deposit = await db.deposits.find_one({"id": deposit_id})
    if not deposit:
        raise HTTPException(status_code=404, detail="Deposit not found")
    
    user = await db.users.find_one({"id": deposit['userId']})
    if not user or not user.get('email'):
        raise HTTPException(status_code=400, detail="User email not found")
    
    plan = await db.plans.find_one({"id": deposit.get('planId')})
    plan_name = plan.get('name') if plan else 'Investment Plan'
    
    # Get createdBy info
    created_by = deposit.get('createdBy', {})
    created_by_name = created_by.get('adminName', 'Admin') if isinstance(created_by, dict) else 'Admin'
    
    # Format lock-in end date
    lock_in_end = deposit.get('lockInEndDate')
    if isinstance(lock_in_end, datetime):
        lock_in_end_str = lock_in_end.strftime('%d %b %Y')
    else:
        lock_in_end_str = str(lock_in_end) if lock_in_end else 'N/A'
    
    email_data = {
        'amount': deposit['amount'],
        'plan_name': plan_name,
        'transaction_id': deposit.get('transactionId', 'N/A'),
        'deposit_id': deposit_id,
        'lock_in_end': lock_in_end_str,
        'created_by': created_by_name
    }
    
# ==================== DEPOSIT PDF & EMAIL HELPERS ====================

async def generate_deposit_receipt_pdf(
    receipt_id: str,
    partner_name: str,
    partner_id: str,
    plan_name: str,
    payment_type: str,
    payment_datetime: datetime,
    payment_mode: str,
    amount: float,
) -> BytesIO:
    """Generate PDF receipt for deposit approval"""
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c5f2d'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    header_style = ParagraphStyle(
        'Header',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#666666'),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    # Company Header
    company_info = f"""
    <b>TIKHAT FOODS</b><br/>
    2/53 B, Swarn Jayanti Vihar, Koyla Nagar, Kanpur - 208011<br/>
    +91 91403 17009, 88409 97648<br/>
    support@tikhat.in | www.tikhat.in
    """
    elements.append(Paragraph(company_info, header_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Title
    elements.append(Paragraph("Payment Receipt", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Thank you message
    thank_you_style = ParagraphStyle(
        'ThankYou',
        parent=styles['Normal'],
        fontSize=11,
        alignment=TA_CENTER,
        spaceAfter=20,
        textColor=colors.HexColor('#333333')
    )
    elements.append(Paragraph(
        "Thank you for partnering with Tikhat Foods. Here is the payment confirmation receipt.",
        thank_you_style
    ))
    elements.append(Spacer(1, 0.3*inch))
    
    # Receipt details table
    formatted_datetime = payment_datetime.strftime("%d/%m/%Y %H:%M")
    formatted_amount = f"₹{amount:,.2f}"
    
    receipt_data = [
        ['Receipt No.', receipt_id],
        ['Partner Name', partner_name],
        ['Partner ID', partner_id],
        ['Plan', plan_name],
        ['Payment Type', payment_type],
        ['Payment Date & Time', formatted_datetime],
        ['Payment Mode', payment_mode.upper()],
        ['Total Amount Paid', formatted_amount],
    ]
    
    receipt_table = Table(receipt_data, colWidths=[2.5*inch, 4*inch])
    receipt_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#333333')),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#cccccc')),
        ('BACKGROUND', (1, -1), (1, -1), colors.HexColor('#e8f5e9')),
        ('FONTNAME', (1, -1), (1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (1, -1), (1, -1), 14),
        ('TEXTCOLOR', (1, -1), (1, -1), colors.HexColor('#2c5f2d')),
    ]))
    
    elements.append(receipt_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # Terms and Conditions
    terms_title_style = ParagraphStyle(
        'TermsTitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#2c5f2d'),
        spaceAfter=10,
        fontName='Helvetica-Bold'
    )
    
    terms_style = ParagraphStyle(
        'Terms',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#666666'),
        spaceAfter=6,
        leading=12
    )
    
    elements.append(Paragraph("Terms and Conditions", terms_title_style))
    
    terms = [
        "<b>Payment Posting:</b> Payment to your account is subject to credit settlement by your bank and will be posted within a maximum of 2 working days.",
        "<b>Taxes:</b> The above amount is inclusive of applicable Taxes.",
        "<b>Jurisdiction:</b> All claims are subject to the exclusive jurisdiction of Kanpur courts only.",
        "<b>Discrepancies:</b> If you find any discrepancy, please reach out to us at: support@tikhat.in."
    ]
    
    for term in terms:
        elements.append(Paragraph(term, terms_style))
    
    elements.append(Spacer(1, 0.2*inch))
    
    # Footer disclaimer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#999999'),
        alignment=TA_CENTER,
        leading=10
    )
    
    footer_text = """
    This is a system-generated receipt and does not require signature. Any unauthorized use, disclosure,
    dissemination or copying of this receipt is strictly prohibited and may be unlawful.
    """
    elements.append(Paragraph(footer_text, footer_style))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    return buffer


async def send_deposit_status_email(
    email: str,
    name: str,
    deposit_id: str,
    amount: float,
    plan_name: str,
    status: str,
    transaction_id: str = None,
    remark: str = None
) -> bool:
    """Send deposit approval/rejection email"""
    try:
        if not SENDGRID_API_KEY or not SENDGRID_FROM_EMAIL:
            print("⚠️ SendGrid not configured")
            return False

        # Format amount
        amount_formatted = f"₹{amount:,.2f}"

        if status == "approved":
            subject = "Deposit Approved – Tikhat Foods"
            status_color = "#10b981"
            status_icon = "✅"
            status_text = "Approved & Activated"
            
            msg_p = f"Great news! Your deposit has been approved and your investment is now active."
            capital_status = '<p style="margin: 0; color: #059669;"><strong>✓ Your capital balance has been credited</strong></p><p style="margin: 10px 0 0 0; font-size: 14px;">You can now track your investment returns in your wallet.</p>'
        else:
            subject = "Deposit Rejected – Tikhat Foods"
            status_color = "#ef4444"
            status_icon = "❌"
            status_text = "Rejected"
            msg_p = f"We regret to inform you that your deposit request has been rejected."
            capital_status = '<p style="margin: 0; color: #dc2626;"><strong>✕ Deposit not credited</strong></p><p style="margin: 10px 0 0 0; font-size: 14px;">Please check the remark below and try again with correct details.</p>'

        html_content = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
              <h2 style="color: {status_color};">{status_icon} Deposit {status_text}</h2>
              <p>Hi {name},</p>
              <p>{msg_p}</p>
              
              <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <table style="width: 100%; border-collapse: collapse;">
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Deposit Amount:</td>
                    <td style="padding: 8px 0; text-align: right; font-size: 20px; color: {status_color};">{amount_formatted}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Plan:</td>
                    <td style="padding: 8px 0; text-align: right;">{plan_name}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Deposit ID:</td>
                    <td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{deposit_id}</td>
                  </tr>
                  {f'<tr><td style="padding: 8px 0; font-weight: bold;">Transaction ID:</td><td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{transaction_id}</td></tr>' if transaction_id else ''}
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                    <td style="padding: 8px 0; text-align: right; color: {status_color}; font-weight: bold;">{status_text}</td>
                  </tr>
                </table>
              </div>
              
              {f'<div style="background-color: #dbeafe; padding: 15px; border-left: 4px solid #3b82f6; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Note:</strong> {remark}</p></div>' if remark else ''}
              
              <div style="background-color: #f8fafc; padding: 15px; border-radius: 5px; margin: 20px 0;">
                {capital_status}
              </div>
              
              <p>If you have any questions, please reply to this email or contact support.</p>
              <br/>
              <p>Best Regards,<br/><strong>Tikhat Foods Team</strong></p>
            </div>
          </body>
        </html>
        """
        
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        message = Mail(
            from_email=SENDGRID_FROM_EMAIL,
            to_emails=email,
            subject=subject,
            html_content=html_content
        )
        
        response = sg.send(message)
        return response.status_code in [200, 201, 202]
            
    except Exception as e:
        print(f"❌ Error sending deposit email: {str(e)}")
        return False


async def send_deposit_status_email_with_pdf(
    email: str,
    name: str,
    deposit_id: str,
    amount: float,
    plan_name: str,
    status: str,
    transaction_id: str = None,
    remark: str = None,
    payment_datetime: datetime = None,
    payment_mode: str = "UPI",
    partner_id: str = None
) -> bool:
    """Send deposit approval/rejection email with PDF attachment"""
    try:
        if not SENDGRID_API_KEY or not SENDGRID_FROM_EMAIL:
            print("⚠️ SendGrid not configured")
            return False

        # Format amount
        amount_formatted = f"₹{amount:,.2f}"
        
        # Color coding
        status_color = "#10b981" if status == "approved" else "#ef4444"
        status_icon = "✅" if status == "approved" else "❌"
        status_text = "Approved & Activated" if status == "approved" else "Rejected"

        html_content = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
              <h2 style="color: {status_color};">{status_icon} Deposit {status_text}</h2>
              <p>Hi {name},</p>
              <p>{"Great news! Your deposit has been approved. Please find the receipt attached." if status == "approved" else "We regret to inform you that your deposit request has been rejected."}</p>
              
              <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <table style="width: 100%; border-collapse: collapse;">
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Deposit Amount:</td>
                    <td style="padding: 8px 0; text-align: right; font-size: 20px; color: {status_color};">{amount_formatted}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Plan:</td>
                    <td style="padding: 8px 0; text-align: right;">{plan_name}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Deposit ID:</td>
                    <td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{deposit_id}</td>
                  </tr>
                  {f'<tr><td style="padding: 8px 0; font-weight: bold;">Transaction ID:</td><td style="padding: 8px 0; text-align: right; font-family: monospace; font-size: 12px;">{transaction_id}</td></tr>' if transaction_id else ''}
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Status:</td>
                    <td style="padding: 8px 0; text-align: right; color: {status_color}; font-weight: bold;">{status_text}</td>
                  </tr>
                </table>
              </div>
              
              {f'<div style="background-color: #dbeafe; padding: 15px; border-left: 4px solid #3b82f6; border-radius: 4px; margin: 20px 0;"><p style="margin: 0;"><strong>Note:</strong> {remark}</p></div>' if remark else ''}
              
              <p>Best Regards,<br/><strong>Tikhat Foods Team</strong></p>
            </div>
          </body>
        </html>
        """
        
        sg = SendGridAPIClient(SENDGRID_API_KEY)
        message = Mail(
            from_email=SENDGRID_FROM_EMAIL,
            to_emails=email,
            subject=f"Deposit {status_text} – Tikhat Foods",
            html_content=html_content
        )

        if status == "approved":
            receipt_pdf_buffer = await generate_deposit_receipt_pdf(
                receipt_id=deposit_id,
                partner_name=name,
                partner_id=partner_id or deposit_id,
                plan_name=plan_name,
                payment_type="Partner On-boarding",
                payment_datetime=payment_datetime or datetime.now(),
                payment_mode=payment_mode,
                amount=amount
            )
            
            # Convert PDF to base64 for email attachment
            pdf_base64 = base64.b64encode(receipt_pdf_buffer.read()).decode()
            message.attachment = Attachment(
                file_content=FileContent(pdf_base64),
                file_type=FileType('application/pdf'),
                file_name=FileName(f'tikhat_receipt_{deposit_id}.pdf'),
                disposition=Disposition('attachment')
            )

        response = sg.send(message)
        return response.status_code in [200, 201, 202]

            
    except Exception as e:
        print(f"❌ Error sending deposit email with PDF: {str(e)}")
        return False


# ==================== ADMIN DEPOSIT CONTROLLERS ====================

async def approve_deposit_ctrl(
    deposit_id: str,
    payload: Any, # Expecting ApprovePayload or something with .remark
    current_admin: Dict,
) -> dict:
    """Approve a deposit and trigger referral reward if applicable"""
    deposit = await db.deposits.find_one({"id": deposit_id})
    if not deposit:
        raise HTTPException(status_code=404, detail="Deposit not found")

    if deposit.get("status") == "active":
        return {"message": "Deposit already approved", "depositId": deposit_id}

    plan = await db.plans.find_one({"id": deposit.get("planId")})
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    now = datetime.now(timezone.utc)

    # Update deposit status
    update_payload = {
        "$set": {
            "status": "active",
            "approvedAt": now,
            "approvedBy": current_admin.get("name"),
            "updatedAt": now
        }
    }
    
    remark = getattr(payload, 'remark', None)
    if remark:
        update_payload["$set"]["remark"] = remark

    await db.deposits.update_one({"id": deposit_id}, update_payload)

    # Credit wallet
    await db.wallets.update_one(
        {"userId": deposit["userId"]},
        {
            "$inc": {"capitalBalance": deposit["amount"]},
            "$set": {"updatedAt": now}
        }
    )

    # Create transaction record
    transaction = Transaction(
        userId=deposit["userId"],
        type="capital",
        direction="credit",
        amount=deposit["amount"],
        referenceType="deposit",
        referenceId=deposit_id,
        meta={
            "planId": deposit.get("planId"),
            "transactionId": deposit.get("transactionId"),
            "remark": remark or deposit.get("remark") or ""
        }
    )
    await db.transactions.insert_one(transaction.dict())

    # First deposit commission logic
    user = await db.users.find_one({"id": deposit["userId"]})
    if user:
        previous_approved_deposits = await db.deposits.count_documents({
            "userId": deposit["userId"],
            "status": "active",
            "id": {"$ne": deposit_id}
        })
        
        if previous_approved_deposits == 0 and user.get("referrerId"):
            try:
                # Handle both ObjectId string and standard string for referrerId
                referrer_id_str = user["referrerId"]
                referrer_query = {}
                if len(referrer_id_str) == 24:
                    referrer_query = {"_id": ObjectId(referrer_id_str)}
                else:
                    referrer_query = {"id": referrer_id_str}
                
                referrer = await db.users.find_one(referrer_query)
                
                if referrer:
                    commission = deposit["amount"] * 0.05
                    await db.wallets.update_one(
                        {"userId": referrer["id"]},
                        {
                            "$inc": {"networkBalance": commission},
                            "$set": {"updatedAt": now}
                        }
                    )
                    
                    referrer_transaction = Transaction(
                        userId=referrer["id"],
                        type="network",
                        direction="credit",
                        amount=commission,
                        referenceType="referral_commission",
                        referenceId=deposit_id,
                        meta={
                            "referredUserId": user["id"],
                            "referredUserName": user.get("name"),
                            "depositAmount": deposit["amount"],
                            "commissionRate": "5%",
                            "description": f"First deposit commission from {user.get('name', 'User')}"
                        }
                    )
                    await db.transactions.insert_one(referrer_transaction.dict())
            except Exception as e:
                print(f"Commission calculation error: {str(e)}")

    # MLM / Referral rewards
    await pay_referral_reward(deposit["userId"], plan["name"])

    # Audit log
    audit = AuditLog(
        adminId=current_admin.get("id"),
        adminName=current_admin.get("name"),
        action="approve_deposit",
        resourceType="deposit",
        resourceId=deposit_id,
        changes={"status": "active", "remark": remark},
        timestamp=now
    )
    await db.audit_logs.insert_one(audit.model_dump())

    # Email
    email_sent = False
    if user and user.get("email"):
        email_sent = await send_deposit_status_email_with_pdf(
            email=user["email"],
            name=user.get("name", "User"),
            deposit_id=deposit_id,
            amount=deposit["amount"],
            plan_name=plan.get("name", "Investment Plan"),
            status="approved",
            transaction_id=deposit.get("transactionId"),
            remark=remark,
            payment_datetime=deposit.get("createdAt", now),
            payment_mode=deposit.get("paymentMode", "UPI"),
            partner_id=user.get("id")
        )
        
    # Phase 6: Admin Approve Notification via Service
    await notification_manager.notify_user(
        user_id=deposit["userId"],
        title="Deposit Approved",
        body=f"Your deposit of ₹{deposit['amount']:,.2f} has been approved.",
        type="deposit_status",
        link="/funds"
    )

    return {
        "message": "Deposit approved successfully",
        "depositId": deposit_id,
        "emailSent": email_sent
    }


async def reject_deposit_ctrl(
    deposit_id: str,
    payload: Any,
    current_admin: Dict,
) -> dict:
    """Reject a deposit request"""
    deposit = await db.deposits.find_one({"id": deposit_id})
    if not deposit:
        raise HTTPException(status_code=404, detail="Deposit not found")

    if deposit.get("status") in ["active", "rejected"]:
        raise HTTPException(status_code=400, detail=f"Deposit already {deposit['status']}")

    now = datetime.now(timezone.utc)
    remark = getattr(payload, 'remark', None)

    await db.deposits.update_one(
        {"id": deposit_id},
        {"$set": {
            "status": "rejected",
            "rejectedAt": now,
            "rejectedBy": current_admin.get("name"),
            "remark": remark
        }}
    )

    transaction = Transaction(
        userId=deposit['userId'],
        type="capital",
        direction="none",
        amount=deposit['amount'],
        referenceType="deposit_reject",
        referenceId=deposit_id,
        meta={"reason": remark or "Rejected by admin"}
    )
    await db.transactions.insert_one(transaction.dict())

    plan = await db.plans.find_one({"id": deposit.get("planId")})
    plan_name = plan.get("name", "Investment Plan") if plan else "Investment Plan"

    user = await db.users.find_one({"id": deposit["userId"]})
    email_sent = False
    if user and user.get("email"):
        email_sent = await send_deposit_status_email(
            email=user["email"],
            name=user.get("name", "User"),
            deposit_id=deposit_id,
            amount=deposit["amount"],
            plan_name=plan_name,
            status="rejected",
            transaction_id=deposit.get("transactionId"),
            remark=remark
        )

    # Notify user via WebSockets & FCM Push
    await notification_manager.notify_user(
        user_id=deposit["userId"],
        title="Deposit Rejected",
        body=f"Your deposit of ₹{deposit['amount']:,.2f} has been rejected.",
        type="deposit_status",
        link="/funds"
    )

    return {
        "message": "Deposit rejected successfully",
        "emailSent": email_sent
    }


async def bulk_approve_deposits_ctrl(
    approval_data: Any, # BulkApproval
    current_admin: Dict
) -> dict:
    """Bulk approve or reject deposits"""
    count = 0
    
    # Extract items to process
    items_to_process = []
    if hasattr(approval_data, 'items') and approval_data.items:
        items_to_process = approval_data.items
    elif hasattr(approval_data, 'ids') and approval_data.ids:
        # Fallback to ids with common remark
        from models.deposit_models import BulkApprovalItem
        items_to_process = [BulkApprovalItem(id=id, remark=approval_data.remark) for id in approval_data.ids]
    
    for item in items_to_process:
        deposit_id = item.id
        try:
            if approval_data.approve:
                # Reuse individual controller for full logic
                res = await approve_deposit_ctrl(deposit_id, item, current_admin)
                if "message" in res and "approved" in res["message"].lower():
                    count += 1
            else:
                # Reject logic
                res = await reject_deposit_ctrl(deposit_id, item, current_admin)
                if "message" in res and "rejected" in res["message"].lower():
                    count += 1
        except Exception as e:
            print(f"Bulk processing error for deposit {deposit_id}: {str(e)}")

    return {"message": f"Bulk deposits {'approved' if approval_data.approve else 'rejected'} for {count} requests"}



async def send_deposit_notification_email(
    deposit_id: str,
    custom_message: str = None
) -> dict:
    """Send email notification for a specific deposit (Manually triggered from UI)"""
    
    deposit = await db.deposits.find_one({"id": deposit_id})
    if not deposit:
        raise HTTPException(status_code=404, detail="Deposit not found")
    
    user = await db.users.find_one({"id": deposit['userId']})
    if not user or not user.get('email'):
        raise HTTPException(status_code=400, detail="User email not found")
    
    plan = await db.plans.find_one({"id": deposit.get('planId')})
    plan_name = plan.get('name') if plan else 'Investment Plan'
    
    # Get createdBy info
    created_by = deposit.get('createdBy', {})
    created_by_name = created_by.get('adminName', 'Admin') if isinstance(created_by, dict) else 'Admin'
    
    # Format lock-in end date
    lock_in_end = deposit.get('lockInEndDate')
    if isinstance(lock_in_end, datetime):
        lock_in_end_str = lock_in_end.strftime('%d %b %Y')
    else:
        lock_in_end_str = str(lock_in_end) if lock_in_end else 'N/A'
    
    # Use existing PDF status email helper for consistency if approved
    if deposit.status == 'active':
        email_sent = await send_deposit_status_email_with_pdf(
            email=user["email"],
            name=user.get("name", "User"),
            deposit_id=deposit_id,
            amount=deposit["amount"],
            plan_name=plan_name,
            status="approved",
            transaction_id=deposit.get("transactionId"),
            remark=custom_message or deposit.get("adminRemark"),
            payment_datetime=deposit.get("createdAt"),
            payment_mode=deposit.get("paymentMode", "UPI"),
            partner_id=user.get("id")
        )
    else:
        # Just standard notification
        email_sent = await send_deposit_status_email(
            email=user["email"],
            name=user.get("name", "User"),
            deposit_id=deposit_id,
            amount=deposit["amount"],
            plan_name=plan_name,
            status=deposit.status,
            transaction_id=deposit.get("transactionId"),
            remark=custom_message or deposit.get("adminRemark")
        )
    
    return {
        "success": email_sent,
        "message": f"Email sent successfully to {user['email']}" if email_sent else "Failed to send email",
        "recipientEmail": user['email']
    }

