# Incident Report Template - Guardian Gaze

## Report Structure for Fall Incidents

### 1. **Executive Summary** (Top Section)
**Purpose:** Immediate actionable information for first responders

**Pointers:**
- ✅ **Incident Type**: Fall / Medical Distress / Emergency
- ✅ **Severity Level**: MAJOR / MODERATE / MINOR
- ✅ **Severity Score**: 0-100 numerical score
- ✅ **Confidence Level**: Percentage (e.g., 94%)
- ✅ **Detection Time**: Timestamp (UTC)
- ✅ **Location**: Room/camera identifier
- ✅ **Incident ID**: Unique tracking identifier

**Example:**
```
🚨 MAJOR SEVERITY FALL DETECTED
Confidence: 94% | Score: 100/100
Time: 2025-11-13 12:30:45 UTC
Location: Living Room - Camera 01
Incident ID: 2608c611-278f-4bec-af6f-a27fee2e75b8
```

---

### 2. **Visual Evidence** (3 Key Frames)
**Purpose:** Show incident progression for medical assessment

**Frame Selection Strategy:**
1. **Frame 1 - Incident Onset** (First Detection)
   - Shows moment of fall or initial detection
   - Timestamp: When incident began
   - Caption: "Initial detection at [timestamp]"

2. **Frame 2 - Peak/Middle** (Mid-point)
   - Shows person on ground
   - Timestamp: Middle of incident duration
   - Caption: "Person on ground at [timestamp]"

3. **Frame 3 - Current State** (Latest)
   - Shows most recent state
   - Timestamp: Latest observation
   - Caption: "Current state at [timestamp]"

**Pointers:**
- ✅ Include timestamp on each image
- ✅ Add frame number reference
- ✅ Show incident duration (e.g., "3.5 seconds elapsed")
- ✅ Highlight key visual indicators (if possible)

**Example Layout:**
```
📸 VISUAL EVIDENCE (3 frames captured)

[Frame 1: 7.24s] ─────────────────────────
Initial Detection - Person falling
Time: 2025-11-13 12:30:45.240 UTC
─────────────────────────────────────────

[Frame 2: 7.71s] ─────────────────────────
Peak Incident - Person on ground
Time: 2025-11-13 12:30:45.710 UTC
─────────────────────────────────────────

[Frame 3: 8.18s] ─────────────────────────
Current State - Person still down
Time: 2025-11-13 12:30:46.180 UTC
Duration: 0.94 seconds
─────────────────────────────────────────
```

---

### 3. **Incident Analysis** (Detailed Assessment)
**Purpose:** Provide context for medical and care decisions

**Pointers:**

#### A. **Temporal Analysis**
- ✅ **Incident Duration**: Total time person on ground
- ✅ **Movement Type**: Controlled / Uncontrolled / Uncertain
- ✅ **Descent Speed**: Fast (< 1s) / Moderate / Slow (> 2s)
- ✅ **Frame Count**: Number of frames showing incident

**Example:**
```
⏱️ TEMPORAL ANALYSIS
Duration: 0.94 seconds (5 frames)
Movement Type: Uncontrolled
Descent Speed: Fast (< 1 second)
Detection Consistency: 5/5 frames confirmed
```

#### B. **Post-Event Behavior**
- ✅ **Recovery Status**: Got up quickly / Struggling / Motionless / Unknown
- ✅ **Distress Indicators**: Present / Absent
- ✅ **Mobility Assessment**: Able to move / Limited / Immobile

**Example:**
```
🔍 POST-EVENT BEHAVIOR
Recovery Status: Motionless
Distress Indicators: Present
Mobility: Person unable to get up
Time on Ground: > 10 seconds (critical)
```

#### C. **Contextual Factors**
- ✅ **Environment**: Location description
- ✅ **Objects Present**: Walker, furniture, obstacles
- ✅ **Lighting Conditions**: Good / Poor / Unknown
- ✅ **Activity Before Fall**: Walking, standing, bending, etc.

**Example:**
```
🏠 CONTEXTUAL FACTORS
Environment: Hallway corridor
Objects: Walker visible nearby
Lighting: Good visibility
Prior Activity: Walking with walker
```

---

