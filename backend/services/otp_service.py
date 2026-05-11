
import random
import string
from datetime import datetime, timezone, timedelta
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from config.config import twilio_client, db


class OTPService:

    @staticmethod
    def generate_otp(length: int = 6) -> str:
        return ''.join(random.choices(string.digits, k=length))

    # ------------------------
    # SMS OTP (Twilio)
    # ------------------------
    @staticmethod
    async def send_sms_otp(phone: str, otp: str) -> bool:
        if not twilio_client:
            print("⚠️ Twilio not configured")
            return False

        try:
            if not phone.startswith("+"):
                phone = f"+91{phone}" if len(phone) == 10 else f"+{phone}"

            twilio_phone = os.environ.get("TWILIO_PHONE_NUMBER")
            if not twilio_phone:
                print("⚠️ TWILIO_PHONE_NUMBER missing")
                return False

            message = twilio_client.messages.create(
                body=f"Your Tikhat Foods OTP is {otp}. Valid for 10 minutes.",
                from_=twilio_phone,
                to=phone
            )

            print(f"✅ SMS sent: {message.sid}")
            return True

        except Exception as e:
            print(f"❌ SMS failed: {e}")
            return False

    # ------------------------
    # EMAIL OTP (SendGrid)
    # ------------------------
    @staticmethod
    async def send_email_otp(email: str, otp: str, name: str = "User") -> bool:
        try:
            api_key = os.environ.get("SENDGRID_API_KEY")
            from_email = os.environ.get("SENDGRID_FROM_EMAIL")

            if not api_key or not from_email:
                print("⚠️ SendGrid not configured")
                return False

            html = f"""
            <html>
              <body style="font-family: Arial;">
                <h2>OTP Verification</h2>
                <p>Hi {name},</p>
                <p>Your verification code is:</p>
                <h1 style="letter-spacing:6px; color:#007bff;">{otp}</h1>
                <p><strong>Valid for 10 minutes.</strong></p>
                <p style="color:red;">Do not share this code with anyone.</p>
                <p>— Tikhat Foods Team</p>
              </body>
            </html>
            """

            message = Mail(
                from_email=f"Tikhat Foods <{from_email}>",
                to_emails=email,
                subject="Tikhat Foods – OTP Verification",
                html_content=html
            )

            sg = SendGridAPIClient(api_key)
            response = sg.send(message)

            if response.status_code == 202:
                print(f"✅ OTP email sent to {email}")
                return True

            print(f"❌ SendGrid failed: {response.status_code}")
            return False

        except Exception as e:
            print(f"❌ Email OTP failed: {e}")
            return False

    # ------------------------
    # DB OPERATIONS
    # ------------------------
    @staticmethod
    async def save_otp(email: str, phone: str, otp: str, verification_type: str) -> bool:
        try:
            expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

            # Delete any existing OTPs for this email and verification type
            deleted = await db.otps.delete_many({
                "email": email,
                "verificationType": verification_type
            })
            print(f"🗑️ Deleted {deleted.deleted_count} old OTPs for {email}")

            # Insert new OTP
            result = await db.otps.insert_one({
                "email": email,
                "phone": phone,
                "otp": otp,
                "verificationType": verification_type,
                "expiresAt": expires_at,
                "isUsed": False,
                "createdAt": datetime.now(timezone.utc)
            })

            print(f"💾 Saved OTP to DB:")
            print(f"   Email: {email}")
            print(f"   OTP: {otp}")
            print(f"   Type: {verification_type}")
            print(f"   Expires: {expires_at}")
            print(f"   ID: {result.inserted_id}")

            return True

        except Exception as e:
            print(f"❌ Save OTP failed: {e}")
            return False

    @staticmethod
    async def verify_otp(email: str, otp: str, verification_type: str) -> bool:
        """Verify OTP from database - only email needed"""
        try:
            print(f"🔍 Attempting to verify OTP:")
            print(f"   Email: {email}")
            print(f"   OTP: {otp}")
            print(f"   Type: {verification_type}")

            # First, let's see all OTPs for this email
            all_otps = await db.otps.find({
                "email": email,
                "verificationType": verification_type
            }).to_list(length=10)
            
            print(f"📋 Found {len(all_otps)} OTP(s) for this email and type:")
            for idx, record in enumerate(all_otps):
                print(f"   {idx+1}. OTP: {record.get('otp')}, Used: {record.get('isUsed')}, Expires: {record.get('expiresAt')}")

            # Now find the exact match
            otp_record = await db.otps.find_one({
                "email": email,
                "otp": otp,
                "verificationType": verification_type,
                "isUsed": False
            })
            
            if not otp_record:
                print(f"❌ OTP not found or already used for {email}")
                return False
            
            # Check if expired - handle both timezone-aware and naive datetimes
            expires_at = otp_record["expiresAt"]
            current_time = datetime.now(timezone.utc)
            
            # Make expires_at timezone-aware if it's naive
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            
            print(f"⏰ Time check:")
            print(f"   Current: {current_time}")
            print(f"   Expires: {expires_at}")
            print(f"   Valid: {expires_at > current_time}")
            
            if expires_at < current_time:
                print(f"❌ OTP expired (expired at: {expires_at}, current: {current_time})")
                return False
            
            # Mark as used
            await db.otps.update_one(
                {"_id": otp_record["_id"]},
                {"$set": {"isUsed": True}}
            )
            
            print(f"✅ OTP verified for {email}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to verify OTP: {e}")
            import traceback
            traceback.print_exc()
            return False

    @staticmethod
    async def cleanup_expired_otps():
        """Clean up expired OTPs from database"""
        try:
            result = await db.otps.delete_many({
                "expiresAt": {"$lt": datetime.now(timezone.utc)}
            })
            print(f"🧹 Cleaned up {result.deleted_count} expired OTPs")
            return result.deleted_count
        except Exception as e:
            print(f"❌ Cleanup failed: {e}")
            return 0

