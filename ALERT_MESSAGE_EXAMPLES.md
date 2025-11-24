# WhatsApp Alert Message Examples

## 📱 **Alert Message Templates**

These are the alert messages that will be sent via WhatsApp when incidents are detected.

---

## 🚨 **Test Alert 1: Basic Incident Alert**

**Scenario:** Testing WhatsApp connection with realistic fall alert

```
🚨 *URGENT: FALL INCIDENT DETECTED*

⚠️ *An elderly person has fallen and requires immediate attention!*

*Incident Details:*
• Type: Fall Detected
• Severity: MAJOR (85/100)
• Confidence: 92%
• Time: 2025-11-13 17:50:23
• Location: Living Room Camera

*Person Status:*
⚠️ Person lying on floor
⚠️ Uncontrolled fall detected
⚠️ No recovery attempt observed

*IMMEDIATE ACTIONS REQUIRED:*
🚨 Call emergency services (911) NOW
👤 Check on the person immediately
⚠️ Do NOT move if injury suspected
📞 Contact family members

*Technical Info:*
• Detection: 3 consecutive frames
• Processing: Real-time AI analysis
• Alert ID: TEST-175023

---
_Guardian Gaze AI Monitoring System_
_This is a test alert to verify the system is working_
```

---

## 🚨 **Test Alert 2: Critical Incident Alert**

**Scenario:** Severe fall with maximum severity (like video 7.mp4)

```
🚨 *CRITICAL: SEVERE FALL DETECTED*

⚠️⚠️⚠️ *EMERGENCY - IMMEDIATE RESPONSE REQUIRED* ⚠️⚠️⚠️

*Incident Summary:*
An elderly person has experienced a severe fall and is lying motionless on the floor. This is a critical situation requiring immediate medical attention.

*Incident Details:*
• Type: Fall (Uncontrolled)
• Severity: CRITICAL (100/100)
• Confidence: 95%
• Time: 2025-11-13 17:50:45
• Location: Living Room Camera
• Duration: Person on floor for 2+ seconds

*Person Status:*
🚨 Person lying motionless on floor
🚨 Uncontrolled fall detected
🚨 No recovery attempt observed
🚨 Prolonged ground contact

*IMMEDIATE ACTIONS - DO NOW:*
1️⃣ Call emergency services (911) IMMEDIATELY
2️⃣ Go to the person's location RIGHT NOW
3️⃣ Check consciousness and breathing
4️⃣ Do NOT move if injury suspected
5️⃣ Stay with person until help arrives
6️⃣ Contact family members immediately

*Medical Considerations:*
⚠️ Possible head trauma
⚠️ Potential fractures
⚠️ Risk of internal injuries
⚠️ Time-critical situation

*Technical Details:*
• Frames Analyzed: 28
• Detections: 8 consecutive frames
• Processing: Real-time AI analysis
• Alert ID: INC-20251113-175045
• System: Guardian Gaze AI v1.0

---
_🚨 This is a CRITICAL ALERT - Take immediate action_
_Guardian Gaze AI Monitoring System_
```

---

## 📊 **Alert Severity Levels**

### **MAJOR (80-89/100)**
- Significant fall detected
- Immediate attention required
- Call emergency services
- Example: Videos 1.mp4, 2.mp4

### **CRITICAL (90-100/100)**
- Severe fall with prolonged ground contact
- Emergency response required immediately
- Multiple risk factors present
- Example: Video 7.mp4

---

## 🎯 **Key Alert Components**

### **1. Urgency Indicators:**
- 🚨 Red alert emoji for critical situations
- ⚠️ Warning emoji for important information
- Bold text for critical sections

### **2. Incident Details:**
- Type of incident (Fall, Medical Distress, etc.)
- Severity score (0-100)
- Confidence level (%)
- Timestamp
- Location (camera/room)

### **3. Person Status:**
- Current condition
- Movement type (controlled/uncontrolled)
- Post-event behavior
- Duration on floor

### **4. Action Items:**
- Numbered list of immediate actions
- Clear, actionable steps
- Priority order
- Emergency contact information

### **5. Medical Considerations:**
- Potential injuries
- Risk factors
- Time-critical warnings

### **6. Technical Information:**
- Frames analyzed
- Detection count
- Alert ID for tracking
- System version

---

## 📱 **WhatsApp Formatting**

### **Supported Formatting:**
- `*Bold text*` → **Bold text**
- `_Italic text_` → _Italic text_
- `~Strikethrough~` → ~~Strikethrough~~
- Emojis: 🚨 ⚠️ 👤 📞 🏥 etc.
- Bullet points: •
- Numbered lists: 1️⃣ 2️⃣ 3️⃣

### **Best Practices:**
- ✅ Use emojis for visual impact
- ✅ Bold critical information
- ✅ Keep messages scannable
- ✅ Include clear action items
- ✅ Add technical details at bottom
- ✅ Include timestamp and alert ID

---

## 🔧 **Customization**

To customize alert messages, edit:
- `test_whatsapp_alert.py` - For testing
- `src/agents/synopsis_agent.py` - For production alerts
- `src/agents/reporting_agent.py` - For delivery logic

---

## 📋 **Testing Checklist**

Before going live, test that alerts include:

- [ ] Clear urgency level (URGENT/CRITICAL)
- [ ] Incident type and severity
- [ ] Current timestamp
- [ ] Location information
- [ ] Person status description
- [ ] Numbered action items
- [ ] Emergency contact instructions
- [ ] Medical considerations
- [ ] Technical details
- [ ] Alert ID for tracking
- [ ] System signature

---

## 🎯 **Production Alert Flow**

When a real incident is detected:

1. **Detection** → VLM analyzes video frames
2. **Qualification** → Severity scoring (0-100)
3. **Synopsis** → Alert message generation
4. **Reporting** → WhatsApp delivery
5. **Confirmation** → Delivery status logged

**Typical Response Time:** 2-5 seconds from detection to alert delivery

---

**Last Updated:** 2025-11-13  
**System:** Guardian Gaze v1.0  
**Alert Format:** WhatsApp Rich Text
