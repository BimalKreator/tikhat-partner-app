# Gmail SMTP Setup Guide for OTP System

## Error You're Seeing:
```
(535, b'5.7.8 Username and Password not accepted.')
```
This means Gmail is rejecting your login credentials.

## Solution: Use Gmail App Password

### Step 1: Enable 2-Factor Authentication
1. Go to your Google Account: https://myaccount.google.com/
2. Click on **Security** in the left sidebar
3. Under "Signing in to Google", click **2-Step Verification**
4. Follow the setup process to enable 2FA

### Step 2: Create App Password
1. After enabling 2FA, go back to **Security** settings
2. Under "Signing in to Google", click **App passwords**
3. Select:
   - **App**: Mail
   - **Device**: Other (Custom name) → Type: "Tikhat Foods OTP"
4. Click **Generate**
5. Copy the 16-character password (e.g., `abcd efgh ijkl mnop`)

### Step 3: Update Your .env File
```bash
# Email Configuration (for Gmail)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_EMAIL=your-email@gmail.com          # Your Gmail address
SMTP_PASSWORD=abcdefghijklmnop           # 16-char App Password (no spaces)
```

⚠️ **Important**: 
- Use the App Password (16 characters, remove spaces)
- NOT your regular Gmail password
- Keep this password secure and never commit to Git

---

## Alternative: Use Other Email Providers

### Option 1: Outlook/Hotmail
```bash
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_EMAIL=your-email@outlook.com
SMTP_PASSWORD=your-password
```

### Option 2: SendGrid (Recommended for Production)
```bash
SMTP_SERVER=smtp.sendgrid.net
SMTP_PORT=587
SMTP_EMAIL=apikey
SMTP_PASSWORD=your-sendgrid-api-key
```

### Option 3: AWS SES
```bash
SMTP_SERVER=email-smtp.ap-south-1.amazonaws.com
SMTP_PORT=587
SMTP_EMAIL=your-aws-smtp-username
SMTP_PASSWORD=your-aws-smtp-password
```

---

## Testing Email Configuration

Create a test file `test_email.py`:

```python
import smtplib
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv

load_dotenv()

def test_email():
    smtp_server = os.environ.get("SMTP_SERVER")
    smtp_port = int(os.environ.get("SMTP_PORT", 587))
    smtp_email = os.environ.get("SMTP_EMAIL")
    smtp_password = os.environ.get("SMTP_PASSWORD")
    
    print(f"Testing email with: {smtp_email}")
    
    try:
        msg = MIMEText("This is a test email from Tikhat Foods OTP system")
        msg['Subject'] = "Test Email"
        msg['From'] = smtp_email
        msg['To'] = smtp_email  # Send to yourself
        
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_email, smtp_password)
            server.send_message(msg)
        
        print("✅ Email sent successfully!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

if __name__ == "__main__":
    test_email()
```

Run: `python test_email.py`

---

## Twilio SMS Setup

Add to your `.env`:
```bash
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_VERIFY_SERVICE_SID=VAxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+1234567890  # Your Twilio phone number
```

Get these from: https://console.twilio.com/

---

## Current Behavior (After Update)

✅ **Email succeeds, SMS fails** → Process continues with email OTP
✅ **SMS succeeds, Email fails** → Process continues with SMS OTP  
✅ **Both succeed** → Best case, user gets OTP on both
❌ **Both fail** → Shows error: "Failed to send OTP via both email and SMS"

---

## For Development (Skip Email/SMS)

If you want to test without setting up email/SMS, you can:

1. Check the console logs for the OTP:
   ```
   Generated OTP for admin@tikhat.com: 995518
   ```

2. Use that OTP in your frontend

This is fine for development but MUST be removed in production!
