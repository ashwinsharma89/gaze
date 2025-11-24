"""
Simplified Guardian Gaze Alert Dashboard
Focus: SMS and Voice Call alerts working reliably
"""

import streamlit as st
import asyncio
from datetime import datetime
from pathlib import Path
from PIL import Image

from src.integrations.communication.sms_client import SMSClient
from src.integrations.communication.voice_client import VoiceClient

st.set_page_config(
    page_title="Guardian Gaze - Alert System",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme (less shiny, better contrast)
st.markdown("""
<style>
    /* Main background - Slightly glossy black */
    .stApp {
        background: linear-gradient(135deg, #1a1a1a 0%, #0d0d0d 100%) !important;
        background-color: #1a1a1a !important;
        color: #e0e0e0;
    }
    
    /* Force dark on main container with subtle shine */
    .main {
        background: linear-gradient(135deg, rgba(26, 26, 26, 0.95) 0%, rgba(13, 13, 13, 0.95) 100%) !important;
        background-color: #1a1a1a !important;
    }
    
    /* Force dark on all sections */
    section[data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #1a1a1a 0%, #0d0d0d 100%) !important;
        background-color: #1a1a1a !important;
    }
    
    /* Force dark on header */
    header[data-testid="stHeader"] {
        background: rgba(26, 26, 26, 0.98) !important;
        background-color: #1a1a1a !important;
        backdrop-filter: blur(10px);
    }
    
    /* Force dark on main block container with subtle glossy effect */
    .block-container {
        background: linear-gradient(135deg, rgba(26, 26, 26, 0.9) 0%, rgba(13, 13, 13, 0.9) 100%) !important;
        background-color: #1a1a1a !important;
        backdrop-filter: blur(5px);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: #1a1a1a !important;
        border-right: 1px solid #404040;
    }
    
    [data-testid="stSidebar"] > div {
        background: #1a1a1a !important;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #4fc3f7 !important;
        font-weight: 600 !important;
    }
    
    /* Buttons - Glossy Red */
    .stButton > button {
        background: linear-gradient(135deg, #e53935 0%, #c62828 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 500;
        box-shadow: 0 4px 15px rgba(229, 57, 53, 0.4);
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(229, 57, 53, 0.6);
    }
    
    /* Secondary buttons */
    .stButton > button[kind="secondary"] {
        background: linear-gradient(135deg, #e53935 0%, #c62828 100%);
        box-shadow: 0 4px 15px rgba(229, 57, 53, 0.4);
    }
    
    .stButton > button[kind="secondary"]:hover {
        background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%);
        box-shadow: 0 6px 20px rgba(229, 57, 53, 0.6);
    }
    
    /* Input fields - Dark with good contrast */
    .stTextInput > div > div > input,
    .stSelectbox > div > div > select,
    .stTextArea > div > div > textarea {
        background: #2a2a2a !important;
        border: 1px solid #404040 !important;
        border-radius: 8px !important;
        color: #e0e0e0 !important;
    }
    
    /* Fix white background on inputs */
    input, select, textarea {
        background-color: #2a2a2a !important;
        color: #e0e0e0 !important;
    }
    
    /* Fix dropdown menus */
    .stSelectbox div[data-baseweb="select"] > div {
        background-color: #2a2a2a !important;
        color: #e0e0e0 !important;
    }
    
    /* Fix text areas */
    .stTextArea textarea {
        background-color: #2a2a2a !important;
        color: #e0e0e0 !important;
    }
    
    /* Fix all white backgrounds */
    div[data-baseweb="select"] {
        background-color: #2a2a2a !important;
    }
    
    div[data-baseweb="input"] {
        background-color: #2a2a2a !important;
    }
    
    /* Fix code/preview boxes */
    pre, .stCodeBlock {
        background-color: #2a2a2a !important;
        color: #e0e0e0 !important;
    }
    
    /* Success/Error/Warning/Info boxes - Dark backgrounds */
    .stSuccess {
        background: #1a1a1a;
        color: #4caf50 !important;
        border-left: 4px solid #4caf50;
    }
    
    .stError {
        background: #1a1a1a;
        color: #f44336 !important;
        border-left: 4px solid #f44336;
    }
    
    .stWarning {
        background: #1a1a1a;
        color: #ff9800 !important;
        border-left: 4px solid #ff9800;
    }
    
    .stInfo {
        background: #1a1a1a;
        color: #2196f3 !important;
        border-left: 4px solid #2196f3;
    }
    
    /* Fix white text on white background */
    .stSuccess *, .stError *, .stWarning *, .stInfo * {
        color: #e0e0e0 !important;
    }
    
    /* Images */
    img {
        border-radius: 8px;
        border: 1px solid #404040;
    }
    
    /* Expander */
    div[data-testid="stExpander"] {
        background: #1a1a1a;
        border-radius: 8px;
        border: 1px solid #404040;
    }
    
    /* Text color - ensure good contrast */
    p, span, label, div {
        color: #e0e0e0 !important;
    }
    
    /* Divider */
    hr {
        border-color: #404040;
        margin: 1.5rem 0;
    }
    
    /* Code blocks */
    code {
        background: #2a2a2a;
        border: 1px solid #404040;
        border-radius: 4px;
        padding: 0.2rem 0.5rem;
        color: #4caf50;
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background: #1a1a1a !important;
        border: 2px dashed #404040;
        border-radius: 8px;
        padding: 1rem;
    }
    
    [data-testid="stFileUploader"] * {
        color: #e0e0e0 !important;
    }
    
    [data-testid="stFileUploader"] section {
        background: #1a1a1a !important;
    }
    
    [data-testid="stFileUploader"] button {
        background: #2a2a2a !important;
        color: #e0e0e0 !important;
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1a1a1a;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #404040;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #505050;
    }
    
    /* Force dark on all possible white backgrounds */
    [class*="st"] {
        background-color: transparent !important;
    }
    
    /* Specific overrides for containers */
    .element-container, .stMarkdown, .stText {
        background-color: transparent !important;
    }
    
    /* Fix any remaining white boxes */
    div[role="textbox"] {
        background-color: #2a2a2a !important;
        color: #e0e0e0 !important;
    }
    
    /* Fix dropdown options */
    ul[role="listbox"] {
        background-color: #2a2a2a !important;
    }
    
    li[role="option"] {
        background-color: #2a2a2a !important;
        color: #e0e0e0 !important;
    }
    
    li[role="option"]:hover {
        background-color: #404040 !important;
    }
    
    /* Nuclear option - force dark on everything */
    * {
        background-color: transparent !important;
    }
    
    /* Then re-apply specific backgrounds */
    .stApp, .main, section, .block-container {
        background: #1a1a1a !important;
        background-color: #1a1a1a !important;
    }
    
    input, select, textarea, pre, code {
        background: #2a2a2a !important;
        background-color: #2a2a2a !important;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #e53935 0%, #c62828 100%) !important;
        background-color: #e53935 !important;
    }
    
    [data-testid="stFileUploader"] section {
        background: #1a1a1a !important;
        background-color: #1a1a1a !important;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.title("🚨 Guardian Gaze - Alert System")
st.markdown("**AI-Powered Fall Detection & Emergency Alert System**")
st.markdown("---")

# Video Input Section
st.markdown("### 📹 Video Input")

video_col1, video_col2 = st.columns(2)

with video_col1:
    st.markdown("**📁 Browse Local Video**")
    
    # Initialize session state for selected file
    if 'selected_file_path' not in st.session_state:
        st.session_state.selected_file_path = ""
    
    # File browser button
    if st.button("🗂️ Open File Browser", key="browse_button", use_container_width=True):
        try:
            from tkinter import Tk, filedialog
            
            # Create Tk root window (hidden)
            root = Tk()
            root.withdraw()
            root.wm_attributes('-topmost', 1)
            
            # Open file dialog
            file_path = filedialog.askopenfilename(
                title="Select Video File",
                filetypes=[
                    ("Video Files", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv"),
                    ("MP4 Files", "*.mp4"),
                    ("AVI Files", "*.avi"),
                    ("MOV Files", "*.mov"),
                    ("All Files", "*.*")
                ]
            )
            
            if file_path:
                st.session_state.selected_file_path = file_path
                st.rerun()
            
            root.destroy()
        except Exception as e:
            st.error(f"❌ Error opening file browser: {str(e)}")
            st.caption("Fallback: Enter path manually below")
    
    # Text input for manual path entry
    local_video_path = st.text_input(
        "Or enter full path manually:",
        value=st.session_state.selected_file_path,
        placeholder="C:/Users/YourName/Videos/fall_video.mp4",
        key="local_video_path",
        help="Enter the complete path to your video file"
    )
    
    if local_video_path:
        video_path = Path(local_video_path)
        
        if video_path.exists() and video_path.is_file():
            # Check if it's a video file
            if video_path.suffix.lower() in ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']:
                st.success(f"✅ Found: {video_path.name}")
                
                # Show video info
                file_size = video_path.stat().st_size / (1024 * 1024)  # MB
                st.info(f"📊 Size: {file_size:.2f} MB")
                st.caption(f"📁 Path: {video_path}")
                
                if st.button("🎬 Process This Video", key="process_local"):
                    st.warning("🔄 Video processing feature - Coming soon!")
                    st.info(f"Will process: {video_path}")
            else:
                st.error(f"❌ Not a video file: {video_path.suffix}")
                st.caption("Supported: .mp4, .avi, .mov, .mkv, .wmv, .flv")
        else:
            st.error("❌ File not found")
            st.caption("Check the path and try again")
    else:
        st.caption("💡 Click 'Open File Browser' to navigate your drives")

with video_col2:
    st.markdown("**📤 Upload New Video**")
    
    uploaded_file = st.file_uploader(
        "Choose a video file",
        type=["mp4", "avi", "mov", "mkv"],
        key="video_uploader",
        help="Upload a video file for fall detection analysis"
    )
    
    if uploaded_file is not None:
        st.success(f"✅ Uploaded: {uploaded_file.name}")
        
        # Show file info
        file_size = uploaded_file.size / (1024 * 1024)  # MB
        st.info(f"📊 Size: {file_size:.2f} MB")
        
        # Save uploaded file
        if st.button("💾 Save & Process", key="save_upload"):
            with st.spinner("Saving video..."):
                try:
                    # Create uploads folder if not exists
                    upload_folder = Path("data/uploads")
                    upload_folder.mkdir(parents=True, exist_ok=True)
                    
                    # Save file
                    save_path = upload_folder / uploaded_file.name
                    with open(save_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    st.success(f"✅ Saved to: {save_path}")
                    st.info("🔄 Video processing feature - Coming soon!")
                except Exception as e:
                    st.error(f"❌ Error saving file: {str(e)}")

st.markdown("---")

# Alert Configuration
st.sidebar.header("📱 Alert Configuration")
phone_number = st.sidebar.text_input("Phone Number", value="+919873471606")
incident_type = st.sidebar.selectbox("Incident Type", ["Fall", "Medical Distress", "Fire", "Intrusion"])
severity = st.sidebar.slider("Severity", 0, 100, 85)
location = st.sidebar.text_input("Location", value="Living Room Camera - Manyata Tech Park H2")

st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Twilio Status")
st.sidebar.success("✅ Connected")
st.sidebar.write("Account: ACfc1c...61ae5")
st.sidebar.write("From: +19788181595")

# Evidence Snapshots Section
evidence_col1, evidence_col2 = st.columns([3, 1])

with evidence_col1:
    st.markdown("### 📸 Incident Evidence")

with evidence_col2:
    if st.button("🔄 Refresh", use_container_width=True):
        st.rerun()

# Try to load sample snapshots
snapshot_dir = Path("logs/snips")
if snapshot_dir.exists():
    # Get all incident folders
    incident_folders = sorted([f for f in snapshot_dir.iterdir() if f.is_dir()], 
                             key=lambda x: x.stat().st_mtime, reverse=True)
    
    if incident_folders:
        # Incident selector
        incident_names = [f.name for f in incident_folders]
        selected_incident_name = st.selectbox(
            "Select Incident:",
            options=incident_names,
            index=0,
            help="Choose an incident to view its evidence snapshots"
        )
        
        # Get selected incident folder
        selected_incident = snapshot_dir / selected_incident_name
        snapshots = sorted(list(selected_incident.glob("*.jpg")) + list(selected_incident.glob("*.png")))
        
        if snapshots:
            st.write(f"**Incident ID:** `{selected_incident_name}`")
            st.write(f"**Snapshots Found:** {len(snapshots)}")
            
            # Display snapshots in a grid
            cols = st.columns(4)
            for idx, snapshot_path in enumerate(snapshots[:4]):  # Show up to 4 snapshots
                with cols[idx]:
                    try:
                        img = Image.open(snapshot_path)
                        st.image(img, caption=f"Frame {idx+1}", use_container_width=True)
                        st.caption(f"📁 {snapshot_path.name}")
                    except Exception as e:
                        st.error(f"Error: {e}")
            
            # Show additional snapshots if more than 4
            if len(snapshots) > 4:
                with st.expander(f"📷 View All {len(snapshots)} Snapshots"):
                    all_cols = st.columns(4)
                    for idx, snapshot_path in enumerate(snapshots):
                        with all_cols[idx % 4]:
                            try:
                                img = Image.open(snapshot_path)
                                st.image(img, caption=f"Frame {idx+1}", use_container_width=True)
                            except Exception as e:
                                st.error(f"Error: {e}")
        else:
            st.info("📷 No snapshots found in this incident folder")
    else:
        st.info("📷 No incident folders found. Snapshots will appear here after detection.")
else:
    st.info("📷 Evidence folder not found. Run fall detection to capture snapshots.")
    
    # Show sample placeholder
    st.markdown("**Sample Evidence Layout:**")
    placeholder_cols = st.columns(4)
    for i in range(4):
        with placeholder_cols[i]:
            st.markdown(f"""
            <div style="background-color: #f0f0f0; padding: 20px; text-align: center; border-radius: 5px;">
                <p style="color: #666;">📷</p>
                <p style="color: #666; font-size: 12px;">Frame {i+1}</p>
            </div>
            """, unsafe_allow_html=True)

st.markdown("---")

# Emergency Services Section
st.markdown("### 🚑 Emergency Services")

emergency_col1, emergency_col2 = st.columns(2)

with emergency_col1:
    st.markdown("**🏥 Nearest Hospital to Manyata Tech Park:**")
    st.info("""
    **Columbia Asia Hospital - Hebbal**
    
    📍 Address: Kirloskar Business Park, Hebbal, Bangalore
    📞 Phone: 080-6821 5000
    🚗 Distance: 2.5 km from Manyata Tech Park
    ⏱️ ETA: 8-10 minutes
    """)
    
    if st.button("🚑 Alert Hospital", type="secondary", use_container_width=True):
        st.warning("🚑 Hospital alert feature (Coming Soon)")
        st.info("This will notify Columbia Asia Hospital - Hebbal about the emergency")

with emergency_col2:
    st.markdown("**📧 Email Alert:**")
    st.write("Send incident report via email")
    
    email_recipient = st.text_input(
        "Recipient Email:",
        value="youreachedashwin@gmail.com",
        key="email_recipient"
    )
    
    if st.button("📧 Send Email Alert", type="secondary", use_container_width=True):
        with st.spinner("Preparing email..."):
            # Create email content
            email_subject = f"🚨 Guardian Gaze Alert: {incident_type} Detected"
            email_text = f"""
🚨 GUARDIAN GAZE EMERGENCY ALERT

Incident Details:
- Type: {incident_type}
- Severity: {severity}/100
- Location: {location}
- Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Recommended Actions:
1. Check the monitoring dashboard immediately
2. Review incident evidence snapshots
3. Contact emergency services if required
4. Dispatch response team to location

🏥 Nearest Hospital:
Columbia Asia Hospital - Hebbal
📍 Kirloskar Business Park, Hebbal, Bangalore
📞 080-6821 5000
🚗 Distance: 2.5 km (8-10 minutes)

⚠️ Emergency Contacts:
Emergency Services: 112
Ambulance: 108
Primary Contact: +919873471606
Secondary Contact: +919488154007

---
This is an automated alert from Guardian Gaze AI Monitoring System.
For assistance, contact the control center immediately.
"""
            
            # Send via Gmail SMTP
            try:
                import smtplib
                from email.mime.text import MIMEText
                from email.mime.multipart import MIMEMultipart
                import os
                from dotenv import load_dotenv
                
                load_dotenv()
                
                gmail_user = os.getenv("GMAIL_USER")
                gmail_password = os.getenv("GMAIL_PASSWORD")
                
                if gmail_user and gmail_password:
                    # Create message
                    message = MIMEMultipart()
                    message["From"] = f"Guardian Gaze Alert System <{gmail_user}>"
                    message["To"] = email_recipient
                    message["Subject"] = email_subject
                    
                    # Add body
                    message.attach(MIMEText(email_text, "plain"))
                    
                    # Send email
                    with smtplib.SMTP("smtp.gmail.com", 587) as server:
                        server.starttls()
                        server.login(gmail_user, gmail_password)
                        server.send_message(message)
                    
                    st.success(f"✅ Email sent successfully to {email_recipient}!")
                    st.info(f"📧 Sent from: {gmail_user}")
                    st.balloons()
                    
                    # Show email preview
                    with st.expander("📄 View Sent Email Content"):
                        st.markdown(f"**Subject:** {email_subject}")
                        st.markdown(f"**To:** {email_recipient}")
                        st.markdown(f"**From:** {gmail_user}")
                        st.text_area("Email Body:", email_text, height=300, key="email_body_sent")
                else:
                    st.error("❌ Gmail credentials not found in .env file")
                    st.info("Please add GMAIL_USER and GMAIL_PASSWORD to .env file")
                
            except smtplib.SMTPAuthenticationError:
                st.error("❌ Authentication failed - Check Gmail credentials")
                st.info("Make sure to use App Password if 2FA is enabled")
            except Exception as e:
                st.error(f"❌ Error sending email: {str(e)}")
                
                # Show the email content for manual sending
                with st.expander("📄 View Email Content (Manual Send)"):
                    st.markdown(f"**Subject:** {email_subject}")
                    st.markdown(f"**To:** {email_recipient}")
                    st.text_area("Email Body:", email_text, height=400, key="email_body_error")
                    st.info("💡 Copy and send manually")

st.markdown("---")

# Main content
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📞 Voice Call Alert")
    st.write("Send automated voice call with incident details")
    
    if st.button("📞 Send Voice Call", type="primary", use_container_width=True):
        with st.spinner("Calling..."):
            try:
                voice_client = VoiceClient()
                
                result = asyncio.run(
                    voice_client.make_emergency_call(
                        to=phone_number,
                        incident_type=incident_type,
                        severity=severity,
                        location=location,
                        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    )
                )
                
                if result:
                    st.success(f"✅ Voice call sent to {phone_number}!")
                    st.info(f"📞 Call dispatched at {datetime.now().strftime('%H:%M:%S')}")
                    st.balloons()
                else:
                    st.error("❌ Voice call failed")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

with col2:
    st.markdown("### 📱 SMS Alert")
    st.write("Send SMS text message with incident details")
    
    if st.button("📱 Send SMS", type="primary", use_container_width=True):
        with st.spinner("Sending SMS..."):
            try:
                sms_client = SMSClient()
                
                message = f"""🚨 GUARDIAN GAZE ALERT

Type: {incident_type}
Severity: {severity}/100
Location: {location}

Immediate action required.
Check monitoring system.

Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}"""
                
                result = asyncio.run(
                    sms_client.send(
                        to=phone_number,
                        message=message
                    )
                )
                
                if result:
                    st.success(f"✅ SMS sent to {phone_number}!")
                    st.info(f"📱 Message delivered at {datetime.now().strftime('%H:%M:%S')}")
                    st.balloons()
                else:
                    st.error("❌ SMS failed")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# Incident Preview
st.markdown("---")
st.markdown("### 📋 Alert Preview")

preview_col1, preview_col2 = st.columns(2)

with preview_col1:
    st.markdown("**Voice Call Message:**")
    st.code(f"""URGENT ALERT. This is Guardian Gaze AI monitoring system.

A {incident_type} has been detected at {location}.

Severity level: {severity} out of 100.

Time of incident: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}.

