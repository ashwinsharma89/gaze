# 🎯 Operator-Controlled Control System with Feedback Loop

## **Overview**

The Guardian Gaze Control System V2 implements an **operator-controlled workflow** where incidents are queued for human review before any alerts are sent. This ensures accuracy and provides a feedback loop for continuous AI improvement.

---

## **System Flow**

```
1. Fall Detected (VLM)
   ↓
2. Evidence Captured (4 snapshots)
   ↓
3. Severity Check (> 70)
   ↓
4. 🚨 QUEUED FOR OPERATOR REVIEW
   - Alarm sent to operator dashboard
   - Incident added to priority queue
   - Evidence available for review
   ↓
5. 👨‍💼 OPERATOR REVIEWS
   - Checks CCTV footage
   - Reviews 4 evidence snapshots
   - Verifies incident authenticity
   ↓
6. OPERATOR DECIDES:

   Option A: ✅ CONFIRM INCIDENT
   ├─ Operator clicks "Send Voice Call"
   ├─ Operator clicks "Send WhatsApp"
   ├─ Operator clicks "Send Email" (with evidence)
   └─ Operator clicks "Call Emergency Services"
   
   Option B: ❌ FALSE POSITIVE
   ├─ Select category (normal_movement, pet, lighting, etc.)
   ├─ Add reason and notes
   ├─ Submit feedback
   └─ 🔄 FEEDBACK LOOP ACTIVATED:
       ├─ Data stored for model retraining
       ├─ Evidence tagged as "not_a_fall"
       ├─ Added to training dataset
       └─ Improves future detection accuracy
```

---

## **Key Components**

### **1. Incident Queue Manager** 📋
**File:** `src/control_system/incident_queue.py`

- Manages queue of incidents awaiting review
- Priority-based sorting (1=highest, 5=lowest)
- Tracks incident status (pending/under_review/confirmed/false_positive)
- Assigns incidents to operators
- Calculates response time metrics

**Priority Levels:**
- Priority 1: Severity ≥ 90 (Critical)
- Priority 2: Severity ≥ 80 (High)
- Priority 3: Severity ≥ 70 (Medium)

### **2. Operator Action Handler** 👨‍💼
**File:** `src/control_system/operator_actions.py`

Handles all operator actions:
- ✅ **Confirm Incident** - Mark as real incident
- ❌ **Mark False Positive** - Submit feedback for model improvement
- 📞 **Send Voice Call** - Call emergency contacts
- 📱 **Send WhatsApp** - Send alert with evidence
- 📧 **Send Email** - Send email with snapshot attachments
- 🚑 **Call Emergency Services** - Call 112/108

### **3. Feedback System** 🔄
**File:** `src/control_system/feedback_system.py`

Manages false positive feedback loop:
- Stores false positive data
- Categorizes false positives
- Creates training dataset
- Exports data for model retraining
- Tracks feedback statistics

**False Positive Categories:**
- `NORMAL_MOVEMENT` - Walking, sitting normally
- `PET_DETECTED` - Pet mistaken for person
- `SHADOW_LIGHTING` - Shadows or lighting changes
- `OBJECT_MOVEMENT` - Moving objects
- `CAMERA_SHAKE` - Camera movement
- `PARTIAL_OCCLUSION` - Person partially out of frame
- `OTHER` - Other reasons

### **4. Control Center V2** 🎛️
**File:** `src/control_system/control_center_v2.py`

Operator-controlled control center:
- Queues incidents instead of auto-alerting
- Sends alarm to operator dashboard
- Tracks queue statistics
- No automatic alerts sent

---

## **Data Models**

### **OperatorReview**
```python
{
    "review_id": UUID,
    "incident_id": UUID,
    "operator_id": "op001",
    "operator_name": "John Smith",
    "status": "confirmed" | "false_positive",
    "is_confirmed": bool,
    "is_false_positive": bool,
    "false_positive_category": "normal_movement",
    "false_positive_reason": "Person sitting down",
    "operator_notes": "Clear false positive",
    "response_time_seconds": 45.2,
    "feedback_submitted": bool
}
```

### **FalsePositiveFeedback**
```python
{
    "feedback_id": UUID,
    "incident_id": UUID,
    "category": "normal_movement",
    "reason": "Person sitting down normally",
    "original_detection_frames": [150, 158, 166],
    "original_confidence": 0.78,
    "original_severity": 75,
    "evidence_snapshot_paths": [...],
    "video_path": "video.mp4",
    "operator_notes": "Update model to recognize sitting",
    "submitted_for_training": true,
    "training_dataset_added": true
}
```

### **IncidentQueue**
```python
{
    "queue_id": UUID,
    "incident_id": UUID,
    "severity_score": 85,
    "priority": 2,
    "status": "pending" | "under_review" | "confirmed",
    "assigned_operator": "op001",
    "evidence_paths": [...],
    "queued_at": datetime,
    "time_in_queue_seconds": 45.2
}
```

---

## **Operator Dashboard (Future)**

