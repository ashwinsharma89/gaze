# Guardian Gaze Control System Guide

## 🎯 **Overview**

The Guardian Gaze Control System is a comprehensive incident management system that handles severe fall incidents (severity > 70) with:

1. **Evidence Capture** - Automatic snapshot capture for proof
2. **Operator Alerts** - Multi-channel notifications to control center
3. **Emergency Response** - Coordination with emergency services

---

## 📸 **Evidence Capture System**

### **Purpose:**
Automatically captures visual evidence during fall incidents for:
- Incident verification
- Medical assessment
- Legal documentation
- System improvement

### **How It Works:**

```
Fall Detected
    ↓
Capture 3 Snapshots
    ↓
Gap: 0.3 seconds between each
    ↓
Save to logs/snips/{incident_id}/
    ↓
Create incident log
    ↓
Generate evidence summary
```

### **Evidence Files:**

For each incident, the system creates:

```
logs/snips/{incident_id}/
├── snapshot_1_TIMESTAMP_frameXXX.jpg
├── snapshot_2_TIMESTAMP_frameXXX.jpg
├── snapshot_3_TIMESTAMP_frameXXX.jpg
├── incident_log.txt
└── evidence_summary.txt
```

### **Incident Log Contents:**

```
INCIDENT EVIDENCE LOG
======================================================================

Incident ID: {uuid}
Timestamp: 2025-11-13 19:00:00
Video: tests/fixtures/videos/1.mp4
Fall Detected At: 2.50s
FPS: 30
Total Frames: 150

EVIDENCE SNAPSHOTS:
----------------------------------------------------------------------

Snapshot 1:
  File: snapshot_1_20251113_190000_frame75.jpg
  Frame: 75
  Time: 2.50s
  Gap from fall: 0.00s

Snapshot 2:
  File: snapshot_2_20251113_190000_frame84.jpg
  Frame: 84
  Time: 2.80s
  Gap from fall: 0.30s

Snapshot 3:
  File: snapshot_3_20251113_190000_frame93.jpg
  Frame: 93
  Time: 3.10s
  Gap from fall: 0.60s

======================================================================
Total Snapshots Captured: 3
Evidence Directory: logs/snips/{incident_id}

This evidence serves as proof of the detected fall incident.
```

---

## 🚨 **Control Center System**

### **Purpose:**
Manages severe incidents (severity > 70) with immediate operator intervention and emergency response coordination.

### **Trigger Conditions:**

| Severity | Action |
|----------|--------|
| 0-40 | Regular alerts only |
| 41-70 | Voice calls + regular alerts |
| **71-89** | **Control Center activated** |
| **90-100** | **Control Center + Emergency Services** |

### **Control Center Response:**

When severity > 70:

```
1. Evidence Capture (3 snapshots)
    ↓
2. Operator Alarm Alerts
   • Voice calls (immediate)
   • WhatsApp (rich details)
   • Email (with evidence)
    ↓
3. Emergency Services (if severity ≥ 90)
   • Ambulance notification
   • Location details
   • Situation briefing
```

---

## 👥 **Operator Contacts**

### **Control Center Operators:**

**Operator 1:**
- Name: Control Center Operator 1
- Phone: +919873471606
- WhatsApp: +919873471606
- Email: operator1@guardiangaze.com

**Operator 2:**
- Name: Control Center Operator 2
- Phone: +919488154007
- WhatsApp: +919488154007
- Email: operator2@guardiangaze.com

---

## 📍 **Emergency Location**

### **Facility Details:**

**Primary Location:**
- Address: Manyata Tech Park, H2 Building, Bangalore
- Coordinates: 13.0358° N, 77.6208° E

**Emergency Services:**
- Emergency (Police/Fire/Ambulance): 112
- Ambulance Direct: 108

---

## 📱 **Operator Alert Messages**

### **Voice Call:**

```
URGENT ALERT. This is Guardian Gaze AI monitoring system.

A Fall has been detected at Living Room Camera, 
Manyata Tech Park H2 Building.

Severity level: 85 out of 100.

Time of incident: 2025-11-13 19:00:00.

This is a control center alert. Immediate operator action is required.

Please review the incident in your dashboard and dispatch response team 
to Manyata Tech Park H2 Building.

If critical, call emergency services at 1 1 2.

Press any key to acknowledge this alert.
```

### **WhatsApp Alert:**

```
🚨 *CONTROL CENTER ALERT*

⚠️⚠️⚠️ *SEVERE INCIDENT DETECTED* ⚠️⚠️⚠️

*OPERATOR ACTION REQUIRED*

*Incident Details:*
• Type: FALL
• Severity: 85/100 (SEVERE)
• Location: Living Room Camera
• Facility: Manyata Tech Park, H2 Building
• Time: 2025-11-13 19:00:00

*Person Status:*
⚠️ Person lying motionless on floor
⚠️ Uncontrolled fall movement detected
⚠️ No recovery attempt after 3 seconds

*IMMEDIATE OPERATOR ACTIONS:*
1️⃣ Acknowledge this alert immediately
2️⃣ Review incident evidence in dashboard
3️⃣ Dispatch on-site security/medical team
4️⃣ Call emergency services if needed: 112
5️⃣ Monitor situation until resolved

*Emergency Location Details:*
📍 Manyata Tech Park, H2 Building
🗺️ Coordinates: 13.0358° N, 77.6208° E

*Incident ID:* {uuid}

---
_Guardian Gaze Control Center_
_Respond immediately - Lives depend on it_
```

