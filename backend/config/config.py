import os
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
from dotenv import load_dotenv

# Load .env only if it exists (local development)
ROOT_DIR = Path(__file__).parent.parent
dotenv_path = ROOT_DIR / ".env"

if dotenv_path.exists():
    load_dotenv(dotenv_path)  # Local dev
else:
    # On Render → use Environment Variables
    print("[WARNING] .env file not found - using Render environment variables.")

# ------------------------
# MongoDB Configuration
# ------------------------
mongo_url = os.environ.get("MONGO_URL", "").strip() or None

if not mongo_url:
    raise Exception("[ERROR] MONGO_URL is missing! Add it in Render Environment Variables.")

DB_NAME = os.environ.get("DB_NAME", "Tikhat_Foods").strip()

client = AsyncIOMotorClient(mongo_url)
db = client[DB_NAME]
print(f"Connected to MongoDB: {DB_NAME} - MongoDB connected successfully")
# ------------------------
# JWT Configuration
# ------------------------
JWT_SECRET = os.environ.get("JWT_SECRET", "change_this_secret_in_prod")
JWT_ALGORITHM = os.environ.get("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_DAYS = int(os.environ.get("JWT_EXPIRATION_DAYS", 30))

# ------------------------
# Email Configuration
# ------------------------
SMTP_SERVER: Optional[str] = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT: int = int(os.environ.get("SMTP_PORT", 587))
SMTP_EMAIL: Optional[str] = os.environ.get("SMTP_EMAIL")
SMTP_PASSWORD: Optional[str] = os.environ.get("SMTP_PASSWORD")

if SMTP_EMAIL and SMTP_PASSWORD:
    print(f"[OK] Email configured: {SMTP_EMAIL}")
else:
    print("[WARNING] Email credentials not found — Email notifications disabled")

# ------------------------
# Twilio Configuration
# ------------------------
TWILIO_ACCOUNT_SID: Optional[str] = os.environ.get("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN: Optional[str] = os.environ.get("TWILIO_AUTH_TOKEN")
TWILIO_VERIFY_SERVICE_SID: Optional[str] = os.environ.get("TWILIO_VERIFY_SERVICE_SID")
TWILIO_PHONE_NUMBER: Optional[str] = os.environ.get("TWILIO_PHONE_NUMBER")

twilio_client = None
if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
    try:
        from twilio.rest import Client as TwilioClient
        twilio_client = TwilioClient(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        print(f"[OK] Twilio client initialized successfully")
        if TWILIO_PHONE_NUMBER:
            print(f"[OK] Twilio phone number: {TWILIO_PHONE_NUMBER}")
        else:
            print("[WARNING] TWILIO_PHONE_NUMBER not set — SMS may not work")
    except Exception as e:
        print(f"[WARNING] Failed to initialize Twilio client: {e}")
else:
    print("[WARNING] Twilio credentials not found — SMS verification disabled")


# ------------------------
# Email Configuration (SendGrid)
# ------------------------
SENDGRID_API_KEY: Optional[str] = os.environ.get("SENDGRID_API_KEY")
SENDGRID_FROM_EMAIL: Optional[str] = os.environ.get("SENDGRID_FROM_EMAIL")

if SENDGRID_API_KEY and SENDGRID_FROM_EMAIL:
    print(f"[OK] SendGrid email configured: {SENDGRID_FROM_EMAIL}")
else:
    print("[WARNING] SendGrid email not configured — Email notifications disabled")


# ------------------------
# Cloudflare R2 Storage Configuration
# ------------------------
R2_ACCOUNT_ID: Optional[str] = os.environ.get("R2_ACCOUNT_ID", "").strip() or None
R2_ACCESS_KEY_ID: Optional[str] = os.environ.get("R2_ACCESS_KEY_ID", "").strip() or None
R2_SECRET_ACCESS_KEY: Optional[str] = os.environ.get("R2_SECRET_ACCESS_KEY", "").strip() or None
R2_BUCKET_NAME: Optional[str] = os.environ.get("R2_BUCKET_NAME", "").strip() or None
R2_PUBLIC_URL: Optional[str] = os.environ.get("R2_PUBLIC_URL", "").strip() or None
R2_PRESIGN_EXPIRY: int = int(os.environ.get("R2_PRESIGN_EXPIRY", "3600").strip())  # 1 hour default

if R2_ACCOUNT_ID and R2_ACCESS_KEY_ID and R2_SECRET_ACCESS_KEY and R2_BUCKET_NAME:
    print(f"[OK] Cloudflare R2 Storage configured: {R2_BUCKET_NAME}")
    if R2_PUBLIC_URL:
        print(f"[OK] R2 Public URL: {R2_PUBLIC_URL}")
else:
    print("[WARNING] Cloudflare R2 Storage not fully configured — Image uploads may not work")


