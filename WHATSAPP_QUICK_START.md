# WhatsApp Alerts - Quick Start

## ⚡ **5-Minute Setup**

### **Step 1: Get Twilio Credentials (2 minutes)**

1. Sign up at [https://www.twilio.com/try-twilio](https://www.twilio.com/try-twilio)
2. Go to Dashboard → Copy your:
   - **Account SID**: `ACxxxxxxxx...`
   - **Auth Token**: Click "Show" and copy

### **Step 2: Join WhatsApp Sandbox (1 minute)**

1. In Twilio Console: **Messaging** → **Try it out** → **Send a WhatsApp message**
2. Send WhatsApp message to sandbox number (e.g., `+1 415 523 8886`):
   ```
   join <your-code>
   ```
3. Copy the sandbox number: `whatsapp:+14155238886`

### **Step 3: Configure .env (1 minute)**

Create or edit `.env` file:

```bash
# Twilio WhatsApp
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

### **Step 4: Test (1 minute)**

```bash
python test_whatsapp_alert.py
```

Enter your phone number when prompted (format: `+1234567890`)

✅ **Done!** Check your WhatsApp for the test message.

---

## 📋 **Environment Variables Needed**

```bash
# Required
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

# Optional (for automatic alerts)
PRIMARY_CONTACT_PHONE=+1234567890
```

---

## 🧪 **Test Commands**

### **Test WhatsApp Connection:**
```bash
python test_whatsapp_alert.py
```

### **Test Full System with Alert:**
```bash
python test_video1_full_detail.py
```

---

## ⚠️ **Common Issues**

| Issue | Solution |
|-------|----------|
| "WhatsApp client not configured" | Add credentials to `.env` file |
| "Authentication Error" | Check Account SID and Auth Token |
| "Message not received" | Join WhatsApp sandbox first |
| Phone number format error | Use E.164 format: `+1234567890` |

---

## 📱 **Phone Number Format**

✅ **Correct:**
- `+14155551234` (US)
- `+919876543210` (India)
- `+447700900123` (UK)

❌ **Incorrect:**
- `4155551234` (missing +)
- `+1 (415) 555-1234` (has spaces/parentheses)
- `+1-415-555-1234` (has dashes)

---

## 🎯 **Next Steps**

Once WhatsApp is working:

1. ✅ Test with real incident detection
2. ✅ Add multiple contacts
3. ✅ Customize alert messages
4. ✅ Set up Email alerts (SendGrid)
5. ✅ Deploy to production

---

**Full Guide:** See `WHATSAPP_SETUP_GUIDE.md` for detailed instructions.
