"""
Direct test of voice call functionality.
Tests if voice call actually works end-to-end.
"""

import asyncio
from datetime import datetime

from src.integrations.communication.voice_client import VoiceClient


async def test_voice_call():
    """Test voice call directly."""
    
    print("=" * 70)
    print("DIRECT VOICE CALL TEST")
    print("=" * 70)
    print()
    
    # Initialize voice client
    voice_client = VoiceClient()
    
    print("Testing voice call to +919873471606...")
    print()
    
    try:
        # Make emergency call
        result = await voice_client.make_emergency_call(
            to="+919873471606",
            incident_type="Fall",
            severity=85,
            location="Living Room Camera - Manyata Tech Park H2",
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        if result:
            print("✅ SUCCESS! Voice call sent!")
            print()
            print("Expected call message:")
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
            print()
            print("Please check the monitoring dashboard and respond accordingly.")
            print()
            print("This is an automated alert. For assistance, contact the control center.")
            print("-" * 70)
            print()
            print("📞 Check phone +919873471606 for incoming call!")
        else:
            print("❌ FAILED! Voice call not sent.")
            print("Check the error messages above.")
    
    except Exception as e:
        print(f"❌ ERROR: {e}")
        print()
        print("Possible issues:")
        print("1. Twilio credentials not configured")
        print("2. Phone number not verified")
        print("3. Network connection issue")
        print("4. Twilio account issue")


if __name__ == "__main__":
    asyncio.run(test_voice_call())
