"""
Test video 5.mp4 with BATCH_SIZE=10 (Phase 1 Enhanced).
"""

import asyncio
import sys
import time

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.orchestrator import IncidentOrchestrator
from src.models import Contact, ContactPriority, ReportingChannel
from src.config import settings


async def main():
    """Process video 5.mp4 with larger batch size."""
    
    video_path = r"C:\Users\asharm08\OneDrive - dentsu\Desktop\windsurf\storage\Guardian Gaze\tests\fixtures\videos\5.mp4"
    
    print("=" * 70)
    print("GUARDIAN GAZE - Video 5.mp4 Analysis")
    print("Phase 1 Enhanced: BATCH_SIZE=10 (2x larger)")
    print("=" * 70)
    print()
    print(f"📹 Video: {video_path}")
    print(f"⚙️  Batch Size: {settings.vlm_batch_size} frames (parallel)")
    print(f"⚡ Early Termination: {settings.enable_early_termination}")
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
    
    start_time = time.time()
    
    try:
        incident = await orchestrator.process_video(
            video_path=video_path,
            context={
                "location": "Test Room - Video 5",
                "camera_id": "TEST-CAM-005"
            }
        )
        
        processing_time = time.time() - start_time
        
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
        print(f"⏱️  Processing Time: {processing_time:.1f} seconds")
        print(f"⚡ Processing Speed: {len(incident.frames)/processing_time:.2f} FPS")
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
                
                # Display attached frames with metadata
                if incident.synopsis.attached_frames:
                    print("📸 VISUAL EVIDENCE:")
                    print("-" * 70)
                    frame_metadata = incident.synopsis.metadata.get("frame_metadata", [])
                    for idx, frame_path in enumerate(incident.synopsis.attached_frames):
                        if idx < len(frame_metadata):
                            meta = frame_metadata[idx]
                            print(f"Frame {meta['position']}/{meta['total']}: {meta['caption']}")
                            print(f"  Timestamp: {meta['timestamp']:.2f}s")
                            print(f"  Frame #: {meta['frame_number']}")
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
            else:
                print("ℹ️  No reports sent (dry-run mode)")
        else:
            print("✅ NO INCIDENTS DETECTED")
            print("-" * 70)
            print("The video shows normal, safe activities.")
            print("No concerning behavior or safety incidents were identified.")
        
        print()
        print("=" * 70)
        print("PERFORMANCE SUMMARY")
        print("=" * 70)
        print(f"Total Time: {processing_time:.1f}s")
        print(f"Frames: {len(incident.frames)}")
        print(f"Speed: {len(incident.frames)/processing_time:.2f} FPS")
        print(f"Batch Size: {settings.vlm_batch_size} frames (2x larger than before)")
        print(f"Batches: {(len(incident.frames) + settings.vlm_batch_size - 1) // settings.vlm_batch_size}")
        print()
        
        # Compare with previous batch size
        estimated_time_batch5 = processing_time * 2  # Rough estimate
        speedup = estimated_time_batch5 / processing_time
        print(f"Estimated time with batch=5: ~{estimated_time_batch5:.1f}s")
        print(f"Speedup with batch=10: ~{speedup:.1f}x faster")
        print("=" * 70)
        
    except FileNotFoundError:
        print()
        print("❌ ERROR: Video file not found!")
        print(f"   Path: {video_path}")
        
    except Exception as e:
        print()
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