### **Email Alert:**

```
Subject: 🚨 SEVERE INCIDENT ALERT - FALL - Severity 85/100

GUARDIAN GAZE CONTROL CENTER
SEVERE INCIDENT ALERT - OPERATOR ACTION REQUIRED

INCIDENT SUMMARY:
================
Incident ID: {uuid}
Type: FALL
Severity: 85/100 (SEVERE)
Location: Living Room Camera
Facility: Manyata Tech Park, H2 Building
Timestamp: 2025-11-13 19:00:00

INCIDENT DESCRIPTION:
====================
Elderly person has fallen and is lying motionless on the floor 
at Manyata Tech Park H2 Building.

A severe fall incident has been detected through AI vision analysis...

KEY OBSERVATIONS:
================
• Person lying motionless on floor
• Uncontrolled fall movement detected
• No recovery attempt after 3 seconds
• High confidence detection (92%)

RECOMMENDED ACTIONS:
===================
• Dispatch on-site medical team immediately
• Call emergency services (112)
• Contact family members
• Do not move person if injury suspected

OPERATOR RESPONSIBILITIES:
=========================
1. Acknowledge this alert immediately
2. Review attached evidence snapshots
3. Dispatch on-site response team to:
   Manyata Tech Park, H2 Building
   Coordinates: 13.0358° N, 77.6208° E
4. Call emergency services if required:
   Emergency: 112
   Ambulance: 108
5. Monitor and document response
6. Update incident status in system

EVIDENCE FILES:
==============
3 snapshot(s) attached for verification

[Attachments: snapshot_1.jpg, snapshot_2.jpg, snapshot_3.jpg]
```

---

## 🧪 **Testing the System**

### **Test Script:**

```bash
python test_control_system.py
```

### **What the Test Does:**

1. ✅ Initializes evidence capture system
2. ✅ Initializes control center
3. ✅ Simulates severe fall (severity 85)
4. ✅ Captures 3 evidence snapshots (0.3s gap)
5. ✅ Creates incident log and summary
6. ✅ Triggers control center (severity > 70)
7. ✅ Sends operator alerts:
   - Voice calls
   - WhatsApp messages
   - Emails with evidence
8. ✅ Displays complete results

### **Expected Output:**

```
======================================================================
GUARDIAN GAZE CONTROL SYSTEM TEST
======================================================================

Initializing systems...
✅ Systems initialized

======================================================================
SIMULATING SEVERE FALL INCIDENT
======================================================================

Incident ID: {uuid}
Video: tests\fixtures\videos\1.mp4
Fall detected at: 2.5s

======================================================================
STEP 1: CAPTURING EVIDENCE
======================================================================

📸 Capturing 3 snapshots with 0.3s gap...
✅ Evidence captured: 3 snapshots
   1. logs\snips\{uuid}\snapshot_1_*.jpg
   2. logs\snips\{uuid}\snapshot_2_*.jpg
   3. logs\snips\{uuid}\snapshot_3_*.jpg

📝 Creating evidence summary...
✅ Evidence summary created

======================================================================
STEP 2: CREATING INCIDENT SYNOPSIS
======================================================================

✅ Incident synopsis created:
   Severity: 85/100 (major)
   Type: fall
   Location: Living Room Camera - Manyata Tech Park H2

======================================================================
STEP 3: CONTROL CENTER TRIGGER CHECK
======================================================================

🎯 Severity Score: 85
🎯 Threshold: > 70
🎯 Control Center: ✅ ACTIVATED

======================================================================
STEP 4: ACTIVATING CONTROL CENTER
======================================================================

🚨 SEVERE INCIDENT - Activating Guardian Gaze Control Center...

======================================================================
CONTROL CENTER RESPONSE RESULTS
======================================================================

📊 Incident ID: {uuid}
📊 Severity: 85/100
📊 Handled: True

👥 OPERATOR ALERTS:
----------------------------------------------------------------------

Control Center Operator 1 (+919873471606):
  📞 Voice Call: ✅ Sent
  📱 WhatsApp: ✅ Sent
  📧 Email: ✅ Sent

Control Center Operator 2 (+919488154007):
  📞 Voice Call: ✅ Sent
  📱 WhatsApp: ✅ Sent
  📧 Email: ✅ Sent

======================================================================
✅ CONTROL SYSTEM TEST COMPLETE
======================================================================
```

---

## 📊 **System Architecture**

### **Component Diagram:**

