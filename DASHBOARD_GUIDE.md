# 🎛️ Guardian Gaze Operator Dashboard Guide

## **Quick Start**

### **1. Install Streamlit**
```bash
pip install streamlit pillow
```

### **2. Run Dashboard**
```bash
streamlit run operator_dashboard.py
```

### **3. Access Dashboard**
Open browser: `http://localhost:8501`

---

## **Dashboard Features**

### **📊 Main Dashboard**

#### **Top Metrics Bar:**
- 🔴 **Pending Incidents** - Incidents awaiting review
- 👁️ **Under Review** - Currently being reviewed
- ⚠️ **Priority 1 (Critical)** - Severity ≥ 90
- ❌ **False Positives Today** - Feedback submitted
- 📊 **Total Queue** - All incidents in queue

---

### **🔴 Pending Incidents Tab**

**Shows incidents requiring operator action:**

#### **Incident Card Contains:**
- 🚨 **Header**: Type, Priority, Severity, Status
- 📍 **Location**: Manyata Tech Park H2
- 🕐 **Timestamp**: When detected
- 🎯 **Confidence**: AI confidence level
- 📋 **Incident ID**: Unique identifier

#### **Expandable Sections:**
- 📝 **Summary** - Brief description
- 🔍 **Detailed Description** - Full details
- 👁️ **Key Observations** - What AI detected
- ⚡ **Recommended Actions** - Suggested response

#### **Evidence:**
- 📸 **4 Snapshots** - Fall motion progression
  - Snapshot 1: Fall initiation
  - Snapshot 2: Fall in progress
  - Snapshot 3: Fall in progress
  - Snapshot 4: Person on ground

#### **Operator Actions:**

**Option 1: ✅ Confirm Incident**
```
Click "Confirm Incident" →
Add operator notes →
Submit →
Incident marked as confirmed →
Can now send alerts
```

**Option 2: ❌ Mark False Positive**
```
Click "Mark False Positive" →
Select category:
  • Normal Movement
  • Pet Detected
  • Shadow/Lighting
  • Object Movement
  • Camera Shake
  • Partial Occlusion
  • Other
Add reason →
Add detailed notes →
Submit →
Feedback sent for model improvement
```

---

### **📢 Sending Alerts (After Confirmation)**

Once incident is confirmed, operator can send:

1. **📞 Voice Call**
   - Calls emergency contacts
   - Automated message with incident details

2. **📱 WhatsApp**
   - Sends message with evidence
   - Includes location and severity

3. **📧 Email**
   - Sends email with 4 snapshot attachments
   - Detailed incident report

4. **🚑 Emergency Services**
   - Calls 112 (Emergency) or 108 (Ambulance)
   - Provides location: Manyata Tech Park H2

---

### **📋 All Incidents Tab**

**View and filter all incidents:**

#### **Filters:**
- **Status**: All, Pending, Under Review, Confirmed, False Positive
- **Priority**: All, 1, 2, 3, 4, 5
- **Sort**: Time (Newest/Oldest), Priority, Severity

#### **Use Cases:**
- Review past decisions
- Track confirmed incidents
- Audit false positives
- Monitor response times

---

### **📊 Analytics Tab**

#### **Queue Statistics:**
- Total items in queue
- Breakdown by status
- Breakdown by priority
- Real-time metrics

#### **Feedback Loop Impact:**
- Total false positives marked
- Category breakdown with percentages
- Most common false positive type
- Average confidence/severity of false positives

#### **Model Improvement:**
- Shows how feedback improves AI
- Tracks false positive trends
- Helps identify system weaknesses

---

### **👨‍💼 Sidebar**

#### **Operator Information:**
- Name: John Smith
- ID: op001
- Status: 🟢 Online

#### **Dashboard Controls:**
- 🔄 **Refresh Queue** - Reload incidents
- ⏰ **Auto-refresh** - Enable 30s auto-refresh

#### **Feedback Statistics:**
- Total feedback submitted
- Breakdown by category
- Average metrics

#### **Location Info:**
- Manyata Tech Park, H2 Building
- Emergency numbers: 112, 108

#### **Export:**
- 📥 **Export Feedback Data** - Download training dataset

---

## **Workflow Examples**

### **Example 1: Real Fall Incident**

```
1. 🚨 NEW INCIDENT ALERT
   - Dashboard shows red notification
   - Priority 2, Severity 85/100
   
2. 👨‍💼 OPERATOR REVIEWS
   - Checks 4 evidence snapshots
   - Sees person on ground
   - Reviews CCTV footage
   
3. ✅ CONFIRMS INCIDENT
   - Clicks "Confirm Incident"
   - Adds note: "Confirmed fall. Person not moving."
   - Submits
   
4. 📢 SENDS ALERTS
   - Clicks "Voice Call" → Emergency contacts called
   - Clicks "WhatsApp" → Message sent with evidence
   - Clicks "Email" → Email sent with snapshots
   - Clicks "Emergency" → 112 called
   
5. ✅ INCIDENT RESOLVED
   - All actions logged
   - Response time tracked
   - Incident marked as handled
```

