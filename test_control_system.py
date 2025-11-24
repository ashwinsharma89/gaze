"""
Test Guardian Gaze Control System with evidence capture.
Simulates a severe fall incident (severity > 70) and demonstrates:
1. Evidence capture (3 snapshots with 0.3s gap)
2. Control center operator alerts
3. Emergency services notification
"""

import asyncio
from datetime import datetime
from uuid import uuid4

from src.control_system import ControlCenter
from src.core.evidence_capture import EvidenceCapture
from src.models import IncidentSeverity, IncidentSynopsis, IncidentType


async def test_control_system():
    """Test complete control system with evidence capture."""
    
    print("=" * 70)
    print("GUARDIAN GAZE CONTROL SYSTEM TEST")
    print("=" * 70)
    print()
    
    # Initialize systems
    print("Initializing systems...")
    evidence_capture = EvidenceCapture()
    control_center = ControlCenter()
    print("✅ Systems initialized")
    print()
    
    # Simulate severe fall incident
    print("=" * 70)
    print("SIMULATING SEVERE FALL INCIDENT")
    print("=" * 70)
    print()
    
    incident_id = uuid4()
    video_path = r"tests\fixtures\videos\1.mp4"  # Use video 1 (known fall)
    fall_timestamp = 2.5  # Approximate fall time
    
    print(f"Incident ID: {incident_id}")
    print(f"Video: {video_path}")
    print(f"Fall detected at: {fall_timestamp}s")
    print()
    
    # STEP 1: Capture evidence
    print("=" * 70)
    print("STEP 1: CAPTURING EVIDENCE")
    print("=" * 70)
    print()
    
    print("📸 Capturing 4 snapshots of fall motion with 0.3s gap...")
    print("   (Capturing fall progression, not regular motion)")
    evidence_paths = evidence_capture.capture_fall_evidence(
        video_path=video_path,
        incident_id=incident_id,
        fall_timestamp=fall_timestamp,
        num_snapshots=4,
        gap_seconds=0.3
    )
    
    if evidence_paths:
        print(f"✅ Evidence captured: {len(evidence_paths)} snapshots")
        for i, path in enumerate(evidence_paths, 1):
            print(f"   {i}. {path}")
    else:
        print("❌ Evidence capture failed")
        return
    
    print()
    
    # Create evidence summary
    print("📝 Creating evidence summary...")
    summary_path = evidence_capture.create_evidence_summary(
        incident_id=incident_id,
        incident_type="Fall",
        severity=85,
        location="Living Room Camera - Manyata Tech Park H2",
        snapshot_paths=evidence_paths,
        additional_info={
            "Confidence": "92%",
            "Detection Method": "AI Vision Analysis",
            "Frames Analyzed": 28,
            "Person Status": "Lying motionless on floor"
        }
    )
    
    if summary_path:
        print(f"✅ Evidence summary created: {summary_path}")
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
        title="SEVERE FALL DETECTED - Control Center Action Required",
        summary="Elderly person has fallen and is lying motionless on the floor at Manyata Tech Park H2 Building.",
        detailed_description="A severe fall incident has been detected through AI vision analysis. The person fell in an uncontrolled manner and is currently lying motionless on the floor. No recovery attempt was observed. The incident occurred at Living Room Camera in Manyata Tech Park H2 Building. Immediate medical attention and control center intervention is required.",
        timestamp=datetime.now(),
        location="Living Room Camera - Manyata Tech Park H2",
        key_observations=[
            "Person lying motionless on floor",
            "Uncontrolled fall movement detected",
            "No recovery attempt after 3 seconds",
            "High confidence detection (92%)",
            "Prolonged ground contact"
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
            "confidence": 0.92,
            "frames_analyzed": 28,
            "detection_count": 3,
            "evidence_snapshots": len(evidence_paths),
            "facility": "Manyata Tech Park H2 Building"
        }
    )
    
    severity_score = synopsis.metadata.get("severity_score", 0)
    
    print(f"✅ Incident synopsis created:")
    print(f"   Severity: {severity_score}/100 ({synopsis.severity_level.value})")
    print(f"   Type: {synopsis.incident_type.value}")
    print(f"   Location: {synopsis.location}")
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
        print("   (This would be handled by regular reporting agent)")
        return
    
    # STEP 4: Activate control center
    print("=" * 70)
    print("STEP 4: ACTIVATING CONTROL CENTER")
    print("=" * 70)
    print()
    
    print("🚨 SEVERE INCIDENT - Activating Guardian Gaze Control Center...")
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
            print(f"    Message: {service['message']}")
        print()
    
    # Summary
    print("=" * 70)
    print("✅ CONTROL SYSTEM TEST COMPLETE")
    print("=" * 70)
    print()
    
    print("📋 SUMMARY:")
    print(f"  • Evidence captured: {len(evidence_paths)} snapshots")
    print(f"  • Evidence location: logs/snips/{incident_id}/")
    print(f"  • Operators alerted: {len(results.get('operator_alerts', []))}")
    print(f"  • Severity: {severity_score}/100 (SEVERE)")
    print(f"  • Location: Manyata Tech Park H2 Building")
    print()
    
    print("📞 CHECK OPERATOR PHONES:")
    print("  Operators should receive:")
    print("  1. Voice call with emergency details")
    print("  2. WhatsApp alert with action items")
    print("  3. Email with evidence attachments")
    print()
    
    print("📂 EVIDENCE FILES (FALL MOTION ONLY):")
    print(f"  Location: C:\\Users\\asharm08\\OneDrive - dentsu\\Desktop\\windsurf\\storage\\Guardian Gaze\\logs\\snips\\{incident_id}")
    print("  Files:")
    print("    • fall_snapshot_1_*.jpg (Fall initiation)")
    print("    • fall_snapshot_2_*.jpg (Fall in progress)")
    print("    • fall_snapshot_3_*.jpg (Fall in progress)")
    print("    • fall_snapshot_4_*.jpg (Person on ground)")
    print("    • incident_log.txt")
    print("    • evidence_summary.txt")
    print()
    print("  ⚠️  IMPORTANT: Snapshots show FALL MOTION ONLY, not regular activity")


if __name__ == "__main__":
    asyncio.run(test_control_system())
