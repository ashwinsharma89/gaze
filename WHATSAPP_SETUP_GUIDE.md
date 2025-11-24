# WhatsApp Alert Setup Guide

## 🎯 **Overview**

This guide will help you set up WhatsApp alerts for Guardian Gaze using the Twilio WhatsApp API. When an incident is detected, the system will automatically send WhatsApp messages with incident details and visual evidence.

---

## 📋 **Prerequisites**

- Twilio account (free trial available)
- WhatsApp-enabled phone number
- Guardian Gaze system installed

---

## 🚀 **Step 1: Create Twilio Account**

### **1.1 Sign Up for Twilio**

1. Go to [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)
2. Click "Sign up" and create a free account
3. Verify your email and phone number
4. Complete the onboarding questionnaire

### **1.2 Get Your Credentials**

Once logged in to the Twilio Console:

1. Navigate to **Dashboard** → **Account Info**
2. Copy your credentials:
   - **Account SID**: `ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   - **Auth Token**: Click "Show" and copy the token

**⚠️ IMPORTANT:** Keep these credentials secure! Never commit them to version control.

---

## 📱 **Step 2: Set Up WhatsApp Sandbox**

Twilio provides a WhatsApp Sandbox for testing before getting a production number.

### **2.1 Access WhatsApp Sandbox**

1. In Twilio Console, go to **Messaging** → **Try it out** → **Send a WhatsApp message**
2. You'll see a sandbox number like: `+1 415 523 8886`
3. You'll see a join code like: `join <your-code>`

### **2.2 Join the Sandbox**

1. Open WhatsApp on your phone
2. Send a message to the sandbox number: `join <your-code>`
3. You'll receive a confirmation message
4. Your number is now connected to the sandbox!

**Example:**
```
To: +1 415 523 8886
Message: join happy-tiger
```

### **2.3 Get Sandbox Number**

In the Twilio Console, you'll see:
- **Sandbox Number**: `whatsapp:+14155238886` (example)

Copy this number - you'll need it for configuration.

---

## ⚙️ **Step 3: Configure Guardian Gaze**

### **3.1 Update .env File**

1. Open or create `.env` file in your Guardian Gaze root directory
2. Add your Twilio credentials:

```bash
# Twilio WhatsApp Configuration
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

**Replace with your actual values:**
- `TWILIO_ACCOUNT_SID`: Your Account SID from Step 1.2
- `TWILIO_AUTH_TOKEN`: Your Auth Token from Step 1.2
- `TWILIO_WHATSAPP_NUMBER`: Your sandbox number from Step 2.3

### **3.2 Add Contact Information**

Add the phone number(s) that should receive alerts:

```bash
# Contact Configuration
PRIMARY_CONTACT_PHONE=+1234567890  # Your phone number (E.164 format)
SECONDARY_CONTACT_PHONE=+0987654321  # Optional second contact
```

**⚠️ Phone Number Format:**
- Must be in E.164 format: `+[country code][number]`
- Example: `+14155551234` (US), `+919876543210` (India)
- No spaces, dashes, or parentheses

---

## 🧪 **Step 4: Test WhatsApp Alerts**

### **4.1 Create Test Script**

Create `test_whatsapp_alert.py`:

```python
"""
Test WhatsApp alert functionality.
"""

import asyncio
from src.integrations.communication.whatsapp_client import WhatsAppClient
from src.config import settings


async def test_whatsapp():
    """Test sending a WhatsApp message."""
    
    print("=" * 70)
    print("WHATSAPP ALERT TEST")
    print("=" * 70)
    print()
    
    # Initialize WhatsApp client
    whatsapp = WhatsAppClient()
    
    # Check if credentials are configured
    if not whatsapp.client:
        print("❌ WhatsApp client not configured!")
        print()
        print("Please set the following in your .env file:")
        print("  - TWILIO_ACCOUNT_SID")
        print("  - TWILIO_AUTH_TOKEN")
        print("  - TWILIO_WHATSAPP_NUMBER")
        return
    
    print(f"✅ WhatsApp client initialized")
    print(f"   From: {settings.twilio_whatsapp_number}")
    print()
    
    # Test message
    to_number = "+1234567890"  # Replace with your phone number
    message = """
🚨 *Guardian Gaze Alert - TEST*

This is a test WhatsApp alert from Guardian Gaze.

*Incident Type:* Fall Detection Test
*Severity:* Test
*Confidence:* 100%

If you received this message, WhatsApp alerts are working correctly! ✅

_This is a test message. No action required._
"""
    
    print(f"📱 Sending test message to: {to_number}")
    print()
    
    # Send message
    success = await whatsapp.send(
        to=to_number,
        message=message
    )
    
    if success:
        print("✅ WhatsApp message sent successfully!")
        print()
        print("Check your WhatsApp to confirm receipt.")
    else:
        print("❌ Failed to send WhatsApp message")
        print()
        print("Check the error logs above for details.")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_whatsapp())
```

### **4.2 Update Test Phone Number**

Edit the test script and replace `+1234567890` with your actual phone number (the one you used to join the sandbox).

### **4.3 Run the Test**

```bash
python test_whatsapp_alert.py
```

**Expected Output:**
```
======================================================================
WHATSAPP ALERT TEST
======================================================================

✅ WhatsApp client initialized
   From: whatsapp:+14155238886

📱 Sending test message to: +1234567890

✅ WhatsApp message sent successfully!

Check your WhatsApp to confirm receipt.

======================================================================
```