# import random
# import string
# from datetime import datetime, timezone, timedelta
# from typing import Optional
# from config.config import twilio_client, TWILIO_VERIFY_SERVICE_SID, db
# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart
# import os

# class OTPService:
    
#     @staticmethod
#     def generate_otp(length: int = 6) -> str:
#         """Generate a random OTP"""
#         return ''.join(random.choices(string.digits, k=length))
    
#     @staticmethod
#     async def send_sms_otp(phone: str, otp: str) -> bool:
#         """Send OTP via SMS using Twilio"""
#         if not twilio_client:
#             print("⚠️ Twilio not configured, skipping SMS")
#             return False
        
#         try:
#             # Format phone number - ensure it starts with +91 for India
#             if not phone.startswith('+'):
#                 phone = f'+91{phone}' if len(phone) == 10 else f'+{phone}'
            
#             twilio_phone = os.environ.get("TWILIO_PHONE_NUMBER")
#             if not twilio_phone:
#                 print("⚠️ TWILIO_PHONE_NUMBER not configured")
#                 return False
            
#             # Validate Twilio phone format
#             if not twilio_phone.startswith('+'):
#                 print(f"⚠️ TWILIO_PHONE_NUMBER must start with + (country code)")
#                 return False
            
#             print(f"📱 Sending SMS from {twilio_phone} to {phone}")
            
#             message = twilio_client.messages.create(
#                 body=f"Your Tikhat Foods verification code is: {otp}. Valid for 10 minutes. Do not share this code with anyone.",
#                 from_=twilio_phone,
#                 to=phone
#             )
#             print(f"✅ SMS sent successfully to {phone}: {message.sid}")
#             return True
#         except Exception as e:
#             print(f"❌ Failed to send SMS to {phone}: {e}")
#             return False
    
#     @staticmethod
#     async def send_email_otp(email: str, otp: str, name: str = "User") -> bool:
#         """Send OTP via Email"""
#         try:
#             # Email configuration - use environment variables
#             smtp_server = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
#             smtp_port = int(os.environ.get("SMTP_PORT", 587))
#             smtp_email = os.environ.get("SMTP_EMAIL")
#             smtp_password = os.environ.get("SMTP_PASSWORD")
            
#             if not smtp_email or not smtp_password:
#                 print("⚠️ Email credentials not configured")
#                 return False
            
#             # Create message
#             msg = MIMEMultipart('alternative')
#             msg['Subject'] = "Tikhat Foods - Password Reset OTP"
#             msg['From'] = f"Tikhat Foods <{smtp_email}>"
#             msg['To'] = email
            