### 4. **Key Observations** (Bullet Points)
**Purpose:** Quick-scan critical details

**Pointers:**
- ✅ Severity indicators (e.g., "High severity incident requiring immediate attention")
- ✅ Confidence metrics (e.g., "Very high confidence detection (94%)")
- ✅ Multi-frame validation (e.g., "Sustained incident across 5 frames")
- ✅ Specific incident details (e.g., "Person detected on ground or in fallen position")
- ✅ Movement characteristics (e.g., "Uncontrolled descent observed")
- ✅ Recovery status (e.g., "No recovery attempt detected")

**Example:**
```
📋 KEY OBSERVATIONS
• High severity incident requiring immediate attention
• Very high confidence detection (94%)
• Sustained incident across 5 frames
• Person detected on ground or in fallen position
• Uncontrolled descent observed
• No recovery attempt detected
• Person remains motionless
```

---

### 5. **Recommended Actions** (Priority-Ordered)
**Purpose:** Clear action steps for caregivers

**Pointers by Severity:**

#### **MAJOR Severity (Score 70-100)**
1. 🚨 **Call emergency services (911) immediately**
2. ✅ **Check on the individual in person RIGHT NOW**
3. ✅ **Do not move the person if injury is suspected**
4. ✅ **Stay with them until help arrives**
5. ✅ **Document the incident with photos/video if safe**
6. ✅ **Note time of fall and person's condition**
7. ✅ **Check for bleeding, broken bones, head injury**

#### **MODERATE Severity (Score 40-69)**
1. ⚠️ **Check on the individual promptly (within 5-10 minutes)**
2. ✅ **Assess if medical attention is needed**
3. ✅ **Document the incident for medical records**
4. ✅ **Monitor for any changes in condition**
5. ✅ **Contact healthcare provider if symptoms persist**
6. ✅ **Review fall prevention measures**

#### **MINOR Severity (Score 0-39)**
1. ℹ️ **Check on the individual when convenient**
2. ✅ **Document the incident for records**
3. ✅ **Monitor for patterns or recurring issues**
4. ✅ **Discuss with caregiver during next check-in**

---

### 6. **Medical Information** (For Emergency Responders)
**Purpose:** Critical health data for first responders

**Pointers:**
- ✅ **Resident Name**: [If available]
- ✅ **Age**: [If available]
- ✅ **Known Medical Conditions**: [From profile]
- ✅ **Current Medications**: [From profile]
- ✅ **Allergies**: [From profile]
- ✅ **Emergency Contacts**: Primary and secondary
- ✅ **DNR Status**: [If applicable]
- ✅ **Mobility Aids**: Walker, cane, wheelchair

**Example:**
```
🏥 MEDICAL INFORMATION
Resident: [Name]
Age: [Age]
Medical Conditions: [List]
Medications: [List]
Allergies: [List]
Emergency Contact: [Name] - [Phone]
Mobility: Uses walker
```

---

### 7. **Technical Details** (For System Audit)
**Purpose:** System performance and audit trail

**Pointers:**
- ✅ **Detection Algorithm**: VLM model used (e.g., Claude Sonnet 4)
- ✅ **Processing Time**: Time from detection to alert
- ✅ **Frame Rate**: Frames per second analyzed
- ✅ **Total Frames Analyzed**: Count
- ✅ **Detection Frames**: Frames showing incident
- ✅ **Validation Method**: Multi-frame, temporal, behavioral
- ✅ **False Positive Checks**: Controlled movement, quick recovery
- ✅ **System Confidence**: Overall system certainty

**Example:**
```
🔧 TECHNICAL DETAILS
Detection Model: Claude Sonnet 4
Processing Time: 58 seconds
Frame Rate: 2 FPS
Frames Analyzed: 17 total
Detection Frames: 5 frames
Validation: Multi-frame temporal analysis
False Positive Checks: Passed (uncontrolled movement confirmed)
System Confidence: 94%
```

---

### 8. **Incident Timeline** (Chronological)
**Purpose:** Reconstruct event sequence

