"""
Populate dashboard with sample incident data for testing.
Run this before launching the dashboard to see sample incidents.
"""

import asyncio
from datetime import datetime
from uuid import uuid4

from src.control_system import ControlCenterV2
from src.core.evidence_capture import EvidenceCapture
from src.models import IncidentSeverity, IncidentSynopsis, IncidentType


async def populate_sample_data():
    """Populate dashboard with sample incidents."""
    
    print("=" * 70)
    print("POPULATING DASHBOARD WITH SAMPLE DATA")
    print("=" * 70)
    print()
    
    control_center = ControlCenterV2()
    evidence_capture = EvidenceCapture()
    
    # Sample Incident 1: High Priority Fall (Severity 85)
    print("Creating Sample Incident 1: High Priority Fall...")
    incident_id_1 = uuid4()
    video_path = r"tests\fixtures\videos\1.mp4"
    detection_frames_1 = [225, 234, 243, 249]
    
    evidence_paths_1 = evidence_capture.capture_fall_evidence(
        video_path=video_path,
        incident_id=incident_id_1,
        detection_frames=detection_frames_1,
        num_snapshots=4
    )
    
    synopsis_1 = IncidentSynopsis(
        incident_id=incident_id_1,
        incident_type=IncidentType.FALL,
        severity_level=IncidentSeverity.MAJOR,
        title="MAJOR FALL DETECTED - High Priority",
        summary="Elderly person has fallen and is lying motionless on the floor.",
        detailed_description="A major fall incident detected at 7.51s. Person fell in uncontrolled manner and is currently lying motionless. Multiple detection frames confirm the fall. Immediate medical attention required.",
        timestamp=datetime.now(),
        location="Living Room Camera - Manyata Tech Park H2",
        key_observations=[
            "Person lying motionless on floor",
            "Uncontrolled fall movement detected",
            "No recovery attempt after 3 seconds",
            "High confidence detection (85%)"
        ],
        recommended_actions=[
            "Dispatch on-site medical team immediately",
            "Call emergency services (112)",
            "Contact family members",
            "Monitor vital signs if possible"
        ],
        metadata={
            "severity_score": 85,
            "confidence": 0.85,
            "detection_frames": detection_frames_1[:3]
        }
    )
    
    await control_center.handle_severe_incident(
        synopsis=synopsis_1,
        evidence_paths=evidence_paths_1,
        video_path=video_path
    )
    
    print(f"✅ Incident 1 created: {incident_id_1}")
    print(f"   Severity: 85/100 (Priority 2)")
    print()
    
    # Sample Incident 2: Critical Fall (Severity 92)
    print("Creating Sample Incident 2: Critical Fall...")
    incident_id_2 = uuid4()
    detection_frames_2 = [200, 208, 216, 224]
    
    evidence_paths_2 = evidence_capture.capture_fall_evidence(
        video_path=video_path,
        incident_id=incident_id_2,
        detection_frames=detection_frames_2,
        num_snapshots=4
    )
    
    synopsis_2 = IncidentSynopsis(
        incident_id=incident_id_2,
        incident_type=IncidentType.FALL,
        severity_level=IncidentSeverity.MAJOR,
        title="CRITICAL FALL - Immediate Action Required",
        summary="Severe fall detected. Person appears unconscious on the floor.",
        detailed_description="Critical fall incident at 6.68s. Person fell with significant impact and shows no movement. Possible head injury. Emergency services required immediately.",
        timestamp=datetime.now(),
        location="Bedroom Camera - Manyata Tech Park H2",
        key_observations=[
            "Severe impact detected",
            "Person completely motionless",
            "Possible head injury",
            "No response to fall",
            "Very high confidence (92%)"
        ],
        recommended_actions=[
            "CALL 112 IMMEDIATELY",
            "CALL 108 AMBULANCE",
            "Do NOT move person",
            "Check breathing if safe",
            "Notify family urgently"
        ],
        metadata={
            "severity_score": 92,
            "confidence": 0.92,
            "detection_frames": detection_frames_2[:3]
        }
    )
    
    await control_center.handle_severe_incident(
        synopsis=synopsis_2,
        evidence_paths=evidence_paths_2,
        video_path=video_path
    )
    
    print(f"✅ Incident 2 created: {incident_id_2}")
    print(f"   Severity: 92/100 (Priority 1 - CRITICAL)")
    print()
    
    # Sample Incident 3: Medium Priority (Severity 75)
    print("Creating Sample Incident 3: Medium Priority Fall...")
    incident_id_3 = uuid4()
    detection_frames_3 = [150, 158, 166, 174]
    
    evidence_paths_3 = evidence_capture.capture_fall_evidence(
        video_path=video_path,
        incident_id=incident_id_3,
        detection_frames=detection_frames_3,
        num_snapshots=4
    )
    
    synopsis_3 = IncidentSynopsis(
        incident_id=incident_id_3,
        incident_type=IncidentType.FALL,
        severity_level=IncidentSeverity.MAJOR,
        title="Fall Detected - Review Required",
        summary="Possible fall detected. Person on floor but may be sitting.",
        detailed_description="Fall motion detected at 5.01s. Person is on the floor but movement suggests possible controlled descent. Requires operator verification.",
        timestamp=datetime.now(),
        location="Kitchen Camera - Manyata Tech Park H2",
        key_observations=[
            "Person on floor",
            "Some controlled movement visible",
            "May be sitting down intentionally",
            "Moderate confidence (78%)"
        ],
        recommended_actions=[
            "Verify via CCTV footage",
            "Check if person needs assistance",
            "Contact if confirmed fall",
            "Monitor for movement"
        ],
        metadata={
            "severity_score": 75,
            "confidence": 0.78,
            "detection_frames": detection_frames_3[:3]
        }
    )
    
    await control_center.handle_severe_incident(
        synopsis=synopsis_3,
        evidence_paths=evidence_paths_3,
        video_path=video_path
    )
    
    print(f"✅ Incident 3 created: {incident_id_3}")
    print(f"   Severity: 75/100 (Priority 3)")
    print()
    
    # Summary
    print("=" * 70)
    print("✅ SAMPLE DATA POPULATED")
    print("=" * 70)
    print()
    print("Dashboard now has 3 sample incidents:")
    print("  1. High Priority Fall (Severity 85) - Living Room")
    print("  2. Critical Fall (Severity 92) - Bedroom")
    print("  3. Medium Priority Fall (Severity 75) - Kitchen")
    print()
    print("🚀 Launch dashboard with:")
    print("   streamlit run operator_dashboard.py")
    print()


if __name__ == "__main__":
    asyncio.run(populate_sample_data())