### **4.4 Verify Receipt**

Check your WhatsApp - you should receive the test message within a few seconds!

---

## 🎨 **Step 5: Customize Alert Messages**

### **5.1 Message Templates**

The system uses templates for different incident types. Check `src/agents/synopsis_agent.py` for customization.

**Example Fall Alert:**
```
🚨 *FALL DETECTED - MAJOR SEVERITY*

*Incident Details:*
• Type: Fall
• Severity: 90/100 (MAJOR)
• Confidence: 95%
• Time: 2025-11-13 17:30:45

*Location:* Living Room Camera

*Immediate Actions Required:*
🚨 Call emergency services (911) immediately
👤 Check on the individual in person RIGHT NOW
⚠️ Do not move the person if injury is suspected

_Sent by Guardian Gaze AI Monitoring System_
```

### **5.2 Add Media (Images)**

WhatsApp supports sending images with alerts. The system can attach frame captures:

```python
# In synopsis_agent.py or reporting_agent.py
await whatsapp.send(
    to=contact.phone,
    message=alert_message,
    media=["https://your-server.com/frames/incident_123.jpg"]  # Frame URL
)
```

---

## 🔧 **Step 6: Production Setup**

### **6.1 Get Production WhatsApp Number**

For production use, you need an approved WhatsApp Business number:

1. In Twilio Console, go to **Messaging** → **Senders** → **WhatsApp senders**
2. Click "Request to enable your Twilio number for WhatsApp"
3. Follow the approval process (requires business verification)
4. Update `.env` with your production number

**Note:** Sandbox is fine for testing, but production requires an approved number.

### **6.2 Update Configuration**

```bash
# Production WhatsApp Number
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155551234  # Your approved number
```

---

## 📊 **Step 7: Test with Real Incident**

### **7.1 Run Full System Test**

Test with a fall detection video:

```bash
python test_video1_full_detail.py
```

This will:
1. Process video 1.mp4 (contains a fall)
2. Detect the fall incident
3. Generate qualification report
4. Send WhatsApp alert automatically

### **7.2 Verify Alert Content**

Check that the WhatsApp message includes:
- ✅ Incident type and severity
- ✅ Confidence score
- ✅ Timestamp
- ✅ Recommended actions
- ✅ Clear formatting

---

## 🔍 **Troubleshooting**

### **Issue: "WhatsApp client initialized without credentials"**

**Solution:**
- Check that `.env` file exists in project root
- Verify `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` are set
- Restart the application after updating `.env`

### **Issue: "Authentication Error - invalid username"**

**Solution:**
- Verify Account SID starts with `AC`
- Check Auth Token is correct (no extra spaces)
- Regenerate Auth Token in Twilio Console if needed

### **Issue: "Unable to create record"**

**Solution:**
- Verify WhatsApp number format: `whatsapp:+14155238886`
- Ensure recipient number is in E.164 format: `+1234567890`
- Confirm recipient has joined the sandbox (for testing)

### **Issue: "Message not received"**

**Solution:**
- Verify you joined the sandbox with the correct code
- Check recipient number is correct
- Look for error messages in Twilio Console logs
- Try sending from Twilio Console directly to test

### **Issue: "Dry-run mode" message**

**Solution:**
- This means credentials are not configured
- Set `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` in `.env`
- Restart the application

---

## 💰 **Pricing Information**

### **Free Trial:**
- $15.50 trial credit
- ~500 WhatsApp messages (conversation-based pricing)
- Sandbox testing is free

### **Production Pricing:**
- **Business-initiated conversations:** $0.005 - $0.04 per conversation
- **User-initiated conversations:** Free for 24 hours
- See [Twilio WhatsApp Pricing](https://www.twilio.com/whatsapp/pricing) for details

---

## 📚 **Additional Resources**

### **Twilio Documentation:**
- [WhatsApp API Overview](https://www.twilio.com/docs/whatsapp)
- [WhatsApp Sandbox](https://www.twilio.com/docs/whatsapp/sandbox)
- [Message Templates](https://www.twilio.com/docs/whatsapp/tutorial/send-whatsapp-notification-messages-templates)

### **Guardian Gaze Files:**
- `src/integrations/communication/whatsapp_client.py` - WhatsApp client implementation
- `src/agents/reporting_agent.py` - Alert sending logic
- `src/config/settings.py` - Configuration settings

---

## ✅ **Quick Checklist**

Before going live, verify:

- [ ] Twilio account created
- [ ] Account SID and Auth Token obtained
- [ ] WhatsApp sandbox joined (or production number approved)
- [ ] `.env` file configured with credentials
- [ ] Contact phone numbers added in E.164 format
- [ ] Test message sent and received successfully
- [ ] Full system test completed with incident detection
- [ ] Alert messages are clear and actionable

---

## 🎉 **Success!**

Once you complete these steps, your Guardian Gaze system will automatically send WhatsApp alerts when incidents are detected!

**Next Steps:**
- Set up Email alerts (SendGrid)
- Configure SMS alerts (Twilio SMS)
- Add multiple contacts
- Customize alert templates

---

**Need Help?**
- Check Twilio Console logs for detailed error messages
- Review Guardian Gaze logs in `logs/` directory
- Test with sandbox before production deployment