**Pointers:**
- ✅ **T-0**: Normal activity observed
- ✅ **T+[time]**: First detection of incident
- ✅ **T+[time]**: Peak/critical moment
- ✅ **T+[time]**: Latest observation
- ✅ **T+[time]**: Alert sent to caregivers
- ✅ **Duration**: Total incident duration

**Example:**
```
⏰ INCIDENT TIMELINE
00:00 - Normal activity (walking with walker)
07:24 - FALL DETECTED - Person descending
07:47 - Person on ground, no movement
07:71 - Person still down, motionless
08:18 - Latest observation - no recovery
08:30 - Alert sent to emergency contacts
Duration: 0.94 seconds (fall), 6+ seconds (on ground)
```

---

### 9. **Follow-Up Actions** (Post-Incident)
**Purpose:** Ensure proper care continuation

**Pointers:**
- ✅ **Immediate**: Emergency response status
- ✅ **Short-term** (24 hours): Medical assessment, injury check
- ✅ **Medium-term** (1 week): Fall risk assessment, environment review
- ✅ **Long-term**: Prevention measures, monitoring adjustments

**Example:**
```
📅 FOLLOW-UP ACTIONS
☐ Immediate: Emergency services contacted
☐ 1 hour: Medical assessment completed
☐ 24 hours: Injury evaluation, vital signs check
☐ 1 week: Fall risk assessment
☐ 1 week: Environment safety review
☐ 2 weeks: Mobility aid evaluation
☐ Ongoing: Enhanced monitoring in high-risk areas
```

---

### 10. **Report Metadata** (Footer)
**Purpose:** Report tracking and versioning

**Pointers:**
- ✅ **Report Generated**: Timestamp
- ✅ **Report Version**: System version
- ✅ **Generated By**: Guardian Gaze AI System
- ✅ **Report ID**: Unique identifier
- ✅ **Video Source**: Camera/file identifier
- ✅ **Retention**: How long report/video stored

**Example:**
```
───────────────────────────────────────────
Report Generated: 2025-11-13 12:31:00 UTC
System Version: Guardian Gaze v1.0.0
Report ID: RPT-2608c611-278f
Video Source: Camera-01 / 1.mp4
Data Retention: 90 days
───────────────────────────────────────────
```

---

## Channel-Specific Formatting

### **Email Report** (Full Detail)
- Include all 10 sections
- Embed 3 images inline
- Use HTML formatting for readability
- Attach original video clip (if < 10MB)
- Include clickable links to dashboard

### **SMS Report** (Ultra-Concise)
```
🚨 FALL ALERT - MAJOR
Resident: [Name]
Location: Living Room
Time: 12:30 PM
Confidence: 94%
ACTION: Call 911 NOW
Details: [Link]
```

### **WhatsApp Report** (Balanced)
- Sections 1, 2, 4, 5 (Summary, Images, Observations, Actions)
- 3 images attached
- Key observations as bullet points
- Top 3 recommended actions
- Link to full report

### **Voice Call** (Audio Script)
```
"Emergency alert. A major severity fall has been detected.
Location: Living Room.
Time: 12:30 PM.
The person is on the ground and unable to get up.
Confidence level: 94 percent.
Immediate action required: Call 911 and check on the individual immediately.
Press 1 to confirm receipt. Press 2 to hear details again."
```

---

## Report Quality Checklist

Before sending report, verify:
- ✅ All 3 key frames captured and labeled
- ✅ Timestamps accurate on all frames
- ✅ Severity level matches score (70-100 = MAJOR)
- ✅ Recommended actions match severity
- ✅ Emergency contacts included
- ✅ Incident ID unique and trackable
- ✅ No false positive indicators (controlled movement, quick recovery)
- ✅ Medical information current (if available)
- ✅ Report formatted for target channel
- ✅ All required fields populated

---

## Example Complete Fall Report

