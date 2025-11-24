"""
Test integrated multi-channel alerts with voice calls for severity >= 40.
"""

import asyncio
from datetime import datetime
from uuid import uuid4

from src.agents.reporting_agent import ReportingAgent
from src.models import (
    Contact,
    ContactPriority,
    IncidentSeverity,
    IncidentSynopsis,
    IncidentType,
    ReportingChannel,
)


async def test_integrated_alerts():
    """Test integrated multi-channel alerts including voice calls."""
    
    print("=" * 70)
    print("INTEGRATED MULTI-CHANNEL ALERT TEST")
    print("=" * 70)
    print()
    
    # Initialize Reporting Agent
    print("Initializing Reporting Agent...")
    reporting_agent = ReportingAgent()
    print("✅ Reporting Agent initialized")
    print()
    
    # Create test contacts
    contacts = [
        Contact(
            name="Primary Contact",
            priority=ContactPriority.PRIMARY,
            email="primary@example.com",
            phone="+919873471606",
            whatsapp="+919873471606",
            preferred_channels=[
                ReportingChannel.WHATSAPP,
                ReportingChannel.EMAIL
            ],
            active=True
        ),
        Contact(
            name="Secondary Contact",
            priority=ContactPriority.SECONDARY,
            email="secondary@example.com",
            phone="+919488154007",
            whatsapp="+919488154007",
            preferred_channels=[
                ReportingChannel.WHATSAPP,
                ReportingChannel.SMS
            ],
            active=True
        )
    ]
    
    print(f"📋 Configured {len(contacts)} contacts")
    for contact in contacts:
        print(f"   • {contact.name} ({contact.priority.value})")
        print(f"     Phone: {contact.phone}")
        print(f"     Channels: {', '.join([c.value for c in contact.preferred_channels])}")
    print()
    
    # Create test incident synopsis with severity >= 40
    print("Creating test incident...")
    synopsis = IncidentSynopsis(
        incident_id=uuid4(),
        incident_type=IncidentType.FALL,
        severity_level=IncidentSeverity.MAJOR,
        title="MAJOR FALL DETECTED - Immediate Action Required",
        summary="Elderly person has fallen and is lying on the floor. Uncontrolled fall detected with no recovery attempt observed.",
        detailed_description="A major fall incident has been detected at Living Room Camera. The person fell in an uncontrolled manner and is currently lying motionless on the floor. No recovery attempt was observed after 3 seconds. The AI system detected this incident with 92% confidence across 3 consecutive frames. Immediate medical attention is required due to high risk of head trauma or fractures.",
        timestamp=datetime.now(),
        location="Living Room Camera",
        key_observations=[
            "Person lying motionless on floor",
            "Uncontrolled fall movement",
            "No recovery attempt after 3 seconds",
            "High confidence detection (92%)"
        ],
        recommended_actions=[
            "Call emergency services (911) immediately",
            "Check on the person in person RIGHT NOW",
            "Do not move if injury is suspected",
            "Contact family members"
        ],
        metadata={
            "severity_score": 85,
            "confidence": 0.92,
            "frames_analyzed": 28,
            "detection_count": 3,
            "risk_assessment": "HIGH RISK: Immediate medical attention required. Possible head trauma or fractures."
        }
    )
    
    severity_score = synopsis.metadata.get("severity_score", 0)
    confidence = synopsis.metadata.get("confidence", 0)
    
    print(f"✅ Incident created:")
    print(f"   Type: {synopsis.incident_type.value}")
    print(f"   Severity: {severity_score}/100 ({synopsis.severity_level.value})")
    print(f"   Confidence: {confidence:.0%}")
    print(f"   Location: {synopsis.location}")
    print()
    
    # Test alert logic
    print("🎯 ALERT TRIGGER LOGIC:")
    print(f"   Severity: {severity_score}")
    print(f"   Threshold: >= 40")
    print(f"   Voice Call: {'✅ YES' if severity_score >= 40 else '❌ NO'}")
    print()
    
    if severity_score >= 40:
        print("🚨 VOICE CALLS WILL BE INITIATED!")
        print()
        print("Expected voice calls:")
        for contact in contacts:
            if contact.phone and contact.active:
                print(f"   📞 {contact.name}: {contact.phone}")
        print()
    
    # Send alerts
    print("=" * 70)
    print("SENDING ALERTS...")
    print("=" * 70)
    print()
    
    try:
        job = await reporting_agent.process(
            synopsis=synopsis,
            contacts=contacts
        )
        
        print()
        print("=" * 70)
        print("ALERT RESULTS")
        print("=" * 70)
        print()
        
        print(f"📊 Total Reports: {job.total_reports}")
        print(f"✅ Sent: {job.sent_reports}")
        print(f"❌ Failed: {job.failed_reports}")
        print(f"📈 Success Rate: {job.success_rate:.0%}")
        print()
        
        # Group reports by channel
        voice_reports = [r for r in job.reports if r.channel == ReportingChannel.VOICE_CALL]
        whatsapp_reports = [r for r in job.reports if r.channel == ReportingChannel.WHATSAPP]
        email_reports = [r for r in job.reports if r.channel == ReportingChannel.EMAIL]
        sms_reports = [r for r in job.reports if r.channel == ReportingChannel.SMS]
        
        print("📞 VOICE CALLS:")
        if voice_reports:
            for report in voice_reports:
                contact = next((c for c in contacts if c.contact_id == report.contact_id), None)
                status_icon = "✅" if report.status.value == "sent" else "❌"
                print(f"   {status_icon} {contact.name if contact else 'Unknown'}: {report.status.value}")
                if report.error_message:
                    print(f"      Error: {report.error_message}")
        else:
            print("   No voice calls sent")
        print()
        
        print("📱 WHATSAPP:")
        if whatsapp_reports:
            for report in whatsapp_reports:
                contact = next((c for c in contacts if c.contact_id == report.contact_id), None)
                status_icon = "✅" if report.status.value == "sent" else "❌"
                print(f"   {status_icon} {contact.name if contact else 'Unknown'}: {report.status.value}")
        else:
            print("   No WhatsApp messages sent")
        print()
        
        print("📧 EMAIL:")
        if email_reports:
            for report in email_reports:
                contact = next((c for c in contacts if c.contact_id == report.contact_id), None)
                status_icon = "✅" if report.status.value == "sent" else "❌"
                print(f"   {status_icon} {contact.name if contact else 'Unknown'}: {report.status.value}")
        else:
            print("   No emails sent")
        print()
        
        print("💬 SMS:")
        if sms_reports:
            for report in sms_reports:
                contact = next((c for c in contacts if c.contact_id == report.contact_id), None)
                status_icon = "✅" if report.status.value == "sent" else "❌"
                print(f"   {status_icon} {contact.name if contact else 'Unknown'}: {report.status.value}")
        else:
            print("   No SMS sent")
        print()
        
        print("=" * 70)
        print("✅ INTEGRATION TEST COMPLETE")
        print("=" * 70)
        print()
        
        if voice_reports:
            print("📞 CHECK YOUR PHONE!")
            print(f"   You should receive voice calls at:")
            for report in voice_reports:
                contact = next((c for c in contacts if c.contact_id == report.contact_id), None)
                if contact:
                    print(f"   • {contact.phone} ({contact.name})")
            print()
            print("   The calls will include:")
            print("   • Incident type: Fall")
            print("   • Severity: 85/100 (MAJOR)")
            print("   • Location: Living Room Camera")
            print("   • Emergency instructions")
            print("   • Acknowledgment prompt")
        
    except Exception as e:
        print(f"❌ Error during alert processing: {str(e)}")
        import traceback
        traceback.print_exc()
    
    print()


if __name__ == "__main__":
    asyncio.run(test_integrated_alerts())
