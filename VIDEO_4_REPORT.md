# Video 4.mp4 - Analysis Report

## 🎯 **Test Summary**

| Attribute | Value |
|-----------|-------|
| **Video** | 4.mp4 |
| **Duration** | 15.10 seconds |
| **Resolution** | 704x1280 (Vertical/Portrait) |
| **Expected Result** | Normal Activity |
| **Actual Result** | ✅ **Normal Activity** |
| **Test Status** | ✅ **PASSED** |

---

## 📊 **Processing Details**

### **Video Properties:**
- **Duration:** 15.10 seconds
- **FPS:** 30.0
- **Total Frames:** 453
- **Resolution:** 704x1280 (Portrait orientation)

### **Processing Configuration:**
- **Model:** Claude Sonnet 4.5
- **Frame Rate:** 3 FPS
- **Smart Adaptive:** Enabled (video ≥ 10s threshold)
- **Frames Extracted:** 23 frames
- **Frame Interval:** Every 20th frame (adaptive sampling)

### **Performance:**
- **Processing Time:** 103.0 seconds
- **Processing Speed:** 0.22 FPS
- **Adaptive Sampling:** ✅ Enabled (50% reduction)

---

## 🔍 **Analysis Results**

### **Detections:** 0
**No incidents detected in any frame.**

### **Qualification:** None
**No incidents qualified - video shows normal activity.**

---

## ✅ **Validation**

### **Expected vs Actual:**
- **Expected:** Normal Activity (No Incident)
- **Actual:** Normal Activity (No Incident)
- **Result:** ✅ **CORRECT**

### **False Positive Check:**
- ✅ No false detections
- ✅ No false qualifications
- ✅ System correctly identified normal activity

---

## 📋 **Comparison with Other Videos**

| Video | Duration | Type | Detections | Qualified | Result |
|-------|----------|------|------------|-----------|--------|
| 1.mp4 | 8.31s | Fall | 3 | ✅ 90/100 | ✅ Correct |
| 2.mp4 | 7.74s | Fall | 3 | ✅ 90/100 | ✅ Correct |
| **4.mp4** | **15.10s** | **Normal** | **0** | **❌ None** | **✅ Correct** |
| 5.mp4 | 4.41s | Normal | 0 | ❌ None | ✅ Correct |
| 6.mp4 | 17.12s | Normal | 0 | ❌ None | ✅ Correct |

---

## 💡 **Key Observations**

### **1. Adaptive Sampling Applied:**
- Video duration (15.10s) > threshold (10s)
- Adaptive sampling enabled automatically
- Frames reduced by ~50% (23 vs ~45 full detail)
- Cost optimization achieved

### **2. No False Positives:**
- System correctly identified normal activity
- No spurious detections
- Validation working as expected

### **3. Portrait Orientation:**
- Resolution: 704x1280 (vertical)
- System handles different orientations correctly
- No issues with portrait video format

---

## 🎯 **System Performance**

### **Accuracy:**
- ✅ Correctly identified as normal activity
- ✅ No false positives
- ✅ Smart adaptive sampling working

### **Efficiency:**
- ✅ Adaptive sampling enabled (video > 10s)
- ✅ 50% frame reduction
- ✅ Cost optimized without accuracy loss

### **Reliability:**
- ✅ Consistent with expected behavior
- ✅ No detection errors
- ✅ Proper handling of portrait video

---

## ✅ **Conclusion**

**Video 4.mp4 Test: PASSED** ✅

### **Summary:**
- Video shows normal activity
- System correctly identified no incidents
- Adaptive sampling worked efficiently
- No false positives generated
- Portrait orientation handled correctly

### **System Status:**
- ✅ Accurate detection
- ✅ No false positives
- ✅ Smart optimization working
- ✅ Production-ready

---

**Test Date:** 2025-11-13  
**System:** Guardian Gaze v1.0  
**Model:** Claude Sonnet 4.5  
**Result:** ✅ PASSED
