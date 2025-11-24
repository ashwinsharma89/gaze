"""
Guardian Gaze Operator Dashboard - Streamlit Application.
Real-time incident monitoring and control system for operators.
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

import streamlit as st
from PIL import Image

from src.control_system import (
    ControlCenterV2,
    FeedbackSystem,
    IncidentQueueManager,
    OperatorActionHandler,
)
from src.models.operator_review import FalsePositiveCategory, IncidentReviewStatus


# Page configuration
st.set_page_config(
    page_title="Guardian Gaze - Operator Dashboard",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #FF4B4B 0%, #FF6B6B 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
    }
    .incident-card {
        background: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #FF4B4B;
        margin-bottom: 20px;
    }
    .incident-card-pending {
        border-left: 5px solid #FFA500;
    }
    .incident-card-confirmed {
        border-left: 5px solid #28a745;
    }
    .incident-card-false {
        border-left: 5px solid #6c757d;
    }
    .priority-1 {
        background: #ffe6e6;
        border-left-color: #dc3545 !important;
    }
    .priority-2 {
        background: #fff3e6;
        border-left-color: #fd7e14 !important;
    }
    .priority-3 {
        background: #fff9e6;
        border-left-color: #ffc107 !important;
    }
    .metric-card {
        background: white;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .action-button {
        width: 100%;
        margin: 5px 0;
    }
    .stButton>button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'operator_id' not in st.session_state:
    st.session_state.operator_id = "op001"
    st.session_state.operator_name = "John Smith"
    st.session_state.queue_manager = IncidentQueueManager()
    st.session_state.operator_handler = OperatorActionHandler()
    st.session_state.feedback_system = FeedbackSystem()
    st.session_state.selected_incident = None
    st.session_state.refresh_counter = 0


def load_incident_synopsis(incident_id: UUID):
    """Load incident synopsis from queue data."""
    # In production, this would load from database
    # For now, we'll create a mock synopsis
    return {
        "incident_id": str(incident_id),
        "incident_type": "FALL",
        "severity_level": "MAJOR",
        "severity_score": 85,
        "location": "Living Room - Manyata Tech Park H2",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "confidence": 0.85,
        "summary": "Person has fallen and is lying motionless on the floor.",
        "detailed_description": "Fall detected at 7.51s. Person fell in uncontrolled manner and is currently on the ground.",
        "key_observations": [
            "Person lying motionless on floor",
            "Uncontrolled fall movement detected",
            "No recovery attempt after 3 seconds"
        ],
        "recommended_actions": [
            "Dispatch on-site medical team immediately",
            "Call emergency services (112)",
            "Contact family members",
            "Monitor vital signs if possible"
        ]
    }


def display_header():
    """Display dashboard header."""
    st.markdown("""
    <div class="main-header">
        <h1>🚨 GUARDIAN GAZE - OPERATOR CONTROL CENTER</h1>
        <p>Real-Time Incident Monitoring & Response System</p>
    </div>
    """, unsafe_allow_html=True)


def display_metrics():
    """Display key metrics."""
    queue_stats = st.session_state.queue_manager.get_queue_stats()
    feedback_stats = st.session_state.feedback_system.get_feedback_stats()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            label="🔴 Pending Incidents",
            value=queue_stats['pending'],
            delta=None
        )
    
    with col2:
        st.metric(
            label="👁️ Under Review",
            value=queue_stats['under_review'],
            delta=None
        )
    
    with col3:
        st.metric(
            label="⚠️ Priority 1 (Critical)",
            value=queue_stats['priority_1'],
            delta=None
        )
    
    with col4:
        st.metric(
            label="❌ False Positives Today",
            value=feedback_stats['total_feedback'],
            delta=None
        )
    
    with col5:
        st.metric(
            label="📊 Total Queue",
            value=queue_stats['total_items'],
            delta=None
        )


def display_incident_card(queue_item):
    """Display incident card with details and actions."""
    incident_id = queue_item.incident_id
    synopsis = load_incident_synopsis(incident_id)
    
    # Determine card class based on priority and status
    priority_class = f"priority-{queue_item.priority}"
    status_class = {
        IncidentReviewStatus.PENDING: "incident-card-pending",
        IncidentReviewStatus.UNDER_REVIEW: "incident-card-pending",
        IncidentReviewStatus.CONFIRMED: "incident-card-confirmed",
        IncidentReviewStatus.FALSE_POSITIVE: "incident-card-false"
    }.get(queue_item.status, "")
    
    with st.container():
        st.markdown(f'<div class="incident-card {priority_class} {status_class}">', unsafe_allow_html=True)
        
        # Header
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.markdown(f"### 🚨 {synopsis['incident_type']} - Priority {queue_item.priority}")
        with col2:
            severity_color = "🔴" if queue_item.severity_score >= 90 else "🟠" if queue_item.severity_score >= 80 else "🟡"
            st.markdown(f"**Severity:** {severity_color} {queue_item.severity_score}/100")
        with col3:
            status_emoji = {
                IncidentReviewStatus.PENDING: "⏳",
                IncidentReviewStatus.UNDER_REVIEW: "👁️",
                IncidentReviewStatus.CONFIRMED: "✅",
                IncidentReviewStatus.FALSE_POSITIVE: "❌"
            }.get(queue_item.status, "⏳")
            st.markdown(f"**Status:** {status_emoji} {queue_item.status.value}")
        
        st.markdown("---")
        
        # Details
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"**📍 Location:** {synopsis['location']}")
            st.markdown(f"**🕐 Time:** {synopsis['timestamp']}")
            st.markdown(f"**🎯 Confidence:** {synopsis['confidence']*100:.0f}%")
            st.markdown(f"**📋 Incident ID:** `{str(incident_id)[:8]}...`")
            
            with st.expander("📝 Summary"):
                st.write(synopsis['summary'])
            
            with st.expander("🔍 Detailed Description"):
                st.write(synopsis['detailed_description'])
            
            with st.expander("👁️ Key Observations"):
                for obs in synopsis['key_observations']:
                    st.markdown(f"• {obs}")
            
            with st.expander("⚡ Recommended Actions"):
                for action in synopsis['recommended_actions']:
                    st.markdown(f"• {action}")
        
        with col2:
            st.markdown("**📸 Evidence Snapshots:**")
            
            # Display evidence images
            if queue_item.evidence_paths:
                for i, path in enumerate(queue_item.evidence_paths[:4], 1):
                    if Path(path).exists():
                        try:
                            img = Image.open(path)
                            st.image(img, caption=f"Snapshot {i}", use_container_width=True)
                        except Exception as e:
                            st.error(f"Error loading image: {e}")
                    else:
                        st.info(f"Snapshot {i}: File not found")
            else:
                st.info("No evidence available")
        
        st.markdown("---")
        
        # Action buttons
        if queue_item.status == IncidentReviewStatus.PENDING:
            st.markdown("### 👨‍💼 OPERATOR ACTIONS")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button(f"✅ Confirm Incident", key=f"confirm_{incident_id}", type="primary"):
                    st.session_state.selected_incident = incident_id
                    st.session_state.action = "confirm"
                    st.rerun()
            
            with col2:
                if st.button(f"❌ Mark False Positive", key=f"false_{incident_id}", type="secondary"):
                    st.session_state.selected_incident = incident_id
                    st.session_state.action = "false_positive"
                    st.rerun()
        
        elif queue_item.status == IncidentReviewStatus.CONFIRMED:
            st.success("✅ Incident confirmed. Alerts can be sent below.")
            
            # Alert buttons
            st.markdown("### 📢 Send Alerts")
            col1, col2, col3, col4, col5 = st.columns(5)
            
            # Load synopsis for alerts
            synopsis_data = load_incident_synopsis(incident_id)
            from src.models.incident import IncidentSynopsis, IncidentType, IncidentSeverity
            synopsis = IncidentSynopsis(
                incident_id=incident_id,
                incident_type=IncidentType.FALL,
                severity_level=IncidentSeverity.MAJOR,
                title=synopsis_data['incident_type'],
                summary=synopsis_data['summary'],
                detailed_description=synopsis_data['detailed_description'],
                timestamp=datetime.now(),
                location=synopsis_data['location'],
                metadata={
                    "severity_score": synopsis_data['severity_score'],
                    "confidence": synopsis_data['confidence'],
                    "detection_frames": [225, 234, 243]
                }
            )
            
            with col1:
                if st.button(f"📞 Voice Call", key=f"voice_alert_{incident_id}"):
                    with st.spinner("Sending voice call..."):
                        try:
                            # Direct call to voice client for reliability
                            from src.integrations.communication.voice_client import VoiceClient
                            voice_client = VoiceClient()
                            
                            severity = synopsis.metadata.get("severity_score", 85)
                            timestamp = synopsis.timestamp.strftime("%Y-%m-%d %H:%M:%S") if synopsis.timestamp else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            
                            result = asyncio.run(
                                voice_client.make_emergency_call(
                                    to="+919873471606",
                                    incident_type=synopsis.incident_type.value,
                                    severity=severity,
                                    location=synopsis.location or "Unknown",
                                    timestamp=timestamp
                                )
                            )
                            
                            if result:
                                st.success("✅ Voice call sent to +919873471606!")
                                st.info(f"📞 Emergency call dispatched at {timestamp}")
                            else:
                                st.error("❌ Voice call failed - check logs")
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
                            st.write("Debug info:", str(e))
            
            with col2:
                if st.button(f"📱 SMS", key=f"sms_alert_{incident_id}"):
                    with st.spinner("Sending SMS..."):
                        try:
                            # Direct SMS via Twilio
                            from src.integrations.communication.sms_client import SMSClient
                            sms_client = SMSClient()
                            
                            severity = synopsis.metadata.get("severity_score", 85)
                            
                            # Create SMS message
                            sms_message = f"""🚨 GUARDIAN GAZE ALERT

