"""
Quick voice call test - automated.
"""

import asyncio
from datetime import datetime
from src.integrations.communication.voice_client import VoiceClient
from src.config import settings


async def test_emergency_call():
    """Test emergency voice call with incident details."""
    
    print("=" * 70)
    print("EMERGENCY VOICE CALL TEST")
    print("=" * 70)
    print()
    
    # Initialize Voice client
    voice = VoiceClient()
    
    # Check if credentials are configured
    if not voice.client:
        print("❌ Voice client not configured!")
        print()
        print("Please set the following in your .env file:")
        print("  - TWILIO_ACCOUNT_SID")
        print("  - TWILIO_AUTH_TOKEN")
        print("  - TWILIO_PHONE_NUMBER")
        print()
        return
    
    print(f"✅ Voice client initialized")
    print(f"   Account SID: {settings.twilio_account_sid[:10]}...")
    print(f"   From Number: {settings.twilio_phone_number}")
    print()
    
    # Recipient number
    to_number = "+919873471606"
    
    print(f"📞 Initiating EMERGENCY call to: {to_number}")
    print()
    
    # Simulate critical fall incident
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print("Initiating call...")
    success = await voice.make_emergency_call(
        to=to_number,
        incident_type="Fall",
        severity=95,
        location="Living Room Camera",
        timestamp=current_time
    )
    
    print()
    if success:
        print("✅ Emergency call initiated successfully!")
        print()
        print("📞 You should receive an EMERGENCY call shortly at +919873471606")
        print()
        print("The call will include:")
        print("  • Urgency level: CRITICAL EMERGENCY")
        print("  • Incident type: Fall")
        print("  • Severity score: 95/100")
        print("  • Location: Living Room Camera")
        print(f"  • Timestamp: {current_time}")
        print("  • Action instructions")
        print("  • Acknowledgment prompt")
        print()
        print("⚠️  NOTE: If you're on a Twilio trial account, the number")
        print("    +919873471606 must be verified first in Twilio Console.")
    else:
        print("❌ Failed to initiate emergency call")
        print()
        print("Common issues:")
        print("  1. Phone number not verified (trial account)")
        print("     → Go to console.twilio.com → Phone Numbers → Verified Caller IDs")
        print("  2. Insufficient credits")
        print("     → Check your Twilio account balance")
        print("  3. Invalid phone number format")
        print("     → Must be E.164 format: +919873471606")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_emergency_call())
