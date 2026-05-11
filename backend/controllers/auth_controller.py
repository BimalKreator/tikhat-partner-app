import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from models.user_models import UserLogin, UserCreate, UserResponse, User, PasswordReset, SendOTPRequest, VerifyOTPRequest, LoginOTPRequest, VerifyLoginOTPRequest
from utils.utils import verify_password, create_jwt_token, serialize_doc, JWT_EXPIRATION_DAYS, hash_password
from config.config import db
from datetime import datetime, timezone
import uuid
from services.otp_service import OTPService, send_referral_notification_email, send_registration_email, send_admin_registration_notification

async def send_login_otp(login_data: LoginOTPRequest):
    """Step 1: Validate credentials and send OTP for login"""
    
    # Verify email and password
    user = await db.users.find_one({"email": login_data.email})
    if not user or not verify_password(login_data.password, user["passwordHash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Check if user status is restricted
    status_value = user.get("status", "approved")
    if status_value in ["pending", "rejected", "suspended"]:
        raise HTTPException(
            status_code=403,
            detail=f"Your account is {status_value}. Access denied."
        )

    # Check if user is active
    if "active" in user and user["active"] is False:
        raise HTTPException(
            status_code=403,
            detail="Your account is frozen. Please contact Admin or Customer Care."
        )

    # Get phone number from user
    phone = user.get("phone")
    if not phone:
        raise HTTPException(status_code=400, detail="Phone number not found for this account")
    
    # Generate OTP
    otp = OTPService.generate_otp()
    print(f"Generated Login OTP for {login_data.email} / {phone}: {otp}")
    
    # Save OTP to database
    await OTPService.save_otp(
        email=login_data.email,
        phone=phone,
        otp=otp,
        verification_type="login"
    )
    
    # Send OTP via email
    email_sent = await OTPService.send_email_otp(
        email=login_data.email,
        otp=otp,
        name=user.get("name", "User")
    )
    
    # Send OTP via SMS
    sms_sent = await OTPService.send_sms_otp(
        phone=phone,
        otp=otp
    )
    
    # If BOTH fail, raise error
    if not email_sent and not sms_sent:
        raise HTTPException(
            status_code=500, 
            detail="Failed to send OTP via both email and SMS. Please try again."
        )
    
    # Mask phone number for security
    masked_phone = f"******{phone[-4:]}" if len(phone) > 4 else "****"
    
    # Create success message
    if email_sent and sms_sent:
        message = f"OTP sent successfully to your email and phone number ending in {masked_phone}"
    elif email_sent:
        message = f"OTP sent successfully to your email (SMS delivery failed, but you can proceed)"
    else:
        message = f"OTP sent successfully to your phone number ending in {masked_phone} (Email delivery failed, but you can proceed)"
    
    return {
        "message": message,
        "success": True,
        "emailSent": email_sent,
        "smsSent": sms_sent,
        "maskedPhone": masked_phone,
        "email": login_data.email  # Return email for next step
    }


async def verify_login_otp(verify_data: VerifyLoginOTPRequest):
    """Step 2: Verify OTP and complete login"""
    
    # Verify OTP
    is_valid = await OTPService.verify_otp(
        email=verify_data.email,
        otp=verify_data.otp,
        verification_type="login"
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    
    # Get user data
    user = await db.users.find_one({"email": verify_data.email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Generate token
    token = create_jwt_token(str(user.get("id") or user.get("_id")), user.get("role", "user"))
    user_data = serialize_doc(user)

    # Send response with cookie
    response = JSONResponse(content={
        "message": "Login successful",
        "user": user_data,
        "access_token": token,
    })

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=True,
        samesite="None",
        max_age=JWT_EXPIRATION_DAYS * 24 * 60 * 60,
        path="/"
    )

    return response


async def login(login_data: UserLogin):
    """Original login function - kept for backward compatibility or admin use"""
    
    user = await db.users.find_one({"email": login_data.email})
    if not user or not verify_password(login_data.password, user["passwordHash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Check if user status is restricted
    status_value = user.get("status", "approved")
    if status_value in ["pending", "rejected", "suspended"]:
        raise HTTPException(
            status_code=403,
            detail=f"Your account is {status_value}. Access denied."
        )

    # Check if user is active
    if "active" in user and user["active"] is False:
        raise HTTPException(
            status_code=403,
            detail="Your account is frozen. Please contact Admin or Customer Care."
        )

    # Generate token
    token = create_jwt_token(str(user.get("id") or user.get("_id")), user.get("role", "user"))
    user_data = serialize_doc(user)

    # Send response with cookie
    response = JSONResponse(content={
        "message": "Login successful",
        "user": user_data,
        "access_token": token,
    })

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=True,
        samesite="None",
        max_age=JWT_EXPIRATION_DAYS * 24 * 60 * 60,
        path="/"
    )

    return response





# async def login(login_data: UserLogin):
#     """Login user"""

#     user = await db.users.find_one({"email": login_data.email})
#     if not user or not verify_password(login_data.password, user["passwordHash"]):
#         raise HTTPException(status_code=401, detail="Invalid email or password")

#     # Check if user status is restricted
#     status_value = user.get("status", "approved")
#     if status_value in ["pending", "rejected", "suspended"]:
#         raise HTTPException(
#             status_code=403,
#             detail=f"Your account is {status_value}. Access denied."
#         )

#     # Check if user is active
#     if "active" in user and user["active"] is False:
#         raise HTTPException(
#             status_code=403,
#             detail="Your account is frozen. Please contact Admin or Customer Care."
#         )

#     # Generate token
#     token = create_jwt_token(str(user.get("id") or user.get("_id")), user.get("role", "user"))
#     user_data = serialize_doc(user)

#     # Send response WITH CROSS-DOMAIN COOKIE
#     response = JSONResponse(content={
#         "message": "Login successful",
#         "user": user_data,
#         "access_token": token,
#     })

#     response.set_cookie(
#         key="access_token",
#         value=token,
#         httponly=True,
#         secure=True,        # REQUIRED for HTTPS (Render)
#         samesite="None",    # REQUIRED for cross-domain cookies (Vercel <-> Render)
#         max_age=JWT_EXPIRATION_DAYS * 24 * 60 * 60,
#         path="/"
#     )

#     return response


# async def register(user_data: UserCreate):
#     """Register a new user aligned with UserResponse model + login behavior"""

#     # Email check
#     if await db.users.find_one({"email": user_data.email}):
#         raise HTTPException(status_code=400, detail="Email already registered")

#     # Phone check
#     if await db.users.find_one({"phone": user_data.phone}):
#         raise HTTPException(status_code=400, detail="Phone number already registered")

#     # Referral logic
#     referrer_id_str = None
#     if user_data.referralCode:
#         ref_code = str(user_data.referralCode).strip()
#         referrer = await db.users.find_one({"phone": ref_code})

#         if not referrer:
#             raise HTTPException(status_code=400, detail="Invalid referral code")

#         referrer_oid = referrer.get("_id")
#         referrer_id_str = str(referrer_oid)

#         count = await db.users.count_documents({"referrerId": referrer_id_str})
#         if count >= 5:
#             raise HTTPException(status_code=400, detail="Referrer max limit reached (5)")

#     # Required defaults (based on your UserResponse model)
#     now = datetime.utcnow()
#     uuid_str = str(uuid.uuid4())
#     user_doc = {
#         "name": user_data.name,
#         "email": user_data.email,
#         "phone": user_data.phone,
#         "passwordHash": hash_password(user_data.password),

#         # Your model-required fields:
#         "kycStatus": "not_submitted",
#         "referralCode": user_data.phone,      # your existing logic
#         "referrerId": referrer_id_str,
#         "role": "user",
#         "planTierBadge": None,
#         "createdAt": now,

#         # Your hidden logic:
#         "status": "pending",   # you told me this should be pending
#         "active": False,
#         "id": uuid_str
#     }

#     # Insert
#     result = await db.users.insert_one(user_doc)
#     user_doc["_id"] = result.inserted_id

#     # Create wallet
#     wallet_doc = {
#         "userId": str(result.inserted_id),
#         "balance": 0,
#         "currency": "INR",
#         "createdAt": now
#     }
#     await db.wallets.insert_one(wallet_doc)

#     # Token
#     #token = create_jwt_token(str(result.inserted_id), role="user")

#     # Serialize for response
#     user_resp = serialize_doc(user_doc)
#     user_resp.pop("passwordHash", None)

#     # Match strict model
#     user_resp["referrerId"] = user_resp.get("referrerId")
#     user_resp["planTierBadge"] = user_resp.get("planTierBadge")
#     user_resp["kycStatus"] = user_resp.get("kycStatus")
#     user_resp["createdAt"] = user_resp.get("createdAt")

#     # # Send response like login()
#     # response = JSONResponse(content={
#     #     "message": "User registered successfully",
#     #     "user": user_resp,
#     #     "access_token": token
#     # })

#     # response.set_cookie(
#     #     key="access_token",
#     #     value=token,
#     #     httponly=True,
#     #     secure=True,
#     #     samesite="None",
#     #     max_age=JWT_EXPIRATION_DAYS * 24 * 60 * 60,
#     #     path="/"
#     # )

#     # return response
#     return JSONResponse(
#     status_code=201,
#     content={
#         "success": True,
#         "message": "Registration successful. Your account is pending admin approval.",
#         "status": "pending",
#         "user": user_resp
#     }
# )


async def send_reset_otp(send_otp_data: SendOTPRequest):
    """Send OTP for password reset - automatically fetch phone from user collection"""
    # Find user by email and get their phone number
    user = await db.users.find_one({"email": send_otp_data.email})
    
    if not user:
        # Don't reveal if email exists for security
        return {
            "message": "If this email is registered, you will receive an OTP",
            "success": True,
            "emailSent": False,
            "smsSent": False,
            "maskedPhone": "****"
        }
    
    # Get phone number from user collection
    phone = user.get("phone")
    if not phone:
        raise HTTPException(status_code=400, detail="Phone number not found for this account")
    
    # Generate single OTP for both email and SMS
    otp = OTPService.generate_otp()
    print(f"Generated OTP for {send_otp_data.email} / {phone}: {otp}")
    # Save OTP to database
    await OTPService.save_otp(
        email=send_otp_data.email,
        phone=phone,
        otp=otp,
        verification_type=send_otp_data.verificationType
    )
    
    # Send OTP via email
    email_sent = await OTPService.send_email_otp(
        email=send_otp_data.email,
        otp=otp,
        name=user.get("name", "User")
    )
    
    # Send OTP via SMS
    sms_sent = await OTPService.send_sms_otp(
        phone=phone,
        otp=otp
    )
    
    # If BOTH fail, raise error. If at least ONE succeeds, proceed
    if not email_sent and not sms_sent:
        raise HTTPException(
            status_code=500, 
            detail="Failed to send OTP via both email and SMS. Please try again or contact support."
        )
    
    # Mask phone number for security (show last 4 digits)
    masked_phone = f"******{phone[-4:]}" if len(phone) > 4 else "****"
    
    # Create success message based on which channels succeeded
    if email_sent and sms_sent:
        message = f"OTP sent successfully to your email and phone number ending in {masked_phone}"
    elif email_sent:
        message = f"OTP sent successfully to your email (SMS delivery failed, but you can proceed)"
    else:  # only sms_sent
        message = f"OTP sent successfully to your phone number ending in {masked_phone} (Email delivery failed, but you can proceed)"
    
    return {
        "message": message,
        "success": True,
        "emailSent": email_sent,
        "smsSent": sms_sent,
        "maskedPhone": masked_phone
    }

async def verify_reset_otp(verify_data: VerifyOTPRequest):
    """Verify OTP for password reset - only email needed"""
    is_valid = await OTPService.verify_otp(
        email=verify_data.email,
        otp=verify_data.otp,
        verification_type=verify_data.verificationType
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP")
    
    return {
        "message": "OTP verified successfully",
        "success": True
    }

async def reset_password(reset_data: PasswordReset):
    # # 1. Verify OTP (ONLY PLACE)
    # is_valid = await OTPService.verify_otp(
    #     email=reset_data.email,
    #     otp=reset_data.otp,
    #     verification_type="password_reset"
    # )

    # if not is_valid:
    #     raise HTTPException(status_code=400, detail="Invalid or expired OTP")

    # 2. Find user
    user = await db.users.find_one({"email": reset_data.email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # 3. Update password
    await db.users.update_one(
        {"email": reset_data.email},
        {"$set": {"passwordHash": hash_password(reset_data.newPassword)}}
    )

    return {
        "success": True,
        "message": "Password reset successfully. You can now login."
    }

async def register(user_data: UserCreate):
    """Register a new user with email notifications"""

    # Email check
    if await db.users.find_one({"email": user_data.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    print("register: ",user_data)
    # Phone check
    if await db.users.find_one({"phone": user_data.phone}):
        raise HTTPException(status_code=400, detail="Phone number already registered")

    # Referral logic with ENHANCED LOOKUP
    referrer_id_str = None
    referrer_user = None
    
    if user_data.referralCode:
        ref_code = str(user_data.referralCode).strip()
        
        # FIRST: Try to find by phone
        referrer = await db.users.find_one({"phone": ref_code})
        
        # SECOND: If not found by phone, try by referralCode field
        if not referrer:
            referrer = await db.users.find_one({"referralCode": ref_code})
        
        if not referrer:
            raise HTTPException(status_code=400, detail="Invalid referral code")

        referrer_user = referrer  # Store for email notification
        referrer_oid = referrer.get("_id")
        referrer_id_str = str(referrer_oid)

        count = await db.users.count_documents({"referrerId": referrer_id_str})
        if count >= 5:
            raise HTTPException(status_code=400, detail="Referrer max limit reached (5)")

    # Required defaults
    now = datetime.utcnow()
    uuid_str = str(uuid.uuid4())
    user_doc = {
        "name": user_data.name,
        "email": user_data.email,
        "phone": user_data.phone,
        "passwordHash": hash_password(user_data.password),
        "kycStatus": "not_submitted",
        "referralCode": user_data.phone,
        "referrerId": referrer_id_str,
        "role": "user",
        "planTierBadge": None,
        "createdAt": now,
        "status": "pending",
        "active": False,
        "id": uuid_str
    }

    # Insert user
    result = await db.users.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id

    # Create wallet
    wallet_doc = {
        "userId": str(result.inserted_id),
        "balance": 0,
        "currency": "INR",
        "createdAt": now
    }
    await db.wallets.insert_one(wallet_doc)

    # Send registration email to new user
    new_user_email_sent = await send_registration_email(
        email=user_data.email,
        name=user_data.name,
        user_id=uuid_str,
        phone=user_data.phone,
        referral_code=user_data.phone,
        tai_id=user_doc.get("taiId")  # Will be None if not set
    )

    # Send referral notification to referrer (if exists)
    referrer_email_sent = False
    if referrer_user:
        referrer_email_sent = await send_referral_notification_email(
            referrer_email=referrer_user.get("email"),
            referrer_name=referrer_user.get("name", "Partner"),
            new_user_name=user_data.name,
            new_user_phone=user_data.phone,
            referrer_referral_code=referrer_user.get("referralCode", referrer_user.get("phone"))
        )

    # Fetch all admins to notify
    admin_cursor = db.users.find({"role": "admin"}, {"email": 1})
    admin_emails = [admin["email"] for admin in await admin_cursor.to_list(length=100) if admin.get("email")]
    
    # Fallback to default admin email if none found in DB
    if not admin_emails:
        default_admin = os.environ.get("ADMIN_EMAIL", "partner@tikhat.in")
        admin_emails = [default_admin]

    # Send admin notification email
    admin_notification_sent = await send_admin_registration_notification(
        new_user_name=user_data.name,
        new_user_email=user_data.email,
        new_user_phone=user_data.phone,
        referral_code=user_data.phone,
        admin_emails=admin_emails,
        referrer_name=referrer_user.get("name") if referrer_user else None
    )

    # Serialize for response
    user_resp = serialize_doc(user_doc)
    user_resp.pop("passwordHash", None)
    user_resp["referrerId"] = user_resp.get("referrerId")
    user_resp["planTierBadge"] = user_resp.get("planTierBadge")
    user_resp["kycStatus"] = user_resp.get("kycStatus")
    user_resp["createdAt"] = user_resp.get("createdAt")

    return JSONResponse(
        status_code=201,
        content={
            "success": True,
            "message": "Registration successful. Your account is pending admin approval.",
            "status": "pending",
            "user": user_resp,
            "emailNotifications": {
                "newUserEmailSent": new_user_email_sent,
                "referrerEmailSent": referrer_email_sent,
                "adminNotificationSent": admin_notification_sent
            }
        }
    )



