# WhatsApp Message Templates Guide

## 📋 **Overview**

WhatsApp has different rules for sandbox vs production environments regarding message templates.

---

## 🧪 **Sandbox Environment (Testing)**

### **What You Can Do:**
- ✅ Send **any message** without pre-approval
- ✅ Use custom formatting (bold, italic, emojis)
- ✅ Send dynamic content (timestamps, incident IDs)
- ✅ No template restrictions
- ✅ Perfect for testing and development

### **Limitations:**
- ⚠️ Only works with numbers that joined the sandbox
- ⚠️ Sandbox number changes periodically
- ⚠️ Not suitable for production

### **Current Setup:**
Your current configuration is using the **sandbox**, so you can send any message format you want!

---

## 🏭 **Production Environment**

### **Template Requirements:**

For production WhatsApp Business API, you need **pre-approved templates** from Meta/WhatsApp.

### **Template Categories:**

1. **Utility Templates** (Recommended for Alerts)
   - Purpose: Important updates, alerts, notifications
   - Approval: Usually fast (24-48 hours)
   - Use case: Fall detection alerts, emergency notifications

2. **Authentication Templates**
   - Purpose: OTP, verification codes
   - Approval: Fast
   - Use case: Not applicable for Guardian Gaze

3. **Marketing Templates**
   - Purpose: Promotional messages
   - Approval: Stricter review
   - Use case: Not applicable for Guardian Gaze

---

## 🎯 **Recommended Templates for Guardian Gaze**

### **Template 1: Critical Fall Alert**

**Template Name:** `critical_fall_alert`  
**Category:** Utility  
**Language:** English

**Template Content:**
```
🚨 *CRITICAL ALERT*

Fall detected at {{1}}

*Severity:* {{2}}/100
*Confidence:* {{3}}%
*Location:* {{4}}

*IMMEDIATE ACTION REQUIRED:*
• Call emergency services
• Check on person immediately
• Do not move if injured

Alert ID: {{5}}
Guardian Gaze AI System
```

**Variables:**
1. `{{1}}` - Timestamp
2. `{{2}}` - Severity score
3. `{{3}}` - Confidence percentage
4. `{{4}}` - Location/camera name
5. `{{5}}` - Incident ID

---

### **Template 2: Major Incident Alert**

**Template Name:** `major_incident_alert`  
**Category:** Utility  
**Language:** English

**Template Content:**
```
⚠️ *URGENT ALERT*

{{1}} detected at {{2}}

*Severity:* {{3}}/100
*Status:* {{4}}

*Action Required:*
• Check on person
• Assess situation
• Contact if needed

Alert ID: {{5}}
Guardian Gaze
```

**Variables:**
1. `{{1}}` - Incident type (Fall, Medical Distress, etc.)
2. `{{2}}` - Timestamp
3. `{{3}}` - Severity score
4. `{{4}}` - Person status description
5. `{{5}}` - Incident ID

---

### **Template 3: Incident Update**

**Template Name:** `incident_update`  
**Category:** Utility  
**Language:** English

**Template Content:**
```
📊 *Incident Update*

Alert {{1}} - {{2}}

*Status:* {{3}}
*Time:* {{4}}

{{5}}

Guardian Gaze System
```

**Variables:**
1. `{{1}}` - Incident ID
2. `{{2}}` - Incident type
3. `{{3}}` - Current status
4. `{{4}}` - Timestamp
5. `{{5}}` - Additional details

---

## 🔧 **How to Create Templates**

### **Step 1: Access Meta Business Manager**

1. Go to: https://business.facebook.com/
2. Select your business account
3. Navigate to **WhatsApp Manager**

### **Step 2: Create Message Template**

1. Click **Message Templates**
2. Click **Create Template**
3. Fill in details:
   - Template name (lowercase, underscores only)
   - Category (select "Utility")
   - Language (English)

### **Step 3: Design Template**

1. Add header (optional): Text or emoji
2. Add body: Your message with variables `{{1}}`, `{{2}}`, etc.
3. Add footer (optional): System signature
4. Add buttons (optional): Call to action

### **Step 4: Submit for Approval**

1. Review template
2. Submit for Meta approval
3. Wait 24-48 hours for review
4. Once approved, you can use it

---

## 💻 **Using Templates in Code**

### **For Sandbox (Current Setup):**

```python
# No template needed - send any message
message = f"""🚨 CRITICAL: FALL DETECTED

Incident at {timestamp}
Severity: {severity}/100
Confidence: {confidence}%

IMMEDIATE ACTION REQUIRED
"""

await whatsapp.send(to=phone, message=message)
```

