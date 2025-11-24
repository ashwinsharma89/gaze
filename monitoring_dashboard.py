"""
Guardian Gaze - AI Safety Video Monitoring Dashboard
Streamlit implementation of the monitoring interface
"""

import streamlit as st
from datetime import datetime
from pathlib import Path
import json
from PIL import Image
import io

# Page config
st.set_page_config(
    page_title="Guardian Gaze - Monitoring Dashboard",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'incidents' not in st.session_state:
    st.session_state.incidents = []
if 'total_incidents' not in st.session_state:
    st.session_state.total_incidents = 0
if 'major_count' not in st.session_state:
    st.session_state.major_count = 0
if 'minor_count' not in st.session_state:
    st.session_state.minor_count = 0
if 'current_severity' not in st.session_state:
    st.session_state.current_severity = 0
if 'live_incident_status' not in st.session_state:
    st.session_state.live_incident_status = "No incident"
if 'alerts_sent' not in st.session_state:
    st.session_state.alerts_sent = False
if 'report_sent' not in st.session_state:
    st.session_state.report_sent = False
if 'affected_time' not in st.session_state:
    st.session_state.affected_time = None
if 'alerts_time' not in st.session_state:
    st.session_state.alerts_time = None
if 'report_time' not in st.session_state:
    st.session_state.report_time = None
if 'controller_logs' not in st.session_state:
    st.session_state.controller_logs = []
if 'camera_offline' not in st.session_state:
    st.session_state.camera_offline = False
if 'logo_uploaded' not in st.session_state:
    st.session_state.logo_uploaded = False

# Custom CSS
st.markdown("""
<style>
    /* Global dark theme */
    .stApp {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a1a 100%) !important;
        color: #e0e0e0;
    }
    
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Top bar styling */
    .top-bar {
        background: rgba(20, 20, 20, 0.95);
        border-bottom: 1px solid #333;
        padding: 1.5rem 2rem;
        margin: -1rem -1rem 2rem -1rem;
        backdrop-filter: blur(10px);
    }
    
    .brand-section {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 1rem;
    }
    
    .brand-title {
        font-size: 2rem;
        font-weight: 700;
        color: #e53935;
        margin: 0;
        text-shadow: 0 0 20px rgba(229, 57, 53, 0.5);
    }
    
    .brand-subtitle {
        color: #888;
        font-size: 0.9rem;
        margin: 0;
    }
    
    .status-pill {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    .status-ok {
        background: #1b5e20;
        color: #4caf50;
        border: 1px solid #4caf50;
    }
    
    .status-offline {
        background: #b71c1c;
        color: #f44336;
        border: 1px solid #f44336;
    }
    
    /* Card styling */
    .dashboard-card {
        background: rgba(30, 30, 30, 0.8);
        border: 1px solid #333;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        backdrop-filter: blur(10px);
    }
    
    /* Video frame */
    .video-frame {
        background: #000;
        border: 2px solid #333;
        border-radius: 8px;
        aspect-ratio: 16/9;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        margin-bottom: 1rem;
    }
    
    .video-placeholder {
        color: #666;
        font-size: 1.2rem;
    }
    
    /* Camera offline overlay */
    .camera-overlay {
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: rgba(0, 0, 0, 0.9);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        border-radius: 8px;
    }
    
    .camera-icon {
        font-size: 3rem;
        color: #ff9800;
        margin-bottom: 1rem;
    }
    
    .camera-text {
        font-size: 1.5rem;
        color: #ff9800;
        font-weight: 600;
    }
    
    .camera-subtext {
        color: #888;
        margin-top: 0.5rem;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #e53935 0%, #c62828 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px rgba(229, 57, 53, 0.4) !important;
        transition: all 0.3s ease !important;
        width: 100%;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(229, 57, 53, 0.6) !important;
    }
    
    /* Incident badge */
    .incident-badge {
        display: inline-block;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.9rem;
    }
    
    .incident-ok {
        background: #1b5e20;
        color: #4caf50;
        border: 1px solid #4caf50;
    }
    
    .incident-major {
        background: #b71c1c;
        color: #f44336;
        border: 1px solid #f44336;
        animation: pulse 2s infinite;
    }
    
    .incident-minor {
        background: #e65100;
        color: #ff9800;
        border: 1px solid #ff9800;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    
    /* Incident list */
    .incident-item {
        background: rgba(40, 40, 40, 0.6);
        border-left: 3px solid;
        padding: 0.8rem;
        margin-bottom: 0.5rem;
        border-radius: 4px;
    }
    
    .incident-major-item {
        border-left-color: #f44336;
    }
    
    .incident-minor-item {
        border-left-color: #ff9800;
    }
    
    .incident-time {
        color: #888;
        font-size: 0.85rem;
    }
    
    /* Severity meter */
    .severity-meter {
        background: #222;
        height: 30px;
        border-radius: 15px;
        overflow: hidden;
        position: relative;
        margin: 1rem 0;
    }
    
    .severity-fill {
        height: 100%;
        transition: width 0.5s ease, background 0.5s ease;
        border-radius: 15px;
    }
    
    .severity-low {
        background: linear-gradient(90deg, #4caf50, #66bb6a);
    }
    
    .severity-medium {
        background: linear-gradient(90deg, #ff9800, #ffa726);
    }
    
    .severity-high {
        background: linear-gradient(90deg, #f44336, #e57373);
    }
    
    /* Stats cards */
    .stat-card {
        background: rgba(40, 40, 40, 0.8);
        border: 1px solid #333;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    
    .stat-value {
        font-size: 2rem;
        font-weight: 700;
        color: #e53935;
        display: block;
        margin-top: 0.5rem;
    }
    
    .stat-label {
        color: #888;
        font-size: 0.9rem;
    }
    
    /* Alert channels */
    .alert-channel {
        display: flex;
        align-items: center;
        gap: 0.8rem;
        padding: 0.8rem;
        background: rgba(40, 40, 40, 0.6);
        border-radius: 6px;
        margin-bottom: 0.5rem;
    }
    
    .check-icon {
        color: #4caf50;
        font-size: 1.2rem;
    }
    
    .alert-channel-name {
        font-weight: 600;
        color: #e0e0e0;
    }
    
    .alert-channel-meta {
        color: #888;
        font-size: 0.85rem;
    }
    
    /* Checkboxes */
    .stCheckbox {
        background: rgba(40, 40, 40, 0.6);
        padding: 0.8rem;
        border-radius: 6px;
        margin: 0.5rem 0;
    }
    
    /* Text area */
    .stTextArea textarea {
        background: #2a2a2a !important;
        border: 1px solid #404040 !important;
        color: #e0e0e0 !important;
        border-radius: 8px !important;
    }
    
    /* Timeline */
    .timeline-row {
        display: flex;
        justify-content: space-between;
        padding: 0.6rem 0;
        border-bottom: 1px solid #333;
    }
    
    .timeline-label {
        color: #888;
        font-size: 0.9rem;
    }
    
    .timeline-value {
        color: #e0e0e0;
        font-weight: 600;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(40, 40, 40, 0.6) !important;
        border: 2px dashed #404040 !important;
        border-radius: 8px !important;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(30, 30, 30, 0.8);
        padding: 0.5rem;
        border-radius: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #888;
        border-radius: 6px;
        padding: 0.5rem 1rem;
    }
    
    .stTabs [aria-selected="true"] {
        background: rgba(229, 57, 53, 0.2);
        color: #e53935;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(40, 40, 40, 0.8);
        border-radius: 8px;
        color: #e0e0e0 !important;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #e53935 !important;
        font-size: 2rem !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #888 !important;
    }
</style>
""", unsafe_allow_html=True)

# Helper functions
def simulate_major_incident():
    """Simulate a major incident"""
    now = datetime.now()
    st.session_state.incidents.insert(0, {
        'type': 'major',
        'time': now.strftime('%H:%M:%S'),
        'description': 'Fall detected - Immediate response required'
    })
    st.session_state.total_incidents += 1
    st.session_state.major_count += 1
    st.session_state.current_severity = 85
    st.session_state.live_incident_status = "MAJOR INCIDENT"
    st.session_state.affected_time = now.strftime('%Y-%m-%d %H:%M:%S')
    st.session_state.alerts_time = now.strftime('%Y-%m-%d %H:%M:%S')
    st.session_state.alerts_sent = True
    st.session_state.report_sent = True
    st.session_state.report_time = now.strftime('%Y-%m-%d %H:%M:%S')
    
    # Keep only last 10 incidents
    if len(st.session_state.incidents) > 10:
        st.session_state.incidents = st.session_state.incidents[:10]

def simulate_minor_incident():
    """Simulate a minor incident"""
    now = datetime.now()
    st.session_state.incidents.insert(0, {
        'type': 'minor',
        'time': now.strftime('%H:%M:%S'),
        'description': 'Unusual movement detected - Monitoring'
    })
    st.session_state.total_incidents += 1
    st.session_state.minor_count += 1
    st.session_state.current_severity = 35
    st.session_state.live_incident_status = "Minor incident"
    st.session_state.affected_time = now.strftime('%Y-%m-%d %H:%M:%S')
    
    # Keep only last 10 incidents
    if len(st.session_state.incidents) > 10:
        st.session_state.incidents = st.session_state.incidents[:10]

def get_severity_category(severity):
    """Get severity category based on score"""
    if severity == 0:
        return "None", "severity-none"
    elif severity < 40:
        return "Low", "severity-low"
    elif severity < 70:
        return "Medium", "severity-medium"
    else:
        return "High", "severity-high"

# TOP BAR
st.markdown("""
<div class="top-bar">
    <div class="brand-section">
        <div>
            <h1 class="brand-title">Guardian Gaze</h1>
            <p class="brand-subtitle">AI Safety Video Monitoring System</p>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# System status and monitoring zone
col_status1, col_status2 = st.columns([1, 1])
with col_status1:
    status_class = "status-ok" if not st.session_state.camera_offline else "status-offline"
    status_text = "Online" if not st.session_state.camera_offline else "Offline"
    st.markdown(f"""
    <div style="margin-bottom: 1rem;">
        <span style="color: #888; font-size: 0.9rem;">System Status</span><br>
        <span class="status-pill {status_class}">{status_text}</span>
    </div>
    """, unsafe_allow_html=True)

with col_status2:
    st.markdown("""
    <div style="margin-bottom: 1rem;">
        <span style="color: #888; font-size: 0.9rem;">Monitoring Zone</span><br>
        <span style="color: #e0e0e0; font-weight: 600;">Senior Care – Ward 3A</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# MAIN DASHBOARD LAYOUT
left_col, right_col = st.columns([2, 1])

# LEFT COLUMN
with left_col:
    # VIDEO MONITORING CARD
    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    
    video_header_col1, video_header_col2 = st.columns([3, 1])
    with video_header_col1:
        st.markdown("### 🎥 Live Video Monitoring")
    with video_header_col2:
        st.markdown('<span class="status-pill status-ok">●</span>', unsafe_allow_html=True)
    
    # Video frame
    st.markdown("""
    <div class="video-frame">
        <span class="video-placeholder">Stream Placeholder</span>
    </div>
    """, unsafe_allow_html=True)
    
    # Camera offline overlay (if applicable)
    if st.session_state.camera_offline:
        st.markdown("""
        <div class="camera-overlay">
            <span class="camera-icon">⚠</span>
            <span class="camera-text">Camera offline</span>
            <span class="camera-subtext">System is still monitoring other signals.</span>
        </div>
        """, unsafe_allow_html=True)
    
    # Video controls
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        if st.button("🚨 Major Incident", key="major_btn", use_container_width=True):
            simulate_major_incident()
            st.rerun()
    
    with btn_col2:
        if st.button("⚠️ Minor Incident", key="minor_btn", use_container_width=True):
            simulate_minor_incident()
            st.rerun()
    
    # Live incident status
    st.markdown("---")
    status_col1, status_col2 = st.columns([1, 1])
    with status_col1:
        st.markdown("**Live Incident Status**")
    with status_col2:
        if st.session_state.live_incident_status == "No incident":
            badge_class = "incident-ok"
        elif st.session_state.live_incident_status == "MAJOR INCIDENT":
            badge_class = "incident-major"
        else:
            badge_class = "incident-minor"
        
        st.markdown(f'<span class="incident-badge {badge_class}">{st.session_state.live_incident_status}</span>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # INCIDENT FEED AND RISK LEVEL
    feed_col, risk_col = st.columns([1, 1])
    
    with feed_col:
        st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
        st.markdown("### 📋 Incident Feed")
        st.markdown('<span class="status-pill status-ok" style="font-size: 0.8rem;">Last 10 events</span>', unsafe_allow_html=True)
        
        if len(st.session_state.incidents) == 0:
            st.info("Simulate an incident to populate the feed.")
        else:
            for incident in st.session_state.incidents:
                item_class = "incident-major-item" if incident['type'] == 'major' else "incident-minor-item"
                st.markdown(f"""
                <div class="incident-item {item_class}">
                    <div style="font-weight: 600; color: #e0e0e0;">{incident['description']}</div>
                    <div class="incident-time">{incident['time']}</div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with risk_col:
        st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
        st.markdown("### 📊 Risk Level")
        
        severity_cat, severity_class = get_severity_category(st.session_state.current_severity)
        st.markdown(f'<span class="status-pill {severity_class}">{severity_cat}</span>', unsafe_allow_html=True)
        
        # Severity meter
        st.markdown('<div style="margin: 1rem 0; color: #888; font-size: 0.85rem; display: flex; justify-content: space-between;"><span>Low</span><span>Medium</span><span>High</span></div>', unsafe_allow_html=True)
        
        st.progress(st.session_state.current_severity / 100)
        
        if st.session_state.current_severity == 0:
            label = "No incidents yet"
        elif st.session_state.current_severity < 40:
            label = f"Low risk - {st.session_state.current_severity}%"
        elif st.session_state.current_severity < 70:
            label = f"Medium risk - {st.session_state.current_severity}%"
        else:
            label = f"High risk - {st.session_state.current_severity}%"
        
        st.markdown(f'<div style="text-align: center; margin-top: 0.5rem; color: #e0e0e0; font-weight: 600;">{label}</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

# RIGHT COLUMN
with right_col:
    # METRICS GRID
    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    
    metric_col1, metric_col2 = st.columns(2)
    with metric_col1:
        st.metric("Total Incidents Today", st.session_state.total_incidents)
    with metric_col2:
        severity_cat, _ = get_severity_category(st.session_state.current_severity)
        st.metric("Severity Band", severity_cat)
    
    metric_col3, metric_col4 = st.columns(2)
    with metric_col3:
        st.metric("Major Incidents", st.session_state.major_count)
    with metric_col4:
        st.metric("Minor Incidents", st.session_state.minor_count)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ALERT STATUS CARD
    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    
    st.markdown("### 🚨 Alert Status")
    st.markdown('<span class="status-pill status-ok" style="font-size: 0.8rem;">Autonomous Agent</span>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Alert channels
    st.markdown("""
    <div class="alert-channel">
        <span class="check-icon">✔</span>
        <div>
            <div class="alert-channel-name">WhatsApp Alert</div>
            <div class="alert-channel-meta">Family group</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="alert-channel">
        <span class="check-icon">✔</span>
        <div>
            <div class="alert-channel-name">Email Alert</div>
            <div class="alert-channel-meta">Primary caregiver</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="alert-channel">
        <span class="check-icon">✔</span>
        <div>
            <div class="alert-channel-name">On-premise Alarm</div>
            <div class="alert-channel-meta">Nurse station</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Checkboxes
    st.checkbox("All alert channels triggered", value=st.session_state.alerts_sent, disabled=True, key="alerts_check")
    st.checkbox("Report sent", value=st.session_state.report_sent, disabled=True, key="report_check")
    
    # MANUAL REVIEW SECTION
    with st.expander("🔍 Manual Review (Optional)", expanded=False):
        st.markdown("If this is a scripted drill or non-risk movement, mark it before notifying family.")
        
        manual_reason = st.text_area(
            "Add reason",
            placeholder="e.g., physiotherapy session, training drill, staff test...",
            key="manual_reason"
        )
        
        st.markdown("**False alarm snapshot**")
        false_frame = st.file_uploader(
            "Attach frame",
            type=['png', 'jpg', 'jpeg'],
            key="false_frame",
            label_visibility="collapsed"
        )
        
        if false_frame:
            image = Image.open(false_frame)
            st.image(image, caption="False alarm frame preview", use_column_width=True)
        else:
            st.info("No snapshot attached. Upload a frame that shows this is scripted or non-risk.")
        
        if st.button("Mark as scripted / false alarm", use_container_width=True):
            if manual_reason:
                log_entry = {
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'reason': manual_reason
                }
                st.session_state.controller_logs.append(log_entry)
                st.success("✅ Marked as false alarm and logged.")
                
                # Reset incident status
                st.session_state.live_incident_status = "No incident"
                st.session_state.current_severity = 0
                st.session_state.alerts_sent = False
                st.session_state.report_sent = False
            else:
                st.error("Please provide a reason for marking as false alarm.")
    
    # CONTROLLER LOGS
    with st.expander("📋 View Controller Logs", expanded=False):
        if len(st.session_state.controller_logs) == 0:
            st.info("No manual overrides recorded yet.")
        else:
            for idx, log in enumerate(st.session_state.controller_logs, 1):
                st.markdown(f"""
                <div class="incident-item incident-minor-item">
                    <div style="font-weight: 600; color: #e0e0e0;">#{idx} - {log['timestamp']}</div>
                    <div class="incident-time">{log['reason']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            if st.button("Clear Logs", key="clear_logs"):
                st.session_state.controller_logs = []
                st.rerun()
    
    # TIMELINE
    st.markdown("---")
    st.markdown("### ⏱️ Incident & Alert Timeline")
    
    st.markdown(f"""
    <div class="timeline-row">
        <span class="timeline-label">Victim affected at</span>
        <span class="timeline-value">{st.session_state.affected_time or 'No incidents yet.'}</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="timeline-row">
        <span class="timeline-label">Alerts triggered at</span>
        <span class="timeline-value">{st.session_state.alerts_time or 'No alerts yet.'}</span>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="timeline-row">
        <span class="timeline-label">Dashboard report sent</span>
        <span class="timeline-value">{st.session_state.report_time or 'Not sent'}</span>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.total_incidents == 0:
        st.info("Monitoring… no incidents detected yet.")
    else:
        st.success(f"✅ {st.session_state.total_incidents} incident(s) logged. All alerts processed.")
    
    st.markdown('</div>', unsafe_allow_html=True)
