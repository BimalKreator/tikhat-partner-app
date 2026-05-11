from fastapi import FastAPI, APIRouter
from fastapi.security import HTTPBearer
from models.user_models import UserCreate, UserResponse, UserLogin, PasswordReset, SendOTPRequest, VerifyOTPRequest, LoginOTPRequest, VerifyLoginOTPRequest
from controllers.auth_controller import login, register, reset_password, send_reset_otp, verify_reset_otp, send_login_otp, verify_login_otp


api_router = APIRouter(prefix="/api")

# ==========================================
# OTP-BASED LOGIN (Primary Method)
# ==========================================

@api_router.post("/auth/send-login-otp")
async def send_login_otp_route(login_data: LoginOTPRequest):
    """Step 1: Validate credentials and send OTP"""
    return await send_login_otp(login_data)

@api_router.post("/auth/verify-login-otp")
async def verify_login_otp_route(verify_data: VerifyLoginOTPRequest):
    """Step 2: Verify OTP and complete login"""
    return await verify_login_otp(verify_data)

# ==========================================
# TRADITIONAL LOGIN (Backward Compatibility)
# ==========================================

@api_router.post("/auth/login")
async def login_route(login_data: UserLogin):
    """Direct login without OTP (for admin/special cases)"""
    return await login(login_data)

@api_router.post("/auth/register", response_model=UserResponse)
async def register_route(user_data: UserCreate):
    # Registration logic would go here
    return await register(user_data) 


# Send OTP for password reset
@api_router.post("/auth/send-reset-otp")
async def send_reset_otp_route(send_otp_data: SendOTPRequest):
    return await send_reset_otp(send_otp_data)

# Verify OTP
@api_router.post("/auth/verify-otp")
async def verify_otp_route(verify_data: VerifyOTPRequest):
    return await verify_reset_otp(verify_data)

# Reset password with OTP
@api_router.post("/auth/reset-password")
async def reset_password_route(reset_data: PasswordReset):
    return await reset_password(reset_data)