```
┌─────────────────────────────────────────────────────────────┐
│                    VIDEO INPUT                              │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              VLM ANALYSIS & DETECTION                       │
│         (Claude Sonnet 4.5 - Fall Detection)                │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│           QUALIFICATION & SEVERITY SCORING                  │
│                  (Score: 0-100)                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
                    Is Severity > 70?
                            ↓
                          YES
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              EVIDENCE CAPTURE SYSTEM                        │
│  • Capture 3 snapshots (0.3s gap)                          │
│  • Create incident log                                      │
│  • Generate evidence summary                                │
│  • Store in logs/snips/{incident_id}/                      │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│           GUARDIAN GAZE CONTROL CENTER                      │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │         OPERATOR ALERT SYSTEM                         │ │
│  │  • Voice Calls (immediate alarm)                      │ │
│  │  • WhatsApp (rich details)                            │ │
│  │  • Email (with evidence attachments)                  │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │    EMERGENCY SERVICES (if severity ≥ 90)             │ │
│  │  • Ambulance notification                             │ │
│  │  • Location: Manyata Tech Park H2                     │ │
│  │  • Coordinates: 13.0358° N, 77.6208° E               │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              OPERATOR RESPONSE & RESOLUTION                 │
│  • Acknowledge alert                                        │
│  • Review evidence                                          │
│  • Dispatch response team                                   │
│  • Monitor situation                                        │
│  • Update incident status                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 **Configuration**

### **Evidence Capture Settings:**

```python
# In src/core/evidence_capture.py
num_snapshots = 3        # Number of snapshots to capture
gap_seconds = 0.3        # Gap between snapshots
logs_dir = "logs/snips"  # Evidence storage location
```

### **Control Center Settings:**

```python
# In src/control_system/control_center.py

# Emergency location
EMERGENCY_LOCATION = "Manyata Tech Park, H2 Building, Bangalore"
EMERGENCY_LOCATION_COORDINATES = "13.0358° N, 77.6208° E"

# Emergency numbers
EMERGENCY_SERVICES = "+91-112"
AMBULANCE_DIRECT = "+91-108"

# Operator contacts
OPERATOR_CONTACTS = [
    {
        "name": "Control Center Operator 1",
        "phone": "+919873471606",
        "whatsapp": "+919873471606",
        "email": "operator1@guardiangaze.com"
    },
    # Add more operators...
]
```

### **Severity Thresholds:**

```python
# Regular alerts: severity 40-70
# Control center: severity > 70
# Emergency services: severity ≥ 90
```

---

## 📋 **Operator Responsibilities**

### **When Alert Received:**

1. **Immediate Acknowledgment** (< 30 seconds)
   - Answer voice call
   - Press key to acknowledge
   - Confirm receipt of WhatsApp/Email

2. **Evidence Review** (< 1 minute)
   - Open email attachments
   - Review 3 evidence snapshots
   - Assess severity and situation

3. **Response Dispatch** (< 2 minutes)
   - Dispatch on-site medical/security team
   - Provide location: Manyata Tech Park H2
   - Brief team on situation

4. **Emergency Services** (if needed)
   - Call 112 (Emergency) or 108 (Ambulance)
   - Provide exact location and coordinates
   - Describe situation from evidence

5. **Monitoring & Documentation**
   - Monitor situation until resolved
   - Update incident status in system
   - Document response actions
   - Notify family/caregivers

---

## 🎯 **Success Metrics**

### **Evidence Capture:**
- ✅ 3 snapshots captured per incident
- ✅ 0.3s gap maintained
- ✅ Logs created with full details
- ✅ Evidence stored securely

### **Operator Alerts:**
- ✅ Voice calls delivered < 10 seconds
- ✅ WhatsApp sent with rich formatting
- ✅ Email with evidence attachments
- ✅ Multi-operator redundancy

### **Response Time:**
- 🎯 Acknowledgment: < 30 seconds
- 🎯 Evidence review: < 1 minute
- 🎯 Team dispatch: < 2 minutes
- 🎯 On-site arrival: < 5 minutes

---

## 🚀 **Production Deployment**

### **Checklist:**

- [x] Evidence capture system implemented
- [x] Control center system implemented
- [x] Operator contacts configured
- [x] Emergency location set (Manyata Tech Park H2)
- [x] Emergency numbers configured (112, 108)
- [x] Multi-channel alerts working
- [ ] Operator training completed
- [ ] Emergency services coordination established
- [ ] Legal compliance verified
- [ ] Data retention policy implemented

---

## 📚 **Related Documentation**

- **VOICE_ALERTS_GUIDE.md** - Voice call system
- **WHATSAPP_SETUP_GUIDE.md** - WhatsApp integration
- **VOICE_INTEGRATION_SUMMARY.md** - Alert integration
- **This file** - Control system guide

---

## ✅ **Summary**

The Guardian Gaze Control System provides:

✅ **Automatic evidence capture** (3 snapshots, 0.3s gap)  
✅ **Secure evidence storage** (logs/snips/{incident_id}/)  
✅ **Multi-channel operator alerts** (voice, WhatsApp, email)  
✅ **Emergency services coordination** (severity ≥ 90)  
✅ **Location-specific response** (Manyata Tech Park H2)  
✅ **Complete incident documentation**  

**Your Guardian Gaze system now has enterprise-grade incident management!** 🚨🏥