#             # HTML email body
#             html = f"""
#             <html>
#               <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
#                 <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
#                   <h2 style="color: #4F46E5;">Password Reset Request</h2>
#                   <p>Hi {name},</p>
#                   <p>You requested to reset your password. Use the OTP below to complete the process:</p>
#                   <div style="background-color: #f3f4f6; padding: 20px; text-align: center; border-radius: 5px; margin: 20px 0;">
#                     <h1 style="color: #4F46E5; font-size: 36px; margin: 0; letter-spacing: 5px;">{otp}</h1>
#                   </div>
#                   <p><strong>This OTP is valid for 10 minutes.</strong></p>
#                   <p style="color: #dc2626; font-weight: bold;">⚠️ Do not share this code with anyone.</p>
#                   <p>If you didn't request this, please ignore this email and ensure your account is secure.</p>
#                   <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
#                   <p style="font-size: 12px; color: #666;">
#                     Best regards,<br>
#                     Tikhat Foods Team
#                   </p>
#                 </div>
#               </body>
#             </html>
#             """
            
#             part = MIMEText(html, 'html')
#             msg.attach(part)
            
#             # Send email
#             with smtplib.SMTP(smtp_server, smtp_port) as server:
#                 server.starttls()
#                 server.login(smtp_email, smtp_password)
#                 server.send_message(msg)
            
#             print(f"✅ Email sent successfully to {email}")
#             return True
            
#         except Exception as e:
#             print(f"❌ Failed to send email to {email}: {e}")
#             return False
    
#     @staticmethod
#     async def save_otp(email: str, phone: str, otp: str, verification_type: str) -> bool:
#         """Save OTP to database"""
#         try:
#             expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
            
#             otp_record = {
#                 "email": email,
#                 "phone": phone,
#                 "otp": otp,
#                 "verificationType": verification_type,
#                 "expiresAt": expires_at,
#                 "isUsed": False,
#                 "createdAt": datetime.now(timezone.utc)
#             }
            
#             # Delete any existing OTPs for this email and type
#             await db.otps.delete_many({
#                 "email": email,
#                 "verificationType": verification_type
#             })
            
#             # Insert new OTP
#             await db.otps.insert_one(otp_record)
#             print(f"✅ OTP saved for {email} / {phone}")
#             return True
            
#         except Exception as e:
#             print(f"❌ Failed to save OTP: {e}")
#             return False

    # @staticmethod
    # async def verify_otp(email: str, otp: str, verification_type: str) -> bool:
        """Verify OTP from database - only email needed"""
        try:
            otp_record = await db.otps.find_one({
                "email": email,
                "otp": otp,
                "verificationType": verification_type,
                "isUsed": False
            })
            
            if not otp_record:
                print(f"❌ OTP not found or already used for {email}")
                return False
            
            # Check if expired - handle both timezone-aware and naive datetimes
            expires_at = otp_record["expiresAt"]
            current_time = datetime.now(timezone.utc)
            
            # Make expires_at timezone-aware if it's naive
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            
            if expires_at < current_time:
                print(f"❌ OTP expired (expired at: {expires_at}, current: {current_time})")
                return False
            
            # Mark as used
            await db.otps.update_one(
                {"_id": otp_record["_id"]},
                {"$set": {"isUsed": True}}
            )
            
            print(f"✅ OTP verified for {email}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to verify OTP: {e}")
            return False
    
#     @staticmethod
#     async def cleanup_expired_otps():
#         """Remove expired OTPs from database"""
#         try:
#             current_time = datetime.now(timezone.utc)
#             result = await db.otps.delete_many({
#                 "expiresAt": {"$lt": current_time}
#             })
#             print(f"🧹 Cleaned up {result.deleted_count} expired OTPs")
#             return result.deleted_count
#         except Exception as e:
#             print(f"❌ Failed to cleanup OTPs: {e}")
#             return 0