```
═══════════════════════════════════════════════════════════
                    GUARDIAN GAZE
              INCIDENT REPORT - FALL DETECTED
═══════════════════════════════════════════════════════════

🚨 EXECUTIVE SUMMARY
───────────────────────────────────────────────────────────
Incident Type: FALL
Severity: MAJOR (100/100)
Confidence: 94%
Detection Time: 2025-11-13 12:30:45 UTC
Location: Living Room - Camera 01
Incident ID: 2608c611-278f-4bec-af6f-a27fee2e75b8
Status: ACTIVE - Immediate Response Required
───────────────────────────────────────────────────────────

📸 VISUAL EVIDENCE
───────────────────────────────────────────────────────────
[Image 1: Frame 217 at 7.24s]
Caption: Initial fall detection - Person descending

[Image 2: Frame 231 at 7.71s]
Caption: Person on ground - No movement observed

[Image 3: Frame 245 at 8.18s]
Caption: Current state - Person remains down
Duration: 0.94 seconds
───────────────────────────────────────────────────────────

🔍 INCIDENT ANALYSIS
───────────────────────────────────────────────────────────
Temporal Analysis:
  • Duration: 0.94 seconds (5 frames)
  • Movement Type: Uncontrolled
  • Descent Speed: Fast (< 1 second)
  • Consistency: 5/5 frames confirmed

Post-Event Behavior:
  • Recovery Status: Motionless
  • Distress Indicators: Present
  • Time on Ground: > 6 seconds (critical)

Contextual Factors:
  • Environment: Living room hallway
  • Objects: Walker visible nearby
  • Lighting: Good visibility
───────────────────────────────────────────────────────────

📋 KEY OBSERVATIONS
───────────────────────────────────────────────────────────
• High severity incident requiring immediate attention
• Very high confidence detection (94%)
• Sustained incident across 5 frames
• Person detected on ground in fallen position
• Uncontrolled descent observed
• No recovery attempt detected
• Person remains motionless
───────────────────────────────────────────────────────────

🚨 RECOMMENDED ACTIONS (IMMEDIATE)
───────────────────────────────────────────────────────────
1. Call emergency services (911) immediately
2. Check on the individual in person RIGHT NOW
3. Do not move the person if injury is suspected
4. Stay with them until help arrives
5. Document the incident with photos/video if safe
6. Note time of fall and person's condition
7. Check for bleeding, broken bones, head injury
───────────────────────────────────────────────────────────

🏥 MEDICAL INFORMATION
───────────────────────────────────────────────────────────
Resident: [Name]
Age: [Age]
Medical Conditions: [List from profile]
Current Medications: [List from profile]
Allergies: [List from profile]
Emergency Contact: [Primary] - [Phone]
Secondary Contact: [Secondary] - [Phone]
Mobility: Uses walker
───────────────────────────────────────────────────────────

⏰ INCIDENT TIMELINE
───────────────────────────────────────────────────────────
00:00 - Normal activity (walking)
07:24 - FALL DETECTED - Person descending
07:47 - Person on ground
07:71 - Person motionless
08:18 - Latest observation - no recovery
08:30 - Alert sent to emergency contacts
───────────────────────────────────────────────────────────

📅 FOLLOW-UP REQUIRED
───────────────────────────────────────────────────────────
☐ Immediate: Emergency services contacted
☐ 1 hour: Medical assessment completed
☐ 24 hours: Injury evaluation
☐ 1 week: Fall risk assessment
☐ 1 week: Environment safety review
───────────────────────────────────────────────────────────

Report Generated: 2025-11-13 12:31:00 UTC
System: Guardian Gaze v1.0.0 | Report ID: RPT-2608c611
═══════════════════════════════════════════════════════════
```

---

## Summary of Report Pointers

### Must-Have Elements (10 Core Sections):
1. ✅ Executive Summary (severity, confidence, time, location)
2. ✅ Visual Evidence (3 key frames with timestamps)
3. ✅ Incident Analysis (temporal, behavioral, contextual)
4. ✅ Key Observations (bullet points)
5. ✅ Recommended Actions (priority-ordered by severity)
6. ✅ Medical Information (for first responders)
7. ✅ Technical Details (system audit trail)
8. ✅ Incident Timeline (chronological reconstruction)
9. ✅ Follow-Up Actions (post-incident care)
10. ✅ Report Metadata (tracking and versioning)

### Critical for Falls:
- ✅ 3 frames: onset, peak, current state
- ✅ Movement type: controlled vs uncontrolled
- ✅ Post-event behavior: recovery status
- ✅ Time on ground: critical indicator
- ✅ Emergency actions: immediate response required
