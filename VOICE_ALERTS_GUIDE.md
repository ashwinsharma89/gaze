# Voice Call Alerts Guide

## 📞 **Overview**

Guardian Gaze can make automated voice calls to notify caregivers and family members when critical incidents are detected. This provides an additional layer of urgency for time-sensitive situations.

---

## ✅ **Already Configured**

Your Twilio account is already set up for voice calls (replace with your actual credentials):

- **Account SID:** ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
- **Auth Token:** ********************************
- **From Number:** +1XXXXXXXXXX (Your Twilio number)

---

## 🎯 **How Voice Alerts Work**

### **1. Incident Detection**
- Guardian Gaze detects a fall or medical emergency
- Severity is scored (0-100)

### **2. Alert Trigger**
- If severity ≥ 70: Voice call is initiated
- If severity ≥ 90: CRITICAL emergency call

### **3. Voice Call**
- Automated call to configured phone numbers
- Text-to-speech message with incident details
- Recipient can acknowledge by pressing any key

### **4. Call Content**
The voice call includes:
- Urgency level (CRITICAL/URGENT/ALERT)
- Incident type (Fall, Medical Distress, etc.)
- Severity score
- Location/camera name
- Timestamp
- Action instructions

---

## 📱 **Voice Call Message Examples**

### **CRITICAL Emergency (90-100 severity):**

```
CRITICAL EMERGENCY. This is Guardian Gaze AI monitoring system.

A Fall has been detected at Living Room Camera.

Severity level: 95 out of 100.

Time of incident: 2025-11-13 18:00:00.

Immediate action is required. Please check on the person immediately.

If this is a critical situation, call emergency services at 9 1 1.

Do not move the person if injury is suspected.

Press any key to acknowledge this alert.
```

### **URGENT Alert (70-89 severity):**

```
URGENT ALERT. This is Guardian Gaze AI monitoring system.

A Fall has been detected at Living Room Camera.

Severity level: 85 out of 100.

Time of incident: 2025-11-13 18:00:00.

Immediate action is required. Please check on the person immediately.

If this is a critical situation, call emergency services at 9 1 1.

Do not move the person if injury is suspected.

Press any key to acknowledge this alert.
```

---

## 🧪 **Testing Voice Alerts**

### **Step 1: Run Test Script**

```bash
python test_voice_alert.py
```

### **Step 2: Select Test Type**

**Option 1:** Basic voice call test (simple message)  
**Option 2:** Emergency call test (realistic incident)  
**Option 3:** Run both tests

### **Step 3: Enter Phone Number**

Enter the phone number to receive the test call:
- Format: E.164 (`+919873471606`)
- Must be verified in Twilio (trial account)

### **Step 4: Receive Call**

You'll receive an automated call with:
- Spoken message (text-to-speech)
- Prompt to press any key to acknowledge
- Thank you message

---

## ⚙️ **Configuration**

### **Environment Variables (.env):**

```bash
# Twilio Voice Configuration
TWILIO_ACCOUNT_SID=ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
TWILIO_AUTH_TOKEN=********************************
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX

# Contact Numbers
PRIMARY_CONTACT_PHONE=+1XXXXXXXXXX
SECONDARY_CONTACT_PHONE=+1XXXXXXXXXX
```

### **Voice Settings:**

```bash
# Voice Call Settings
ENABLE_VOICE_CALLS=true
VOICE_CALL_LANGUAGE=en-US
VOICE_CALL_VOICE=alice  # Options: alice, man, woman
```

---

## 🎨 **Customization**

### **Voice Options:**

Twilio supports multiple voices:
- `alice` - Female, clear (recommended)
- `man` - Male voice
- `woman` - Female voice
- `Polly.Joanna` - Amazon Polly voices
- `Google.en-US-Standard-A` - Google voices

### **Language Options:**

- `en-US` - English (US)
- `en-GB` - English (UK)
- `en-IN` - English (India)
- `es-ES` - Spanish
- `fr-FR` - French

### **Custom Messages:**

Edit `src/integrations/communication/voice_client.py`:

```python
async def make_emergency_call(
    self,
    to: str,
    incident_type: str,
    severity: int,
    location: str,
    timestamp: str
) -> bool:
    # Customize this message
    message = f"""
    Your custom emergency message here.
    
    Incident: {incident_type}
    Severity: {severity}/100
    Location: {location}
    Time: {timestamp}
    """
    
    return await self.make_call(to=to, message=message)
```

---

## 📊 **Multi-Channel Alerts**

Guardian Gaze can send alerts via multiple channels simultaneously:

### **Alert Priority:**

