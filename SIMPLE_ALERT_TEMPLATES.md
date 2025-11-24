# Simple WhatsApp Alert Templates

## 🎯 **Production-Ready Templates**

These templates are designed to work with WhatsApp Business API approval requirements.

---

## 📱 **Template 1: Critical Alert (Minimal)**

**Best for:** Immediate emergency notifications

```
🚨 CRITICAL ALERT

Fall detected
Time: [TIMESTAMP]
Severity: HIGH
Location: [LOCATION]

ACTION REQUIRED:
Call 911 immediately
Check on person now

ID: [INCIDENT_ID]
Guardian Gaze
```

**Character Count:** ~150 characters  
**Variables:** 3 (timestamp, location, incident_id)  
**Approval:** High chance (utility category)

---

## 📱 **Template 2: Standard Alert**

**Best for:** Regular incident notifications

```
⚠️ ALERT

[INCIDENT_TYPE] detected
Time: [TIMESTAMP]
Severity: [SCORE]/100

Action needed:
Check on person
Assess situation

ID: [INCIDENT_ID]
Guardian Gaze
```

**Character Count:** ~130 characters  
**Variables:** 4 (incident_type, timestamp, score, incident_id)  
**Approval:** High chance

---

## 📱 **Template 3: Ultra-Simple Alert**

**Best for:** Maximum approval chance

```
🚨 Fall Alert

[TIMESTAMP]
Severity: [LEVEL]

Check on person immediately

Guardian Gaze
ID: [INCIDENT_ID]
```

**Character Count:** ~80 characters  
**Variables:** 3 (timestamp, level, incident_id)  
**Approval:** Very high chance

---

## 🔧 **Implementation Examples**

### **Python Code (Sandbox - Current):**

```python
# Simple alert - works in sandbox
from datetime import datetime

def create_simple_alert(severity, location, incident_id):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if severity >= 90:
        level = "CRITICAL"
        emoji = "🚨"
    elif severity >= 70:
        level = "HIGH"
        emoji = "⚠️"
    else:
        level = "MODERATE"
        emoji = "⚡"
    
    message = f"""{emoji} {level} ALERT

Fall detected
Time: {timestamp}
Severity: {severity}/100
Location: {location}

ACTION REQUIRED:
Call emergency services
Check on person now

ID: {incident_id}
Guardian Gaze"""
    
    return message

# Usage
alert = create_simple_alert(
    severity=95,
    location="Living Room",
    incident_id="INC-20251113-175500"
)
```

### **Python Code (Production - With Template):**

```python
# Using approved template
from twilio.rest import Client
from datetime import datetime

def send_template_alert(severity, location, incident_id):
    client = Client(account_sid, auth_token)
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    level = "CRITICAL" if severity >= 90 else "HIGH"
    
    message = client.messages.create(
        from_='whatsapp:+14155238886',
        to='whatsapp:+919873471606',
        content_sid='HXxxxx',  # Your approved template SID
        content_variables={
            '1': timestamp,
            '2': str(severity),
            '3': location,
            '4': incident_id
        }
    )
    
    return message.sid
```

---

## 📊 **Template Comparison**

| Template | Length | Variables | Approval | Use Case |
|----------|--------|-----------|----------|----------|
| Critical | 150 chars | 3 | High | Emergency |
| Standard | 130 chars | 4 | High | Regular |
| Ultra-Simple | 80 chars | 3 | Very High | Guaranteed |

---

## 🎯 **Recommended Approach**

### **For Testing (Now):**
```python
# Use detailed messages in sandbox
message = """🚨 CRITICAL: SEVERE FALL DETECTED

⚠️ EMERGENCY - IMMEDIATE RESPONSE REQUIRED

Incident Details:
• Type: Fall (Uncontrolled)
• Severity: CRITICAL (100/100)
• Confidence: 95%
• Time: 2025-11-13 17:55:00

IMMEDIATE ACTIONS:
1. Call 911 NOW
2. Check on person
3. Do not move if injured

Guardian Gaze AI System"""
```

### **For Production (Later):**
```python
# Use simple approved template
message = """🚨 CRITICAL ALERT

Fall detected
Time: 2025-11-13 17:55
Severity: HIGH
Location: Living Room

ACTION REQUIRED:
Call 911 immediately
Check on person now

ID: INC-20251113-175500
Guardian Gaze"""
```

---

## 💡 **Key Insights**

### **What Works:**
✅ Short, clear messages (under 200 chars)  
✅ Minimal variables (3-5 max)  
✅ Clear call-to-action  
✅ Professional tone  
✅ Utility category  

### **What Doesn't Work:**
❌ Long detailed messages  
❌ Too many variables (>10)  
❌ Marketing language  
❌ Unclear purpose  
❌ Excessive formatting  

---

## 🚀 **Migration Strategy**

### **Phase 1: Testing (Current)**
- Use detailed custom messages
- Test all scenarios
- Refine content

### **Phase 2: Simplify**
- Create 2-3 simple templates
- Remove unnecessary details
- Focus on critical info

### **Phase 3: Submit**
- Submit templates for approval
- Wait 24-48 hours
- Make revisions if needed

### **Phase 4: Deploy**
- Switch to approved templates
- Monitor delivery rates
- Optimize based on feedback

---

## 📝 **Quick Template Builder**

### **Basic Structure:**
```
[EMOJI] [SEVERITY] ALERT

[INCIDENT_TYPE] detected
Time: [TIMESTAMP]
Severity: [SCORE]/100
Location: [LOCATION]

ACTION REQUIRED:
[ACTION_1]
[ACTION_2]

ID: [INCIDENT_ID]
Guardian Gaze
```

### **Fill in:**
- **EMOJI:** 🚨 (critical), ⚠️ (high), ⚡ (moderate)
- **SEVERITY:** CRITICAL, HIGH, MODERATE
- **INCIDENT_TYPE:** Fall, Medical Distress, Emergency
- **TIMESTAMP:** YYYY-MM-DD HH:MM
- **SCORE:** 0-100
- **LOCATION:** Room/Camera name
- **ACTION_1:** Call 911 / Check person
- **ACTION_2:** Do not move / Assess situation
- **INCIDENT_ID:** INC-YYYYMMDD-HHMMSS

---

## ✅ **Current Recommendation**

**For your testing right now:**

1. ✅ **Keep using detailed messages** - You're in sandbox, no restrictions
2. ✅ **Test thoroughly** - Try all scenarios
3. ✅ **Refine content** - See what works best
4. 📋 **Later:** Create simple templates for production

**Your current test messages are perfect for development!** When you move to production, we'll simplify them into approved templates.

---

**Bottom Line:** Sandbox = Full flexibility. Production = Need templates. You're good to test with detailed messages now! 🚀