### **Dashboard Features:**
```
╔════════════════════════════════════════════════════════════╗
║  🚨 GUARDIAN GAZE - OPERATOR DASHBOARD                     ║
╚════════════════════════════════════════════════════════════╝

PENDING INCIDENTS: 2

┌──────────────────────────────────────────────────────────┐
│  🔴 PRIORITY 2 - NEW INCIDENT                             │
│                                                           │
│  ID: 611d2d3b...                                         │
│  Type: FALL | Severity: 85/100 | Time: 19:30:59         │
│  Location: Living Room - Manyata Tech Park H2            │
│                                                           │
│  📸 EVIDENCE: [View 4 Snapshots] [Play Video Clip]       │
│                                                           │
│  ACTIONS:                                                │
│  [✅ Confirm] [❌ False Positive]                        │
│                                                           │
│  IF CONFIRMED, SEND:                                     │
│  [📞 Voice] [📱 WhatsApp] [📧 Email] [🚑 Emergency]     │
└──────────────────────────────────────────────────────────┘

RECENT REVIEWS:
┌──────────────────────────────────────────────────────────┐
│ Time    │ Severity │ Decision       │ Actions           │
│ 19:25   │ 90/100   │ ✅ Confirmed   │ All + Emergency   │
│ 19:10   │ 75/100   │ ❌ False Pos   │ None (Feedback)   │
│ 18:55   │ 85/100   │ ✅ Confirmed   │ Voice + WhatsApp  │
└──────────────────────────────────────────────────────────┘

FEEDBACK STATS:
Total False Positives: 12
Most Common: Normal Movement (7)
Model Improvement: 15% reduction in false positives
```

---

## **Benefits**

### **1. Accuracy** ✅
- Human verification before alerts
- Prevents false alarms
- Reduces alert fatigue

### **2. Control** 👨‍💼
- Operator decides which alerts to send
- Flexible response options
- Can escalate or de-escalate

### **3. Feedback Loop** 🔄
- False positives improve AI model
- Continuous learning
- Reduces future false positives

### **4. Audit Trail** 📝
- All operator actions logged
- Response time tracking
- Performance metrics

### **5. Cost Savings** 💰
- No unnecessary emergency calls
- Reduced false alarm costs
- Optimized resource allocation

---

## **Testing**

### **Run Test:**
```bash
python test_operator_controlled_system.py
```

### **Test Scenarios:**

**Scenario 1: Real Fall**
1. Fall detected (severity 85)
2. Evidence captured (4 snapshots)
3. Queued for operator review
4. Operator confirms incident
5. Operator sends all alerts
6. Emergency services called

**Scenario 2: False Positive**
1. False alarm detected (severity 75)
2. Evidence captured (4 snapshots)
3. Queued for operator review
4. Operator marks as false positive
5. Feedback submitted for model improvement
6. No alerts sent (prevented false alarm)

---

## **Feedback Loop Impact**

### **Model Improvement Cycle:**

```
Week 1: 20 false positives detected
  ↓
Operator marks all 20 with categories/reasons
  ↓
Feedback added to training dataset
  ↓
Model retrained with new data
  ↓
Week 2: 15 false positives (25% reduction)
  ↓
Continue feedback loop
  ↓
Week 4: 10 false positives (50% reduction)
```

### **Training Dataset Structure:**
```
data/training/false_positives/
├── normal_movement/
│   ├── incident_1.json
│   ├── incident_2.json
│   └── ...
├── pet_detected/
│   └── ...
├── shadow_lighting/
│   └── ...
└── dataset_export.json (for retraining)
```

---

## **API Usage**

### **Queue Incident:**
```python
control_center = ControlCenterV2()

result = await control_center.handle_severe_incident(
    synopsis=synopsis,
    evidence_paths=evidence_paths,
    video_path=video_path
)
# Result: Incident queued for operator review
```

### **Operator Confirms:**
```python
operator_handler = OperatorActionHandler()

# Confirm incident
review = await operator_handler.confirm_incident(
    incident_id=incident_id,
    operator_id="op001",
    operator_name="John Smith",
    notes="Confirmed fall. Immediate response required."
)

# Send alerts
await operator_handler.send_voice_call(...)
await operator_handler.send_whatsapp(...)
await operator_handler.send_email(...)
```

### **Operator Marks False Positive:**
```python
# Mark as false positive
review = await operator_handler.mark_false_positive(
    incident_id=incident_id,
    review_id=review_id,
    operator_id="op001",
    operator_name="John Smith",
    category=FalsePositiveCategory.NORMAL_MOVEMENT,
    reason="Person just sitting down normally",
    synopsis=synopsis,
    evidence_paths=evidence_paths,
    video_path=video_path,
    notes="Clear false positive. Update model."
)
# Feedback automatically submitted for model improvement
```

### **Export Training Dataset:**
```python
feedback_system = FeedbackSystem()

stats = feedback_system.export_training_dataset(
    output_path="data/training/false_positives_export.json"
)
# Use this dataset to retrain the VLM model
```

---

## **Files Created**

1. **`src/models/operator_review.py`** - Data models
2. **`src/control_system/incident_queue.py`** - Queue management
3. **`src/control_system/feedback_system.py`** - Feedback loop
4. **`src/control_system/operator_actions.py`** - Action handler
5. **`src/control_system/control_center_v2.py`** - Operator-controlled center
6. **`test_operator_controlled_system.py`** - Complete test

---

## **Production Deployment**

### **Requirements:**
- Operator dashboard (Streamlit/React)
- Real-time notifications (WebSocket)
- Database for queue/feedback (PostgreSQL)
- Alarm system (desktop notifications + sound)
- SMS integration for operator alerts

### **Operator Training:**
- Review evidence interpretation
- False positive categorization
- Emergency response protocols
- System usage and best practices

---

## **Summary**

✅ **Operator-controlled workflow** - Human verification before alerts  
✅ **Feedback loop** - False positives improve AI model  
✅ **Complete control** - Operator decides all actions  
✅ **Audit trail** - All actions logged  
✅ **Continuous improvement** - System gets smarter over time  

**The system now learns from operator feedback and continuously improves!** 🚀🔄