async def send_registration_email(
    email: str,
    name: str,
    user_id: str,
    phone: str,
    referral_code: str,
    tai_id: str = None
) -> bool:
    """Send registration confirmation email to new user"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("⚠️ SendGrid not configured")
            return False

        subject = "Welcome to Tikhat Foods – Registration Successful!"
        
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
              <h2 style="color: #2c5f2d;">🎉 Welcome to Tikhat Foods!</h2>
              <p>Hi {name},</p>
              <p>Thank you for registering with Tikhat Foods. Your account has been created successfully and is currently <strong>pending admin approval</strong>.</p>
              
              <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="color: #2c5f2d; margin-top: 0;">Your Account Details:</h3>
                <table style="width: 100%; border-collapse: collapse;">
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Name:</td>
                    <td style="padding: 8px 0; text-align: right;">{name}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Email:</td>
                    <td style="padding: 8px 0; text-align: right;">{email}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Phone:</td>
                    <td style="padding: 8px 0; text-align: right;">{phone}</td>
                  </tr>
                  {f'<tr><td style="padding: 8px 0; font-weight: bold;">Partner ID:</td><td style="padding: 8px 0; text-align: right; font-family: monospace; color: #2c5f2d; font-weight: bold;">{tai_id}</td></tr>' if tai_id else ''}
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Your Referral Code:</td>
                    <td style="padding: 8px 0; text-align: right; font-family: monospace; color: #ff9800; font-weight: bold; font-size: 16px;">{referral_code}</td>
                  </tr>
                </table>
              </div>
              
              <div style="background-color: #fff4e6; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ff9800;">
                <p style="margin: 0; color: #e65100;"><strong>⏳ Account Status: Pending Approval</strong></p>
                <p style="margin: 10px 0 0 0; font-size: 14px;">Your account is currently under review by our admin team. You'll receive another email once your account is approved.</p>
              </div>
              
              <div style="background-color: #e8f5e9; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p style="margin: 0; color: #2c5f2d;"><strong>🎁 Start Earning by Referring!</strong></p>
                <p style="margin: 10px 0 0 0; font-size: 14px;">Share your referral code <strong>{referral_code}</strong> with friends and family to earn rewards when they join Tikhat Foods.</p>
              </div>
              
              <p>If you have any questions, feel free to contact our support team at <a href="mailto:support@tikhat.in">support@tikhat.in</a></p>
              
              <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
              <p style="font-size: 12px; color: #666;">
                Best regards,<br>
                Tikhat Foods Team<br>
                📞 +91 91403 17009, 88409 97648<br>
                🌐 www.tikhat.in
              </p>
            </div>
          </body>
        </html>
        """

        message = Mail(
            from_email=f"Tikhat Foods <{from_email}>",
            to_emails=email,
            subject=subject,
            html_content=html
        )

        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        if response.status_code == 202:
            print(f"✅ Registration email sent to {email}")
            return True

        print(f"❌ SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"❌ Failed to send registration email: {e}")
        return False


async def send_referral_notification_email(
    referrer_email: str,
    referrer_name: str,
    new_user_name: str,
    new_user_phone: str,
    referrer_referral_code: str
) -> bool:
    """Send notification email to referrer when someone joins using their code"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("⚠️ SendGrid not configured")
            return False

        subject = "🎉 New Referral – Someone Joined Using Your Code!"
        
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
              <h2 style="color: #2c5f2d;">🎉 Congratulations {referrer_name}!</h2>
              <p>Great news! Someone has joined Tikhat Foods using your referral code.</p>
              
              <div style="background-color: #e8f5e9; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #2c5f2d;">
                <h3 style="color: #2c5f2d; margin-top: 0;">New Referral Details:</h3>
                <table style="width: 100%; border-collapse: collapse;">
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Name:</td>
                    <td style="padding: 8px 0; text-align: right;">{new_user_name}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Phone:</td>
                    <td style="padding: 8px 0; text-align: right;">{new_user_phone}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Joined Using Code:</td>
                    <td style="padding: 8px 0; text-align: right; font-family: monospace; color: #ff9800; font-weight: bold;">{referrer_referral_code}</td>
                  </tr>
                </table>
              </div>
              
              <div style="background-color: #fff4e6; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p style="margin: 0; color: #e65100;"><strong>💰 Earn Rewards!</strong></p>
                <p style="margin: 10px 0 0 0; font-size: 14px;">You'll receive your referral reward once the new user makes their first deposit and it gets approved.</p>
              </div>
              
              <div style="background-color: #e3f2fd; padding: 15px; border-radius: 5px; margin: 20px 0;">
                <p style="margin: 0; color: #1565c0;"><strong>📢 Keep Sharing!</strong></p>
                <p style="margin: 10px 0 0 0; font-size: 14px;">Continue sharing your referral code <strong>{referrer_referral_code}</strong> to earn more rewards. You can refer up to 5 people.</p>
              </div>
              
              <p>Thank you for helping Tikhat Foods grow!</p>
              
              <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
              <p style="font-size: 12px; color: #666;">
                Best regards,<br>
                Tikhat Foods Team<br>
                📞 +91 91403 17009, 88409 97648<br>
                🌐 www.tikhat.in
              </p>
            </div>
          </body>
        </html>
        """

        message = Mail(
            from_email=f"Tikhat Foods <{from_email}>",
            to_emails=referrer_email,
            subject=subject,
            html_content=html
        )

        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        if response.status_code == 202:
            print(f"✅ Referral notification sent to {referrer_email}")
            return True

        print(f"❌ SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"❌ Failed to send referral notification: {e}")
        return False


async def send_admin_registration_notification(
    new_user_name: str,
    new_user_email: str,
    new_user_phone: str,
    referral_code: str,
    admin_emails: list[str],
    referrer_name: str = None
) -> bool:
    """Send notification email to all admins when a new user registers"""
    try:
        api_key = os.environ.get("SENDGRID_API_KEY")
        from_email = os.environ.get("SENDGRID_FROM_EMAIL")

        if not api_key or not from_email:
            print("⚠️ SendGrid not configured")
            return False

        if not admin_emails:
            print("⚠️ No admin emails provided for notification")
            return False

        subject = "🔔 New User Registration - Action Required"
        
        html = f"""
        <html>
          <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px; border: 1px solid #ddd; border-radius: 10px;">
              <h2 style="color: #2c5f2d;">🔔 New User Registered!</h2>
              <p>Hello Admin,</p>
              <p>A new user has registered on Tikhat Foods and is waiting for approval.</p>
              
              <div style="background-color: #f3f4f6; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3 style="color: #2c5f2d; margin-top: 0;">New User Details:</h3>
                <table style="width: 100%; border-collapse: collapse;">
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Name:</td>
                    <td style="padding: 8px 0; text-align: right;">{new_user_name}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Email:</td>
                    <td style="padding: 8px 0; text-align: right;">{new_user_email}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Phone:</td>
                    <td style="padding: 8px 0; text-align: right;">{new_user_phone}</td>
                  </tr>
                  <tr>
                    <td style="padding: 8px 0; font-weight: bold;">Referral Code:</td>
                    <td style="padding: 8px 0; text-align: right; font-family: monospace; font-weight: bold;">{referral_code}</td>
                  </tr>
                  {f'<tr><td style="padding: 8px 0; font-weight: bold;">Referred By:</td><td style="padding: 8px 0; text-align: right;">{referrer_name}</td></tr>' if referrer_name else ''}
                </table>
              </div>
              
              <div style="background-color: #fff4e6; padding: 15px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #ff9800;">
                <p style="margin: 0; color: #e65100;"><strong>Status: Pending Approval</strong></p>
                <p style="margin: 10px 0 0 0; font-size: 14px;">Please log in to the admin panel to review and approve this user.</p>
              </div>
              
              <div style="text-align: center; margin-top: 30px;">
                <a href="https://tikhat-partner.vercel.app/admin" style="background-color: #2c5f2d; color: white; padding: 12px 25px; text-decoration: none; border-radius: 5px; font-weight: bold;">Go to Admin Panel</a>
              </div>
              
              <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
              <p style="font-size: 12px; color: #666;">
                Tikhat Foods Automation System<br>
                Date: {datetime.now().strftime("%B %d, %Y %H:%M:%S")}
              </p>
            </div>
          </body>
        </html>
        """

        message = Mail(
            from_email=f"Tikhat Foods <{from_email}>",
            to_emails=admin_emails,
            subject=subject,
            html_content=html
        )

        sg = SendGridAPIClient(api_key)
        response = sg.send(message)

        if response.status_code == 202:
            print(f"✅ Admin registration notification sent to {len(admin_emails)} admins")
            return True

        print(f"❌ SendGrid failed: {response.status_code}")
        return False

    except Exception as e:
        print(f"❌ Failed to send admin registration notification: {e}")
        return False

