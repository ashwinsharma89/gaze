"""
Test video 2.mp4 processing.
"""

import asyncio
import sys

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.orchestrator import IncidentOrchestrator
from src.models import Contact, ContactPriority, ReportingChannel


async def main():
    """Process video 2.mp4."""
    
    video_path = r"C:\Users\asharm08\OneDrive - dentsu\Desktop\windsurf\storage\Guardian Gaze\tests\fixtures\videos\2.mp4"
    
    print("=" * 70)
    print("GUARDIAN GAZE - Video 2.mp4 Analysis")
    print("=" * 70)
    print()
    print(f"📹 Video: {video_path}")
    print()
    
    # Setup contacts
    contacts = [
        Contact(
            name="Test Contact",
            priority=ContactPriority.PRIMARY,
            email="test@example.com",
            phone="+1234567890",
            preferred_channels=[
                ReportingChannel.EMAIL,
                ReportingChannel.SMS
            ]
        )
    ]
    
    print(f"✅ Contacts configured: {len(contacts)} contact(s)")
    print()
    
    # Initialize orchestrator
    print("🚀 Initializing orchestrator...")
    orchestrator = IncidentOrchestrator(contacts=contacts)
    print("✅ Orchestrator ready")
    print()
    
    # Process video
    print("🎬 Starting video processing...")
    print("-" * 70)
    
    try:
        incident = await orchestrator.process_video(
            video_path=video_path,
            context={
                "location": "Test Room - Video 2",
                "camera_id": "TEST-CAM-002"
            }
        )
        
        print()
        print("=" * 70)
        print("PROCESSING COMPLETE")
        print("=" * 70)
        print()
        
        # Display results
        print(f"📊 Incident ID: {incident.incident_id}")
        print(f"📊 Status: {incident.status.value}")
        print(f"📊 Frames Analyzed: {len(incident.frames)}")
        print(f"📊 Detections: {len(incident.detections)}")
        print()
        
        if incident.qualification:
            print("🔍 INCIDENT DETECTED!")
            print("-" * 70)
            print(f"Type: {incident.qualification.incident_type.value}")
            print(f"Severity: {incident.qualification.severity_level.value.upper()}")
            print(f"Score: {incident.qualification.severity_score}/100")
            print(f"Confidence: {incident.qualification.confidence:.0%}")
            print()
            print("Reasoning:")
            print(incident.qualification.reasoning)
            print()
            
            if incident.synopsis:
                print("📝 SYNOPSIS:")
                print("-" * 70)
                print(f"Title: {incident.synopsis.title}")
                print(f"Summary: {incident.synopsis.summary}")
                print()
                print("Key Observations:")
                for obs in incident.synopsis.key_observations:
                    print(f"  • {obs}")
                print()
                print("Recommended Actions:")
                for action in incident.synopsis.recommended_actions[:3]:
                    print(f"  • {action}")
                print()
            
            if incident.reported_channels:
                print(f"📧 Reports Sent: {len(incident.reported_channels)} channel(s)")
                for channel in incident.reported_channels:
                    print(f"  ✓ {channel}")
            else:
                print("ℹ️  No reports sent (dry-run mode)")
        else:
            print("✅ NO INCIDENTS DETECTED")
            print("-" * 70)
            print("The video shows normal, safe activities.")
            print("No concerning behavior or safety incidents were identified.")
        
        print()
        print("=" * 70)
        
    except FileNotFoundError:
        print()
        print("❌ ERROR: Video file not found!")
        print(f"   Path: {video_path}")
        print()
        print("Please ensure the video file exists at the specified location.")
        
    except Exception as e:
        print()
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
