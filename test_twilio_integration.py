"""
Test Twilio SMS and Voice Call Integration.
Tests both SMS and voice calls using your Twilio credentials.
"""

import asyncio
from datetime import datetime

from src.integrations.communication.sms_client import SMSClient
from src.integrations.communication.voice_client import VoiceClient


async def test_sms():
    """Test SMS sending."""
    print("\n" + "=" * 70)
    print("TEST 1: SMS ALERT")
    print("=" * 70)
    
    sms_client = SMSClient()
    
    message = """🚨 GUARDIAN GAZE ALERT

Type: Fall
Severity: 85/100
Location: Living Room Camera - Manyata Tech Park H2

Elderly person has fallen and is lying motionless on the floor.

Action Required: Check dashboard immediately.

Incident ID: test-001"""
    
    print("\nSending SMS to +919873471606...")
    print(f"\nMessage:\n{message}\n")
    
    try:
        result = await sms_client.send(
            to="+919873471606",
            message=message
        )
        
        if result:
            print("✅ SUCCESS! SMS sent!")
            print("📱 Check phone +919873471606 for SMS message")
        else:
            print("❌ FAILED! SMS not sent")
    except Exception as e:
        print(f"❌ ERROR: {e}")


async def test_voice_call():
    """Test voice call."""
    print("\n" + "=" * 70)
    print("TEST 2: VOICE CALL ALERT")
    print("=" * 70)
    
    voice_client = VoiceClient()
    
    print("\nMaking voice call to +919873471606...")
    print("\nExpected message:")
    print("-" * 70)
    print("URGENT ALERT. This is Guardian Gaze AI monitoring system.")
    print()
    print("A Fall has been detected at Living Room Camera - Manyata Tech Park H2.")
    print()
    print("Severity level: 85 out of 100.")
    print()
    print(f"Time of incident: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.")
    print()
    print("Immediate operator action is required.")
    print("-" * 70)
    print()
    
    try:
        result = await voice_client.make_emergency_call(
            to="+919873471606",
            incident_type="Fall",
            severity=85,
            location="Living Room Camera - Manyata Tech Park H2",
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        if result:
            print("✅ SUCCESS! Voice call sent!")
            print("📞 Check phone +919873471606 for incoming call")
        else:
            print("❌ FAILED! Voice call not sent")
    except Exception as e:
        print(f"❌ ERROR: {e}")


async def main():
    """Run all tests."""
    print("\n" + "=" * 70)
    print("TWILIO INTEGRATION TEST")
    print("Testing SMS and Voice Call with your credentials")
    print("=" * 70)
    print()
    from os import getenv
    account_sid = getenv("TWILIO_ACCOUNT_SID", "ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")
    from_number = getenv("TWILIO_PHONE_NUMBER", "+1XXXXXXXXXX")
    to_number = getenv("PRIMARY_CONTACT_PHONE", "+1XXXXXXXXXX")

    print(f"Twilio Account: {account_sid}")
    print(f"From Number: {from_number}")
    print(f"To Number: {to_number}")
    print()
    
    # Test SMS
    await test_sms()
    
    # Wait 2 seconds
    print("\n⏳ Waiting 2 seconds before voice call...")
    await asyncio.sleep(2)
    
    # Test Voice Call
    await test_voice_call()
    
    # Summary
    print("\n" + "=" * 70)
    print("✅ TESTS COMPLETE")
    print("=" * 70)
    print()
    print("Expected results:")
    print("1. SMS received on +919873471606 with incident details")
    print("2. Voice call received on +919873471606 with emergency message")
    print()
    print("Check your phone for both alerts!")
    print()


if __name__ == "__main__":
    asyncio.run(main())
