#!/usr/bin/env python3
"""
Simple test script to verify Gmail SMTP connection.
Run this to test your email configuration before deploying.
"""

import os
import smtplib
from dotenv import load_dotenv

load_dotenv()

def test_gmail_smtp():
    """Test SMTP connection"""
    smtp_server = os.getenv("EMAIL_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("EMAIL_PORT", 587))
    email_user = os.getenv("EMAIL_HOST_USER")
    email_password = os.getenv("EMAIL_HOST_PASSWORD")
    use_tls = os.getenv("EMAIL_USE_TLS", "True").lower() == "true"

    if not email_user or not email_password:
        print("❌ ERROR: EMAIL_HOST_USER or EMAIL_HOST_PASSWORD not set in .env file")
        return False

    try:
        print(f"🔄 Testing SMTP connection for {email_user}...")

        # Connect to SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        if use_tls:
            server.starttls()  # Secure connection

        # Login
        server.login(email_user, email_password)

        # If we get here without exception, connection is successful
        server.quit()

        print("✅ Gmail SMTP connection successful!")
        print("📧 Your email configuration is ready to send job notifications.")
        return True

    except smtplib.SMTPAuthenticationError:
        print("❌ ERROR: Gmail authentication failed.")
        print("   - Make sure 2-factor authentication is enabled on your Gmail account")
        print("   - Verify you're using an App Password (not your regular password)")
        print("   - Check that the app password is correct")
        return False

    except Exception as e:
        print(f"❌ ERROR: SMTP connection failed: {e}")
        print("   - Check your internet connection")
        print("   - Verify Gmail credentials")
        return False

if __name__ == "__main__":
    success = test_gmail_smtp()
    if success:
        print("\n🎉 Ready to deploy! Your Gmail SMTP is configured correctly.")
    else:
        print("\n⚠️  Please fix the email configuration before deploying.")
