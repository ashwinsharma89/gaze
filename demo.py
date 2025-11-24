"""
Guardian Gaze - Demo Script
Demonstrates the complete incident detection and reporting pipeline.
"""

import asyncio
import sys
from pathlib import Path

# Fix Windows console encoding for emojis
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.config import settings
from src.core.orchestrator import IncidentOrchestrator
from src.models import Contact, ContactPriority, ReportingChannel
from src.utils import logger


async def main():
    """Run demo of Guardian Gaze system."""
    
    print("=" * 70)
    print("GUARDIAN GAZE - AI-Powered Elderly Care Monitoring System")
    print("=" * 70)
    print()
    
    # Check configuration
    if not settings.anthropic_api_key and not settings.openai_api_key:
        print("❌ ERROR: No AI API keys configured!")
        print("Please set ANTHROPIC_API_KEY or OPENAI_API_KEY in your .env file")
        return
    
    print(f"✅ Configuration loaded")
    print(f"   VLM Provider: {settings.vlm_provider}")
    print(f"   VLM Model: {settings.vlm_model}")
    print(f"   Frame Rate: {settings.video_frame_rate} FPS")
    print()
    
    # Create demo contacts
    contacts = [
        Contact(
            name="Primary Caregiver",
            priority=ContactPriority.PRIMARY,
            email="caregiver@example.com",
            phone="+1234567890",
            whatsapp="+1234567890",
            preferred_channels=[
                ReportingChannel.EMAIL,
                ReportingChannel.WHATSAPP,
                ReportingChannel.SMS
            ]
        ),
        Contact(
            name="Family Member",
            priority=ContactPriority.SECONDARY,
            email="family@example.com",
            phone="+0987654321",
            preferred_channels=[
                ReportingChannel.EMAIL,
                ReportingChannel.SMS
            ]
        )
    ]
    
    print(f"✅ Contacts configured: {len(contacts)} contacts")
    for contact in contacts:
        print(f"   - {contact.name} ({contact.priority.value}): {', '.join(c.value for c in contact.preferred_channels)}")
    print()
    
    # Initialize orchestrator
    print("🚀 Initializing Incident Orchestrator...")
    orchestrator = IncidentOrchestrator(contacts=contacts)
    print("✅ Orchestrator initialized")
    print()
    
    # Demo video path (you would replace this with an actual video)
    demo_video_path = settings.test_video_path + "/sample_elderly_care.mp4"
    
    # Check if demo video exists
    if not Path(demo_video_path).exists():
        print(f"⚠️  Demo video not found: {demo_video_path}")
        print()
        print("To run the full demo:")
        print("1. Place a test video in: tests/fixtures/videos/")
        print("2. Name it: sample_elderly_care.mp4")
        print("3. Run this script again")
        print()
        print("For now, showing system architecture...")
        print()
        
        # Show architecture
        print("=" * 70)
        print("SYSTEM ARCHITECTURE")
        print("=" * 70)
        print()
        print("Pipeline Flow:")
        print("  1. 📹 Video Input → Frame Extraction")
        print("  2. 👁️  Monitoring Agent → VLM Analysis (Claude/GPT-4)")
        print("  3. ✅ Qualification Agent → Severity Scoring (0-100)")
        print("  4. 📝 Synopsis Agent → Report Generation")
        print("  5. 📧 Reporting Agent → Multi-Channel Delivery")
        print()
        print("Agents:")
        print(f"  ✓ Monitoring Agent: {orchestrator.monitoring_agent.agent_name}")
        print(f"  ✓ Qualification Agent: {orchestrator.qualification_agent.agent_name}")
        print(f"  ✓ Synopsis Agent: {orchestrator.synopsis_agent.agent_name}")
        print(f"  ✓ Reporting Agent: {orchestrator.reporting_agent.agent_name}")
        print()
        print("Communication Channels:")
        print("  ✓ Email (SendGrid)")
        print("  ✓ SMS (Twilio)")
        print("  ✓ WhatsApp (Twilio)")
        print("  ✓ Voice Calls (Twilio) [Optional]")
        print()
        return
    
    # Process video
    print(f"📹 Processing video: {demo_video_path}")
    print()
    
    try:
        incident = await orchestrator.process_video(
            video_path=demo_video_path,
            context={
                "location": "Living Room",
                "camera_id": "CAM-001"
            },
            contacts=contacts
        )
        
        print()
        print("=" * 70)
        print("PROCESSING COMPLETE")
        print("=" * 70)
        print()
        print(f"Incident ID: {incident.incident_id}")
        print(f"Status: {incident.status.value}")
        print(f"Frames Analyzed: {len(incident.frames)}")
        print(f"Detections: {len(incident.detections)}")
        print()
        
        if incident.qualification:
            print("Qualification:")
            print(f"  Incident Type: {incident.qualification.incident_type.value}")
            print(f"  Severity: {incident.qualification.severity_level.value} ({incident.qualification.severity_score}/100)")
            print(f"  Confidence: {incident.qualification.confidence:.0%}")
            print()
        
        if incident.synopsis:
            print("Synopsis:")
            print(f"  Title: {incident.synopsis.title}")
            print(f"  Summary: {incident.synopsis.summary}")
            print()
        
        if incident.reported_channels:
            print(f"Reports Sent: {len(incident.reported_channels)} channels")
            for channel in incident.reported_channels:
                print(f"  ✓ {channel}")
        else:
            print("No reports sent (no valid incident detected or no contacts configured)")
        
        print()
        
    except Exception as e:
        print(f"❌ Error processing video: {str(e)}")
        logger.error(f"Demo error: {str(e)}", exc_info=True)


if __name__ == "__main__":
    asyncio.run(main())