### **For Production (With Templates):**

```python
# Using approved template
from twilio.rest import Client

client = Client(account_sid, auth_token)

message = client.messages.create(
    from_='whatsapp:+14155238886',
    to='whatsapp:+919873471606',
    content_sid='HX1234567890abcdef',  # Template SID
    content_variables={
        '1': '2025-11-13 17:55:00',  # Timestamp
        '2': '95',                    # Severity
        '3': '92',                    # Confidence
        '4': 'Living Room Camera',   # Location
        '5': 'INC-20251113-175500'   # Incident ID
    }
)
```

---

## 📊 **Template Comparison**

| Feature | Sandbox | Production (Template) |
|---------|---------|----------------------|
| **Approval** | None needed | 24-48 hours |
| **Flexibility** | Full freedom | Fixed structure |
| **Dynamic Content** | Unlimited | Via variables only |
| **Formatting** | Any | Limited |
| **Emojis** | ✅ Yes | ✅ Yes (in template) |
| **Cost** | Free trial | Per conversation |
| **Reliability** | Testing only | Production-grade |

---

## 🎯 **Recommendations**

### **For Current Testing (Sandbox):**
✅ **Keep using custom messages**
- No templates needed
- Full flexibility
- Perfect for development
- Test all message variations

### **For Production Deployment:**
📋 **Create 2-3 templates:**
1. **Critical Alert** - For severe incidents (90-100 severity)
2. **Major Alert** - For significant incidents (70-89 severity)
3. **Update** - For status updates

### **Hybrid Approach:**
🔄 **Use both:**
- Templates for initial alerts (fast, reliable)
- Follow-up with detailed messages (within 24-hour window)

---

## 🚀 **Migration Path**

### **Phase 1: Development (Current)**
- Use sandbox with custom messages
- Test all scenarios
- Refine message content

### **Phase 2: Template Creation**
- Design 2-3 core templates
- Submit for approval
- Wait for Meta review

### **Phase 3: Production Deployment**
- Switch to approved templates
- Use template variables for dynamic content
- Monitor delivery rates

### **Phase 4: Optimization**
- Analyze which templates work best
- Create additional templates if needed
- Optimize for engagement

---

## 💡 **Best Practices**

### **Template Design:**
1. ✅ Keep it concise (under 1024 characters)
2. ✅ Use clear, actionable language
3. ✅ Include essential info only
4. ✅ Use variables for dynamic content
5. ✅ Add call-to-action buttons

### **Variable Usage:**
1. ✅ Limit to 10 variables per template
2. ✅ Use descriptive variable names
3. ✅ Validate variable content
4. ✅ Handle missing variables gracefully

### **Testing:**
1. ✅ Test all variable combinations
2. ✅ Verify formatting on different devices
3. ✅ Check character limits
4. ✅ Test with real phone numbers

---

## 📝 **Template Submission Checklist**

Before submitting templates for approval:

- [ ] Template name is lowercase with underscores
- [ ] Category is "Utility" (for alerts)
- [ ] Language is set correctly
- [ ] Message is clear and professional
- [ ] Variables are properly formatted `{{1}}`, `{{2}}`, etc.
- [ ] No prohibited content (spam, misleading info)
- [ ] Call-to-action is clear
- [ ] Tested in sandbox environment
- [ ] All use cases covered

---

## ⚠️ **Common Rejection Reasons**

Templates may be rejected if they:
- ❌ Contain misleading information
- ❌ Use marketing language in utility category
- ❌ Have unclear call-to-action
- ❌ Include prohibited content
- ❌ Are too generic or vague
- ❌ Don't match the selected category

---

## 🔍 **Current Status**

### **Your Setup:**
- **Environment:** Sandbox ✅
- **Templates Needed:** No (for testing)
- **Message Flexibility:** Full ✅
- **Approval Required:** No ✅

### **Recommendation:**
**Continue using sandbox with custom messages for now.** When you're ready for production:
1. Create 2-3 templates based on your tested messages
2. Submit for approval
3. Migrate to template-based system

---

## 📚 **Resources**

- [WhatsApp Business API Templates](https://developers.facebook.com/docs/whatsapp/message-templates)
- [Template Guidelines](https://developers.facebook.com/docs/whatsapp/message-templates/guidelines)
- [Twilio WhatsApp Templates](https://www.twilio.com/docs/whatsapp/tutorial/send-whatsapp-notification-messages-templates)
- [Meta Business Manager](https://business.facebook.com/)

---

**Summary:** For testing (sandbox), you have full flexibility with message content. For production, you'll need pre-approved templates with variables for dynamic content. Your current setup is perfect for development!
