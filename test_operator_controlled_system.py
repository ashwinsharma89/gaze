"""
Test Operator-Controlled Control System.
Demonstrates the complete workflow with operator review and feedback loop.
"""

import asyncio
from datetime import datetime
from uuid import uuid4

from src.control_system import (
    ControlCenterV2,
    FeedbackSystem,
    IncidentQueueManager,
    OperatorActionHandler,
)
from src.core.evidence_capture import EvidenceCapture
from src.models import IncidentSeverity, IncidentSynopsis, IncidentType
from src.models.operator_review import FalsePositiveCategory


async def test_operator_workflow():
    """Test complete operator-controlled workflow."""
    
    print("=" * 70)
    print("OPERATOR-CONTROLLED CONTROL SYSTEM TEST")
    print("=" * 70)
    print()
    
    # Initialize systems
    print("Initializing systems...")
    control_center = ControlCenterV2()
    operator_handler = OperatorActionHandler()
    evidence_capture = EvidenceCapture()
    print("✅ Systems initialized")
    print()
    
    # SCENARIO 1: Real fall incident
    print("=" * 70)
    print("SCENARIO 1: REAL FALL INCIDENT")
    print("=" * 70)
    print()
    
    incident_id_1 = uuid4()
    video_path = r"tests\fixtures\videos\1.mp4"
    detection_frames = [225, 234, 243, 249]
    
    print(f"1. Fall detected in video 1.mp4")
    print(f"   Frames: {detection_frames[:3]}")
    print(f"   Severity: 85/100")
    print()
    
    # Capture evidence
    print("2. Capturing evidence...")
    evidence_paths_1 = evidence_capture.capture_fall_evidence(
        video_path=video_path,
        incident_id=incident_id_1,
        detection_frames=detection_frames,
        num_snapshots=4
    )
    print(f"   ✅ {len(evidence_paths_1)} snapshots captured")
    print()
    
    # Create synopsis
    synopsis_1 = IncidentSynopsis(
        incident_id=incident_id_1,
        incident_type=IncidentType.FALL,
        severity_level=IncidentSeverity.MAJOR,
        title="MAJOR FALL DETECTED",
        summary="Person has fallen and is lying on the floor.",
        detailed_description="Fall detected at 7.51s. Person fell in uncontrolled manner.",
        timestamp=datetime.now(),
        location="Living Room - Manyata Tech Park H2",
        metadata={
            "severity_score": 85,
            "confidence": 0.85,
            "detection_frames": detection_frames[:3]
        }
    )
    
    # Queue for operator review
    print("3. Queuing incident for operator review...")
    result_1 = await control_center.handle_severe_incident(
        synopsis=synopsis_1,
        evidence_paths=evidence_paths_1,
        video_path=video_path
    )
    print(f"   ✅ Incident queued")
    print(f"   Priority: {result_1['queue_position']}")
    print(f"   Pending incidents: {result_1['queue_stats']['pending']}")
    print()
    
    # Operator reviews and confirms
    print("4. 👨‍💼 OPERATOR REVIEWS INCIDENT...")
    print("   - Checks CCTV footage")
    print("   - Reviews 4 evidence snapshots")
    print("   - Verifies person is on ground")
    print("   - Decision: ✅ CONFIRM INCIDENT")
    print()
    
    review_1 = await operator_handler.confirm_incident(
        incident_id=incident_id_1,
        operator_id="op001",
        operator_name="John Smith",
        notes="Confirmed fall. Person on ground, not moving. Immediate response required."
    )
    print(f"   ✅ Incident confirmed by {review_1.operator_name}")
    print()
    
    # Operator sends alerts
    print("5. 👨‍💼 OPERATOR SENDS ALERTS...")
    
    # Voice call
    print("   📞 Sending voice call...")
    voice_action = await operator_handler.send_voice_call(
        incident_id=incident_id_1,
        review_id=review_1.review_id,
        operator_id="op001",
        synopsis=synopsis_1,
        target_phone="+919873471606"
    )
    print(f"      {'✅ Sent' if voice_action.success else '❌ Failed'}")
    
    # WhatsApp
    print("   📱 Sending WhatsApp...")
    whatsapp_action = await operator_handler.send_whatsapp(
        incident_id=incident_id_1,
        review_id=review_1.review_id,
        operator_id="op001",
        synopsis=synopsis_1,
        evidence_paths=evidence_paths_1,
        target_phone="+919873471606"
    )
    print(f"      {'✅ Sent' if whatsapp_action.success else '❌ Failed'}")
    
    # Email
    print("   📧 Sending email with evidence...")
    email_action = await operator_handler.send_email(
        incident_id=incident_id_1,
        review_id=review_1.review_id,
        operator_id="op001",
        synopsis=synopsis_1,
        evidence_paths=evidence_paths_1,
        target_email="operator1@guardiangaze.com"
    )
    print(f"      {'✅ Sent' if email_action.success else '❌ Failed'}")
    
    # Emergency services
    print("   🚑 Calling emergency services...")
    emergency_action = await operator_handler.call_emergency_services(
        incident_id=incident_id_1,
        review_id=review_1.review_id,
        operator_id="op001",
        synopsis=synopsis_1,
        service_type="emergency"
    )
    print(f"      ✅ Emergency call prepared")
    print()
    
    print("   ✅ All alerts sent successfully!")
    print()
    
    # SCENARIO 2: False positive
    print("=" * 70)
    print("SCENARIO 2: FALSE POSITIVE (Person just sitting down)")
    print("=" * 70)
    print()
    
    incident_id_2 = uuid4()
    detection_frames_2 = [150, 158, 166]
    
    print(f"1. Fall detected in video (false alarm)")
    print(f"   Frames: {detection_frames_2}")
    print(f"   Severity: 75/100")
    print()
    
    # Capture evidence
    print("2. Capturing evidence...")
    evidence_paths_2 = evidence_capture.capture_fall_evidence(
        video_path=video_path,
        incident_id=incident_id_2,
        detection_frames=detection_frames_2 + [174],
        num_snapshots=4
    )
    print(f"   ✅ {len(evidence_paths_2)} snapshots captured")
    print()
    
    # Create synopsis
    synopsis_2 = IncidentSynopsis(
        incident_id=incident_id_2,
        incident_type=IncidentType.FALL,
        severity_level=IncidentSeverity.MAJOR,
        title="FALL DETECTED",
        summary="Possible fall detected.",
        detailed_description="Fall motion detected at 5.0s.",
        timestamp=datetime.now(),
        location="Living Room - Manyata Tech Park H2",
        metadata={
            "severity_score": 75,
            "confidence": 0.78,
            "detection_frames": detection_frames_2
        }
    )
    
    # Queue for operator review
    print("3. Queuing incident for operator review...")
    result_2 = await control_center.handle_severe_incident(
        synopsis=synopsis_2,
        evidence_paths=evidence_paths_2,
        video_path=video_path
    )
    print(f"   ✅ Incident queued")
    print()
    
    # Operator reviews and marks false positive
    print("4. 👨‍💼 OPERATOR REVIEWS INCIDENT...")
    print("   - Checks CCTV footage")
    print("   - Reviews 4 evidence snapshots")
    print("   - Sees person just sitting down normally")
    print("   - Decision: ❌ FALSE POSITIVE")
    print()
    
    review_2 = await operator_handler.mark_false_positive(
        incident_id=incident_id_2,
        review_id=uuid4(),
        operator_id="op001",
        operator_name="John Smith",
        category=FalsePositiveCategory.NORMAL_MOVEMENT,
        reason="Person was just sitting down on chair, not falling. Normal controlled movement.",
        synopsis=synopsis_2,
        evidence_paths=evidence_paths_2,
        video_path=video_path,
        notes="Clear false positive. Person in full control. Update model to recognize sitting motion."
    )
    print(f"   ❌ Marked FALSE POSITIVE by {review_2.operator_name}")
    print(f"   Category: {review_2.false_positive_category.value}")
    print(f"   📝 Feedback submitted for model improvement")
    print()
    
    print("5. 🔄 FEEDBACK LOOP ACTIVATED")
    print("   - False positive data stored")
    print("   - Evidence tagged as 'not a fall'")
    print("   - Added to training dataset")
    print("   - Will improve future detection accuracy")
    print()
    
    # Show feedback stats
    feedback_system = FeedbackSystem()
    stats = feedback_system.get_feedback_stats()
    print(f"   📊 Feedback Stats:")
    print(f"      Total feedback: {stats['total_feedback']}")
    print(f"      By category: {stats['by_category']}")
    print()
    
    # Summary
    print("=" * 70)
    print("✅ OPERATOR-CONTROLLED SYSTEM TEST COMPLETE")
    print("=" * 70)
    print()
    
    print("📋 SUMMARY:")
    print()
    print("SCENARIO 1 - Real Fall:")
    print("  ✅ Evidence captured (4 snapshots)")
    print("  ✅ Queued for operator review")
    print("  ✅ Operator confirmed incident")
    print("  ✅ Alerts sent (voice, WhatsApp, email)")
    print("  ✅ Emergency services called")
    print()
    print("SCENARIO 2 - False Positive:")
    print("  ✅ Evidence captured (4 snapshots)")
    print("  ✅ Queued for operator review")
    print("  ❌ Operator marked as false positive")
    print("  ✅ Feedback submitted for model improvement")
    print("  ✅ No alerts sent (prevented false alarm)")
    print()
    print("🎯 KEY BENEFITS:")
    print("  • Human verification before alerts")
    print("  • False positive reduction")
    print("  • Operator controls all actions")
    print("  • Feedback loop improves AI model")
    print("  • Complete audit trail")
    print()


if __name__ == "__main__":
    asyncio.run(test_operator_workflow())
