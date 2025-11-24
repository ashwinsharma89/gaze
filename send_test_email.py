"""
Simple script to send test email to nxt24.exhilarators.blr@gmail.com
This uses a basic SMTP approach that works without API keys.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# Email configuration
TO_EMAIL = "nxt24.exhilarators.blr@gmail.com"
FROM_EMAIL = "guardiangaze@example.com"  # Placeholder sender
SUBJECT = "🚨 Guardian Gaze Alert: Fall Detected"

# Create email content
email_body = f"""
🚨 GUARDIAN GAZE EMERGENCY ALERT

Incident Details:
- Type: Fall
- Severity: 85/100
- Location: Living Room Camera - Manyata Tech Park H2
- Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Recommended Actions:
1. Check the monitoring dashboard immediately
2. Review incident evidence snapshots
3. Contact emergency services if required
4. Dispatch response team to location

🏥 Nearest Hospital:
Columbia Asia Hospital - Hebbal
📍 Kirloskar Business Park, Hebbal, Bangalore
📞 080-6821 5000
🚗 Distance: 2.5 km (8-10 minutes)

⚠️ Emergency Contacts:
Emergency Services: 112
Ambulance: 108
Primary Contact: +919873471606
Secondary Contact: +919488154007

---
This is an automated alert from Guardian Gaze AI Monitoring System.
For assistance, contact the control center immediately.
"""

print("=" * 70)
print("GUARDIAN GAZE - EMAIL ALERT")
print("=" * 70)
print()
print(f"To: {TO_EMAIL}")
print(f"Subject: {SUBJECT}")
print()
print("Email Content:")
print("-" * 70)
print(email_body)
print("-" * 70)
print()
print("⚠️ NOTE: Automatic email sending requires SMTP configuration")
print()
print("OPTIONS TO SEND THIS EMAIL:")
print()
print("1. MANUAL COPY-PASTE:")
print("   - Copy the email content above")
print("   - Open your email client (Gmail, Outlook, etc.)")
print("   - Paste and send to: nxt24.exhilarators.blr@gmail.com")
print()
print("2. USE GMAIL SMTP (Requires Gmail account):")
print("   - Get Gmail App Password from Google Account settings")
print("   - Add to .env file:")
print("     GMAIL_USER=your_email@gmail.com")
print("     GMAIL_APP_PASSWORD=your_app_password")
print("   - Run this script again")
print()
print("3. USE SENDGRID API:")
print("   - Sign up at https://sendgrid.com")
print("   - Get API key")
print("   - Add to .env file:")
print("     SENDGRID_API_KEY=your_api_key")
print()
print("=" * 70)
print()

# Try to send if credentials are available
try:
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    gmail_user = os.getenv("GMAIL_USER")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    
    if gmail_user and gmail_password:
        print("📧 Gmail credentials found! Attempting to send...")
        
        # Create message
        message = MIMEMultipart()
        message["From"] = gmail_user
        message["To"] = TO_EMAIL
        message["Subject"] = SUBJECT
        
        # Add body
        message.attach(MIMEText(email_body, "plain"))
        
        # Send email
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(gmail_user, gmail_password)
            server.send_message(message)
        
        print(f"✅ Email sent successfully to {TO_EMAIL}!")
        print()
    else:
        print("ℹ️ No Gmail credentials found in .env file")
        print("   Email content is displayed above for manual sending")
        print()
        
except Exception as e:
    print(f"❌ Error: {str(e)}")
    print("   Email content is displayed above for manual sending")
    print()