**CRITICAL (90-100):**
1. 📞 Voice call (immediate)
2. 📱 WhatsApp message
3. 📧 Email
4. 💬 SMS

**MAJOR (70-89):**
1. 📱 WhatsApp message
2. 📞 Voice call
3. 📧 Email

**MODERATE (40-69):**
1. 📱 WhatsApp message
2. 📧 Email

---

## 🔧 **Implementation in Reporting Agent**

The reporting agent automatically triggers voice calls:

```python
# In src/agents/reporting_agent.py
async def send_alerts(self, incident):
    if incident.severity >= 90:
        # CRITICAL - Call immediately
        await self.voice_client.make_emergency_call(
            to=primary_contact,
            incident_type=incident.type,
            severity=incident.severity,
            location=incident.location,
            timestamp=incident.timestamp
        )
    
    # Also send WhatsApp and Email
    await self.whatsapp_client.send(...)
    await self.email_client.send(...)
```

---

## ⚠️ **Trial Account Limitations**

### **Twilio Trial Account:**

- ✅ Can make calls to verified numbers
- ✅ $15.50 free credit (~500 minutes)
- ⚠️ Must verify recipient numbers first
- ⚠️ Calls include trial message prefix

### **Verify Phone Numbers:**

1. Go to [Twilio Console](https://console.twilio.com/)
2. Navigate to **Phone Numbers** → **Verified Caller IDs**
3. Click **Add a new number**
4. Enter phone number and verify via SMS/call

### **Upgrade to Production:**

For production use:
- Remove trial limitations
- Call any number
- No trial message prefix
- Pay-as-you-go pricing (~$0.013/min)

---

## 💰 **Pricing**

### **Voice Call Costs:**

**Trial Account:**
- $15.50 free credit
- ~500 minutes of calls

**Production Pricing (US):**
- Outbound calls: ~$0.013/minute
- Typical alert call: 30-60 seconds
- Cost per alert: ~$0.01-$0.02

**Example Monthly Cost:**
- 100 alerts/month × $0.015 = $1.50/month
- Very affordable for critical alerts

---

## 🧪 **Testing Checklist**

Before going live:

- [ ] Twilio credentials configured in .env
- [ ] Twilio phone number set (+19788181595)
- [ ] Recipient numbers verified (trial account)
- [ ] Test call received successfully
- [ ] Message is clear and understandable
- [ ] Acknowledgment prompt works
- [ ] Emergency call test completed
- [ ] Voice and language settings optimal

---

## 🚀 **Quick Start**

### **1. Test Voice Calls:**

```bash
python test_voice_alert.py
```

### **2. Select Option:**

Choose `1` for basic test or `2` for emergency simulation

### **3. Enter Phone Number:**

```
+919873471606
```

### **4. Receive Call:**

Answer the call and listen to the message

### **5. Acknowledge:**

Press any key when prompted

---

## 📋 **Call Flow**

```
1. Guardian Gaze detects incident
   ↓
2. Severity scored (0-100)
   ↓
3. If severity ≥ 70: Trigger voice call
   ↓
4. Twilio initiates call to recipient
   ↓
5. Recipient answers
   ↓
6. Text-to-speech message plays
   ↓
7. Prompt for acknowledgment
   ↓
8. Recipient presses key
   ↓
9. Thank you message
   ↓
10. Call ends
```

---

## 🔍 **Troubleshooting**

### **Issue: "Phone number not verified"**

**Solution:**
- Verify the number in Twilio Console
- Go to **Phone Numbers** → **Verified Caller IDs**
- Add and verify the recipient number

### **Issue: "Insufficient funds"**

**Solution:**
- Check Twilio account balance
- Add credits or upgrade to paid account

### **Issue: "Call not received"**

**Solution:**
- Check recipient number format (E.164)
- Verify number is verified in Twilio
- Check Twilio Console logs for errors
- Ensure phone has signal/is not in DND mode

### **Issue: "Message unclear or garbled"**

**Solution:**
- Try different voice (alice, man, woman)
- Adjust message text (simpler language)
- Check language setting (en-US)

---

## 📚 **Additional Resources**

- [Twilio Voice API](https://www.twilio.com/docs/voice)
- [TwiML Reference](https://www.twilio.com/docs/voice/twiml)
- [Text-to-Speech](https://www.twilio.com/docs/voice/twiml/say)
- [Voice Pricing](https://www.twilio.com/voice/pricing)

---

## ✅ **Summary**

Voice alerts provide an immediate, attention-grabbing notification method for critical incidents. Combined with WhatsApp and email, you have a comprehensive multi-channel alert system.

**Your voice alert system is ready to test!** 📞

Run `python test_voice_alert.py` to get started.