Type: {synopsis.incident_type.value}
Severity: {severity}/100
Location: {synopsis.location or 'Unknown'}

{synopsis.summary}

Action Required: Check dashboard immediately.

Incident ID: {str(incident_id)[:8]}"""
                            
                            result = asyncio.run(
                                sms_client.send(
                                    to="+919873471606",
                                    message=sms_message
                                )
                            )
                            
                            if result:
                                st.success("✅ SMS sent to +919873471606!")
                                st.info("📱 Alert message delivered via Twilio")
                            else:
                                st.error("❌ SMS failed - check logs")
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
                            st.write("Debug info:", str(e))
            
            with col3:
                if st.button(f"💬 WhatsApp", key=f"whatsapp_alert_{incident_id}"):
                    with st.spinner("Sending WhatsApp..."):
                        try:
                            action = asyncio.run(
                                st.session_state.operator_handler.send_whatsapp(
                                    incident_id=incident_id,
                                    review_id=uuid4(),
                                    operator_id=st.session_state.operator_id,
                                    synopsis=synopsis,
                                    evidence_paths=queue_item.evidence_paths,
                                    target_phone="+919873471606"
                                )
                            )
                            if action.success:
                                st.success("✅ WhatsApp sent to +919873471606!")
                            else:
                                st.error(f"❌ WhatsApp failed: {action.error_message}")
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
            
            with col4:
                if st.button(f"📧 Email", key=f"email_alert_{incident_id}"):
                    with st.spinner("Sending email..."):
                        try:
                            action = asyncio.run(
                                st.session_state.operator_handler.send_email(
                                    incident_id=incident_id,
                                    review_id=uuid4(),
                                    operator_id=st.session_state.operator_id,
                                    synopsis=synopsis,
                                    evidence_paths=queue_item.evidence_paths,
                                    target_email="operator1@guardiangaze.com"
                                )
                            )
                            if action.success:
                                st.success("✅ Email sent with 4 evidence attachments!")
                            else:
                                st.error(f"❌ Email failed: {action.error_message}")
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
            
            with col5:
                if st.button(f"🚑 Emergency", key=f"emergency_alert_{incident_id}"):
                    with st.spinner("Calling emergency services..."):
                        try:
                            action = asyncio.run(
                                st.session_state.operator_handler.call_emergency_services(
                                    incident_id=incident_id,
                                    review_id=uuid4(),
                                    operator_id=st.session_state.operator_id,
                                    synopsis=synopsis,
                                    service_type="emergency"
                                )
                            )
                            if action.success:
                                st.warning("🚑 Emergency services call prepared (112)!")
                                st.info("Location: Manyata Tech Park, H2 Building, Bangalore")
                            else:
                                st.error(f"❌ Emergency call failed: {action.error_message}")
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
        
        elif queue_item.status == IncidentReviewStatus.FALSE_POSITIVE:
            st.info("❌ Marked as false positive. Feedback submitted for model improvement.")
        
        st.markdown('</div>', unsafe_allow_html=True)


def display_confirmation_dialog():
    """Display confirmation dialog for incident."""
    if st.session_state.selected_incident and st.session_state.action == "confirm":
        form_key = f"confirm_form_{st.session_state.selected_incident}"
        with st.form(form_key):
            st.markdown("### ✅ Confirm Incident")
            st.write("You are about to confirm this as a real incident.")
            
            notes = st.text_area(
                "Operator Notes:",
                placeholder="Add any notes about this incident...",
                height=100
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("✅ Confirm", type="primary"):
                    try:
                        # Confirm incident
                        review = asyncio.run(
                            st.session_state.operator_handler.confirm_incident(
                                incident_id=st.session_state.selected_incident,
                                operator_id=st.session_state.operator_id,
                                operator_name=st.session_state.operator_name,
                                notes=notes
                            )
                        )
                        
                        # Update queue status
                        st.session_state.queue_manager.complete_review(
                            st.session_state.selected_incident,
                            IncidentReviewStatus.CONFIRMED
                        )
                        
                        # Reload queue to get updated status
                        st.session_state.queue_manager._load_queue()
                        
                        st.success(f"✅ Incident confirmed by {review.operator_name}!")
                        st.info("You can now send alerts using the buttons below.")
                        
                        # Clear selection
                        st.session_state.selected_incident = None
                        st.session_state.action = None
                        
                        # Force rerun to show updated incident
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error confirming incident: {str(e)}")
            
            with col2:
                if st.form_submit_button("Cancel"):
                    st.session_state.selected_incident = None
                    st.session_state.action = None
                    st.rerun()


def display_false_positive_dialog():
    """Display false positive dialog."""
    if st.session_state.selected_incident and st.session_state.action == "false_positive":
        form_key = f"false_positive_form_{st.session_state.selected_incident}"
        with st.form(form_key):
            st.markdown("### ❌ Mark as False Positive")
            st.write("Help improve the AI by categorizing this false positive.")
            
            category = st.selectbox(
                "Category:",
                options=[cat.value for cat in FalsePositiveCategory],
                format_func=lambda x: x.replace("_", " ").title()
            )
            
            reason = st.text_input(
                "Reason:",
                placeholder="Brief reason for false positive..."
            )
            
            notes = st.text_area(
                "Detailed Notes:",
                placeholder="Detailed explanation to help improve the model...",
                height=100
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("❌ Submit False Positive", type="primary"):
                    # Get queue item
                    queue_item = st.session_state.queue_manager.get_incident(
                        st.session_state.selected_incident
                    )
                    
                    if queue_item:
                        # Load synopsis
                        synopsis_data = load_incident_synopsis(st.session_state.selected_incident)
                        
                        # Create minimal synopsis object for feedback
                        from src.models.incident import IncidentSynopsis, IncidentType, IncidentSeverity
                        synopsis = IncidentSynopsis(
                            incident_id=st.session_state.selected_incident,
                            incident_type=IncidentType.FALL,
                            severity_level=IncidentSeverity.MAJOR,
                            title="Fall Detected",
                            summary=synopsis_data['summary'],
                            detailed_description=synopsis_data['detailed_description'],
                            timestamp=datetime.now(),
                            location=synopsis_data['location'],
                            metadata={
                                "severity_score": synopsis_data['severity_score'],
                                "confidence": synopsis_data['confidence'],
                                "detection_frames": [225, 234, 243]
                            }
                        )
                        
                        # Mark as false positive
                        asyncio.run(
                            st.session_state.operator_handler.mark_false_positive(
                                incident_id=st.session_state.selected_incident,
                                review_id=uuid4(),
                                operator_id=st.session_state.operator_id,
                                operator_name=st.session_state.operator_name,
                                category=FalsePositiveCategory(category),
                                reason=reason,
                                synopsis=synopsis,
                                evidence_paths=queue_item.evidence_paths,
                                video_path="tests/fixtures/videos/1.mp4",
                                notes=notes
                            )
                        )
                        
                        st.session_state.queue_manager.complete_review(
                            st.session_state.selected_incident,
                            IncidentReviewStatus.FALSE_POSITIVE
                        )
                        
                        st.success("❌ Marked as false positive! Feedback submitted for model improvement.")
                        st.session_state.selected_incident = None
                        st.session_state.action = None
                        st.rerun()
            
            with col2:
                if st.form_submit_button("Cancel"):
                    st.session_state.selected_incident = None
                    st.session_state.action = None
                    st.rerun()


def display_sidebar():
    """Display sidebar with operator info and controls."""
    with st.sidebar:
        st.markdown("### 👨‍💼 Operator Information")
        st.write(f"**Name:** {st.session_state.operator_name}")
        st.write(f"**ID:** {st.session_state.operator_id}")
        st.write(f"**Status:** 🟢 Online")
        
        st.markdown("---")
        
        st.markdown("### 🔄 Dashboard Controls")
        
        if st.button("🔄 Refresh Queue", use_container_width=True):
            st.session_state.queue_manager._load_queue()
            st.rerun()
        
        auto_refresh = st.checkbox("Auto-refresh (30s)", value=False)
        
        st.markdown("---")
        
        st.markdown("### 📊 Feedback Statistics")
        feedback_stats = st.session_state.feedback_system.get_feedback_stats()
        
        st.metric("Total Feedback", feedback_stats['total_feedback'])
        
        if feedback_stats['by_category']:
            st.markdown("**By Category:**")
            for cat, count in feedback_stats['by_category'].items():
                st.write(f"• {cat.replace('_', ' ').title()}: {count}")
        
        if feedback_stats['total_feedback'] > 0:
            st.write(f"**Avg Confidence:** {feedback_stats['avg_original_confidence']}")
            st.write(f"**Avg Severity:** {feedback_stats['avg_original_severity']}")
        
        st.markdown("---")
        
        st.markdown("### 📍 Location")
        st.write("**Manyata Tech Park**")
        st.write("H2 Building, Bangalore")
        st.write("📞 Emergency: 112")
        st.write("🚑 Ambulance: 108")
        
        st.markdown("---")
        
        if st.button("📥 Export Feedback Data", use_container_width=True):
            output_path = "data/training/feedback_export.json"
            stats = st.session_state.feedback_system.export_training_dataset(output_path)
            st.success(f"✅ Exported {stats['total_samples']} samples!")


def main():
    """Main dashboard application."""
    display_header()
    display_sidebar()
    display_metrics()
    
    st.markdown("---")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["🔴 Pending Incidents", "📋 All Incidents", "📊 Analytics"])
    
    with tab1:
        st.markdown("## 🔴 Pending Incidents (Require Action)")
        
        pending_incidents = st.session_state.queue_manager.get_all_pending()
        
        if not pending_incidents:
            st.info("✅ No pending incidents. All clear!")
        else:
            st.warning(f"⚠️ {len(pending_incidents)} incident(s) awaiting review")
            
            for queue_item in pending_incidents:
                display_incident_card(queue_item)
                st.markdown("---")
        
        # Display dialogs
        display_confirmation_dialog()
        display_false_positive_dialog()
    
    with tab2:
        st.markdown("## 📋 All Incidents")
        
        all_incidents = st.session_state.queue_manager.queue
        
        if not all_incidents:
            st.info("No incidents in queue.")
        else:
            # Filter options
            col1, col2, col3 = st.columns(3)
            with col1:
                status_filter = st.selectbox(
                    "Filter by Status:",
                    ["All"] + [s.value for s in IncidentReviewStatus]
                )
            with col2:
                priority_filter = st.selectbox(
                    "Filter by Priority:",
                    ["All", "1", "2", "3", "4", "5"]
                )
            with col3:
                sort_by = st.selectbox(
                    "Sort by:",
                    ["Time (Newest)", "Time (Oldest)", "Priority", "Severity"]
                )
            
            # Apply filters
            filtered = all_incidents
            if status_filter != "All":
                filtered = [i for i in filtered if i.status.value == status_filter]
            if priority_filter != "All":
                filtered = [i for i in filtered if i.priority == int(priority_filter)]
            
            st.write(f"Showing {len(filtered)} incident(s)")
            
            for queue_item in filtered:
                display_incident_card(queue_item)
                st.markdown("---")
    
    with tab3:
        st.markdown("## 📊 Analytics & Insights")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📈 Queue Statistics")
            queue_stats = st.session_state.queue_manager.get_queue_stats()
            
            st.write(f"**Total Items:** {queue_stats['total_items']}")
            st.write(f"**Pending:** {queue_stats['pending']}")
            st.write(f"**Under Review:** {queue_stats['under_review']}")
            st.write(f"**Priority 1 (Critical):** {queue_stats['priority_1']}")
            st.write(f"**Priority 2 (High):** {queue_stats['priority_2']}")
            st.write(f"**Priority 3 (Medium):** {queue_stats['priority_3']}")
        
        with col2:
            st.markdown("### 🔄 Feedback Loop Impact")
            feedback_stats = st.session_state.feedback_system.get_feedback_stats()
            
            st.write(f"**Total False Positives:** {feedback_stats['total_feedback']}")
            
            if feedback_stats['by_category']:
                st.write("**Most Common Category:**")
                st.write(f"_{feedback_stats.get('most_common_category', 'N/A').replace('_', ' ').title()}_")
                
                st.markdown("**Category Breakdown:**")
                for cat, count in feedback_stats['by_category'].items():
                    percentage = (count / feedback_stats['total_feedback'] * 100) if feedback_stats['total_feedback'] > 0 else 0
                    st.progress(percentage / 100, text=f"{cat.replace('_', ' ').title()}: {count} ({percentage:.0f}%)")
            
            if feedback_stats['total_feedback'] > 0:
                st.markdown("### 🎯 Model Improvement")
                st.write(f"**Avg Original Confidence:** {feedback_stats['avg_original_confidence']}")
                st.write(f"**Avg Original Severity:** {feedback_stats['avg_original_severity']}")
                st.info("💡 This data is used to retrain the AI model and reduce future false positives.")


if __name__ == "__main__":
    main()