Immediate operator action is required.

Please check the monitoring dashboard and respond accordingly.

This is an automated alert. For assistance, contact the control center.""")

with preview_col2:
    st.markdown("**SMS Message:**")
    st.code(f"""🚨 GUARDIAN GAZE ALERT

Type: {incident_type}
Severity: {severity}/100
Location: {location}

Immediate action required.
Check monitoring system.

Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}""")

# Footer
st.markdown("---")
st.markdown("### 🎯 Quick Test")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🧪 Test Both Alerts", use_container_width=True):
        with st.spinner("Sending both alerts..."):
            try:
                # Send SMS
                sms_client = SMSClient()
                sms_result = asyncio.run(
                    sms_client.send(
                        to=phone_number,
                        message=f"🚨 TEST ALERT: {incident_type} at {location}. Severity: {severity}/100"
                    )
                )
                
                # Send Voice Call
                voice_client = VoiceClient()
                voice_result = asyncio.run(
                    voice_client.make_emergency_call(
                        to=phone_number,
                        incident_type=incident_type,
                        severity=severity,
                        location=location,
                        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    )
                )
                
                if sms_result and voice_result:
                    st.success("✅ Both alerts sent successfully!")
                    st.balloons()
                else:
                    st.warning("⚠️ Some alerts may have failed")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

with col2:
    st.info("📞 Voice + 📱 SMS")
    st.write("Sends both alerts")

with col3:
    st.write(f"**Target:** {phone_number}")
    st.write(f"**Severity:** {severity}/100")

st.markdown("---")
st.caption("Guardian Gaze Alert System | Powered by Twilio")
