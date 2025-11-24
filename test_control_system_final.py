"""
Test complete control system with CORRECT fall frames.
This demonstrates the full workflow:
1. Evidence capture from actual VLM detection frames
2. Control center activation (severity > 70)
3. Operator alerts (voice, WhatsApp, email)
4. Emergency services notification (if severity >= 90)
"""

import asyncio
from datetime import datetime
from uuid import uuid4

from src.control_system import ControlCenter
from src.core.evidence_capture import EvidenceCapture
from src.models import IncidentSeverity, IncidentSynopsis, IncidentType


async def test_complete_control_system():
    """Test complete control system with real fall detection."""
    
    print("=" * 70)
    print("GUARDIAN GAZE CONTROL SYSTEM - COMPLETE TEST")
    print("=" * 70)
    print()
    
    # Initialize systems
    print("Initializing systems...")
    evidence_capture = EvidenceCapture()
    control_center = ControlCenter()
    print("✅ Systems initialized")
    print()
    
    # Simulate fall incident from video 1.mp4
    print("=" * 70)
    print("SIMULATING FALL INCIDENT (Video 1.mp4)")
    print("=" * 70)
    print()
    
    incident_id = uuid4()
    video_path = r"tests\fixtures\videos\1.mp4"
    
    # ACTUAL fall detection frames from VLM analysis (VIDEO_1_TEST_RESULTS.md)
    # Frame 225 (7.51s) - FALL detected (85% confidence)
    # Frame 234 (7.81s) - FALL detected (85% confidence)
    # Frame 243 (8.11s) - FALL detected (85% confidence)
    detection_frames = [225, 234, 243, 249]  # Add last frame for person on ground
    
    print(f"Incident ID: {incident_id}")
    print(f"Video: {video_path}")
    print(f"Fall detected in frames: {detection_frames[:3]}")
    print(f"  Frame 225 (7.51s) - FALL detected (85% confidence)")
    print(f"  Frame 234 (7.81s) - FALL detected (85% confidence)")
    print(f"  Frame 243 (8.11s) - FALL detected (85% confidence)")
    print()
    
    # STEP 1: Capture evidence from ACTUAL fall frames
    print("=" * 70)
    print("STEP 1: CAPTURING EVIDENCE FROM ACTUAL FALL FRAMES")
    print("=" * 70)
    print()
    
    print("📸 Capturing 4 snapshots from ACTUAL VLM detection frames...")
    evidence_paths = evidence_capture.capture_fall_evidence(
        video_path=video_path,
        incident_id=incident_id,
        detection_frames=detection_frames,
        num_snapshots=4
    )
    
    if evidence_paths:
        print(f"✅ Evidence captured: {len(evidence_paths)} snapshots")
        for i, path in enumerate(evidence_paths, 1):
            print(f"   {i}. Frame {detection_frames[i-1]} - {['Fall initiation', 'Fall in progress', 'Fall in progress', 'Person on ground'][i-1]}")
    else:
        print("❌ Evidence capture failed")
        return
    
    print()
    
    # STEP 2: Create incident synopsis
    print("=" * 70)
    print("STEP 2: CREATING INCIDENT SYNOPSIS")
    print("=" * 70)
    print()
    
    synopsis = IncidentSynopsis(
        incident_id=incident_id,
        incident_type=IncidentType.FALL,
        severity_level=IncidentSeverity.MAJOR,
        title="MAJOR FALL DETECTED - Control Center Action Required",
        summary="Elderly person has fallen and is lying motionless on the floor at Manyata Tech Park H2 Building.",
        detailed_description="A major fall incident has been detected through AI vision analysis at 7.51s in the video. The person fell in an uncontrolled manner and is currently lying motionless on the floor. Multiple detection frames (225, 234, 243) confirm the fall. The incident occurred at Living Room Camera in Manyata Tech Park H2 Building. Immediate medical attention and control center intervention is required.",
        timestamp=datetime.now(),
        location="Living Room Camera - Manyata Tech Park H2",
        key_observations=[
            "Person lying motionless on floor",
            "Uncontrolled fall movement detected",
            "No recovery attempt after 3 seconds",
            "High confidence detection (85%)",
            "Multiple consecutive frame detections (3 frames)"
        ],
        recommended_actions=[
            "Dispatch on-site medical team immediately",
            "Call emergency services (112)",
            "Contact family members",
            "Do not move person if injury suspected",
            "Monitor vital signs if possible"
        ],
        metadata={
            "severity_score": 85,  # > 70, will trigger control center
            "confidence": 0.85,
            "frames_analyzed": 28,
            "detection_count": 3,
            "detection_frames": detection_frames[:3],
            "evidence_snapshots": len(evidence_paths),
            "facility": "Manyata Tech Park H2 Building"
        }
    )
    
    severity_score = synopsis.metadata.get("severity_score", 0)
    
    print(f"✅ Incident synopsis created:")
    print(f"   Severity: {severity_score}/100 ({synopsis.severity_level.value})")
    print(f"   Type: {synopsis.incident_type.value}")
    print(f"   Location: {synopsis.location}")
    print(f"   Detection Frames: {detection_frames[:3]}")
    print()
    
    # STEP 3: Check control center trigger
    print("=" * 70)
    print("STEP 3: CONTROL CENTER TRIGGER CHECK")
    print("=" * 70)
    print()
    
    print(f"🎯 Severity Score: {severity_score}")
    print(f"🎯 Threshold: > 70")
    print(f"🎯 Control Center: {'✅ ACTIVATED' if severity_score > 70 else '❌ NOT ACTIVATED'}")
    print()
    
    if severity_score <= 70:
        print("⚠️  Severity below threshold. Control center not activated.")
        return
    
    # STEP 4: Activate control center
    print("=" * 70)
    print("STEP 4: ACTIVATING CONTROL CENTER")
    print("=" * 70)
    print()
    
    print("🚨 MAJOR INCIDENT - Activating Guardian Gaze Control Center...")
    print()
    
    results = await control_center.handle_severe_incident(
        synopsis=synopsis,
        evidence_paths=evidence_paths
    )
    
    # Display results
    print()
    print("=" * 70)
    print("CONTROL CENTER RESPONSE RESULTS")
    print("=" * 70)
    print()
    
    print(f"📊 Incident ID: {results['incident_id']}")
    print(f"📊 Severity: {results['severity']}/100")
    print(f"📊 Handled: {results['handled']}")
    print(f"📊 Timestamp: {results['timestamp']}")
    print()
    
    # Operator alerts
    print("👥 OPERATOR ALERTS:")
    print("-" * 70)
    for operator_result in results.get("operator_alerts", []):
        operator_name = operator_result["operator"]
        phone = operator_result["phone"]
        alerts = operator_result["alerts"]
        
        print(f"\n{operator_name} ({phone}):")
        
        voice_status = "✅ Sent" if alerts.get("voice_call") else "❌ Failed"
        print(f"  📞 Voice Call: {voice_status}")
        
        whatsapp_status = "✅ Sent" if alerts.get("whatsapp") else "❌ Failed"
        print(f"  📱 WhatsApp: {whatsapp_status}")
        
        email_status = "✅ Sent" if alerts.get("email") else "❌ Failed"
        print(f"  📧 Email: {email_status}")
    
    print()
    
    # Emergency services
    if results.get("emergency_services"):
        print("🚑 EMERGENCY SERVICES:")
        print("-" * 70)
        for service in results["emergency_services"]:
            print(f"  {service['service']}: {service['status']}")
            print(f"    Number: {service['number']}")
        print()
    
    # Summary
    print("=" * 70)
    print("✅ CONTROL SYSTEM TEST COMPLETE")
    print("=" * 70)
    print()
    
    print("📋 SUMMARY:")
    print(f"  • Evidence captured: {len(evidence_paths)} snapshots from ACTUAL fall frames")
    print(f"  • Detection frames: {detection_frames[:3]}")
    print(f"  • Evidence location: logs/snips/{incident_id}/")
    print(f"  • Operators alerted: {len(results.get('operator_alerts', []))}")
    print(f"  • Severity: {severity_score}/100 (MAJOR)")
    print(f"  • Location: Manyata Tech Park H2 Building")
    print()
    
    print("📞 OPERATOR PHONES:")
    print("  Operators should receive:")
    print("  1. Voice call with emergency details")
    print("  2. WhatsApp alert with action items")
    print("  3. Email with 4 evidence snapshots attached")
    print()
    
    print("📂 EVIDENCE FILES (ACTUAL FALL FRAMES):")
    print(f"  Location: C:\\Users\\asharm08\\OneDrive - dentsu\\Desktop\\windsurf\\storage\\Guardian Gaze\\logs\\snips\\{incident_id}")
    print("  Files:")
    print(f"    • fall_snapshot_1_*_frame{detection_frames[0]}.jpg (Fall initiation)")
    print(f"    • fall_snapshot_2_*_frame{detection_frames[1]}.jpg (Fall in progress)")
    print(f"    • fall_snapshot_3_*_frame{detection_frames[2]}.jpg (Fall in progress)")
    print(f"    • fall_snapshot_4_*_frame{detection_frames[3]}.jpg (Person on ground)")
    print("    • incident_log.txt")
    print("    • evidence_summary.txt")
    print()
    print("  ⚠️  IMPORTANT: Snapshots show ACTUAL FALL MOTION from VLM detections!")
    print()


if __name__ == "__main__":
    asyncio.run(test_complete_control_system())