### **Example 2: False Positive**

```
1. 🚨 NEW INCIDENT ALERT
   - Dashboard shows notification
   - Priority 3, Severity 75/100
   
2. 👨‍💼 OPERATOR REVIEWS
   - Checks 4 evidence snapshots
   - Sees person just sitting down
   - Reviews CCTV footage
   
3. ❌ MARKS FALSE POSITIVE
   - Clicks "Mark False Positive"
   - Selects category: "Normal Movement"
   - Reason: "Person sitting down on chair"
   - Notes: "Controlled movement, not a fall"
   - Submits
   
4. 🔄 FEEDBACK SUBMITTED
   - Data stored for model retraining
   - Evidence tagged as "not_a_fall"
   - Added to training dataset
   - No alerts sent (prevented false alarm)
   
5. ✅ SYSTEM LEARNS
   - AI model will improve
   - Future similar cases handled better
   - False positive rate decreases
```

---

## **Priority Levels**

### **Priority 1 (Critical)** 🔴
- Severity ≥ 90
- Immediate attention required
- Red background in dashboard
- Top of queue

### **Priority 2 (High)** 🟠
- Severity 80-89
- Urgent attention needed
- Orange background
- High in queue

### **Priority 3 (Medium)** 🟡
- Severity 70-79
- Standard response
- Yellow background
- Normal queue position

---

## **Color Coding**

### **Incident Cards:**
- 🔴 **Red border** - Priority 1 (Critical)
- 🟠 **Orange border** - Priority 2 (High)
- 🟡 **Yellow border** - Priority 3 (Medium)

### **Status:**
- ⏳ **Pending** - Awaiting review
- 👁️ **Under Review** - Being reviewed
- ✅ **Confirmed** - Real incident
- ❌ **False Positive** - Not a real incident

---

## **Keyboard Shortcuts**

- **R** - Refresh queue
- **1** - Go to Pending Incidents tab
- **2** - Go to All Incidents tab
- **3** - Go to Analytics tab

---

## **Best Practices**

### **For Operators:**

1. **Review Evidence Thoroughly**
   - Check all 4 snapshots
   - Review CCTV footage
   - Verify person status

2. **Add Detailed Notes**
   - Helps with audit trail
   - Useful for training
   - Improves team communication

3. **Categorize False Positives Accurately**
   - Helps AI learn better
   - Reduces future false positives
   - Improves system accuracy

4. **Respond Quickly**
   - Check dashboard regularly
   - Enable auto-refresh
   - Prioritize critical incidents

5. **Send Appropriate Alerts**
   - Not every incident needs all alerts
   - Use judgment based on severity
   - Consider time of day

---

## **Troubleshooting**

### **Dashboard Not Loading:**
```bash
# Check if Streamlit is installed
pip install streamlit

# Run with verbose output
streamlit run operator_dashboard.py --logger.level=debug
```

### **Images Not Showing:**
- Check evidence paths exist
- Verify file permissions
- Ensure snapshots were captured

### **Queue Not Updating:**
- Click "Refresh Queue" button
- Enable auto-refresh
- Check incident queue directory

---

## **Production Deployment**

### **Requirements:**
```bash
pip install streamlit pillow
```

### **Run in Production:**
```bash
# With custom port
streamlit run operator_dashboard.py --server.port 8080

# With custom host
streamlit run operator_dashboard.py --server.address 0.0.0.0

# With authentication
streamlit run operator_dashboard.py --server.enableCORS false
```

### **Environment Variables:**
```bash
export STREAMLIT_SERVER_PORT=8080
export STREAMLIT_SERVER_ADDRESS=0.0.0.0
```

---

## **Future Enhancements**

### **Planned Features:**
- 🔔 **Real-time notifications** - WebSocket integration
- 🎥 **Video playback** - Play incident video clips
- 📞 **One-click calling** - Direct phone integration
- 👥 **Multi-operator** - Multiple operators online
- 📊 **Advanced analytics** - Response time charts
- 🔐 **Authentication** - Operator login system
- 📱 **Mobile app** - iOS/Android dashboard
- 🤖 **AI suggestions** - Smart action recommendations

---

## **Support**

### **Need Help?**
- Check logs in terminal
- Review incident queue files
- Verify evidence capture working
- Contact system administrator

---

## **Summary**

✅ **Real-time monitoring** - See incidents as they happen  
✅ **Evidence review** - 4 snapshots + video  
✅ **Manual control** - Operator decides all actions  
✅ **Feedback loop** - False positives improve AI  
✅ **Complete audit** - All actions logged  
✅ **Easy to use** - Intuitive interface  

**The dashboard puts operators in complete control!** 🎛️👨‍💼
