"""
Test voice call alert functionality.
"""

import asyncio
from datetime import datetime
from src.integrations.communication.voice_client import VoiceClient
from src.config import settings


async def test_voice_call():
    """Test making a voice call."""
    
    print("=" * 70)
    print("VOICE CALL ALERT TEST")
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
        print("Example .env configuration:")
        print("─" * 70)
        print("TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
        print("TWILIO_AUTH_TOKEN=your_auth_token_here")
        print("TWILIO_PHONE_NUMBER=+19788181595")
        print("─" * 70)
        return
    
    print(f"✅ Voice client initialized")
    print(f"   Account SID: {settings.twilio_account_sid[:10]}...")
    print(f"   From Number: {settings.twilio_phone_number}")
    print()
    
    # Get recipient number
    to_number = input("Enter recipient phone number (E.164 format, e.g., +919873471606): ").strip()
    
    if not to_number:
        print("❌ No phone number provided. Exiting.")
        return
    
    if not to_number.startswith("+"):
        print("⚠️  Warning: Phone number should start with '+' (E.164 format)")
        to_number = "+" + to_number
    
    print()
    print(f"📞 Initiating voice call to: {to_number}")
    print()
    
    # Test message
    message = """
    This is a test call from Guardian Gaze AI monitoring system.
    
    This call is to verify that voice alerts are working correctly.
    
    In a real emergency, you would receive details about the incident, including type, severity, and location.
    
    If you received this call, voice alerts are functioning properly.
    
    Thank you for testing the Guardian Gaze system.
    """
    
    # Make call
    print("Initiating call...")
    success = await voice.make_call(
        to=to_number,
        message=message,
        voice="alice",
        language="en-US"
    )
    
    print()
    if success:
        print("✅ Voice call initiated successfully!")
        print()
        print("📞 You should receive a call shortly.")
        print()
        print("The call will:")
        print("  1. Speak the test message")
        print("  2. Ask you to press any key to acknowledge")
        print("  3. Thank you and end the call")
    else:
        print("❌ Failed to initiate voice call")
        print()
        print("Troubleshooting:")
        print("  1. Check the error logs above")
        print("  2. Verify Twilio credentials in .env")
        print("  3. Ensure phone number is verified (trial account)")
        print("  4. Check Twilio Console for detailed error messages")
    
    print()
    print("=" * 70)


async def test_emergency_call():
    """Test emergency voice call with incident details."""
    
    print("=" * 70)
    print("EMERGENCY VOICE CALL TEST")
    print("=" * 70)
    print()
    
    voice = VoiceClient()
    
    if not voice.client:
        print("❌ Voice client not configured. Run basic test first.")
        return
    
    to_number = input("Enter recipient phone number (E.164 format): ").strip()
    if not to_number.startswith("+"):
        to_number = "+" + to_number
    
    print()
    print(f"📞 Initiating EMERGENCY call to: {to_number}")
    print()
    
    # Simulate critical fall incident
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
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
        print("📞 You should receive an EMERGENCY call shortly.")
        print()
        print("The call will include:")
        print("  • Urgency level (CRITICAL EMERGENCY)")
        print("  • Incident type (Fall)")
        print("  • Severity score (95/100)")
        print("  • Location (Living Room Camera)")
        print("  • Timestamp")
        print("  • Action instructions")
    else:
        print("❌ Failed to initiate emergency call")
    
    print()
    print("=" * 70)


async def main():
    """Main test menu."""
    
    print()
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 20 + "GUARDIAN GAZE" + " " * 35 + "║")
    print("║" + " " * 19 + "Voice Alert Testing" + " " * 30 + "║")
    print("╚" + "═" * 68 + "╝")
    print()
    
    print("Select test to run:")
    print("  1. Basic Voice Call Test (simple message)")
    print("  2. Emergency Call Test (incident simulation)")
    print("  3. Run both tests")
    print("  0. Exit")
    print()
    
    choice = input("Enter choice (0-3): ").strip()
    
    print()
    
    if choice == "1":
        await test_voice_call()
    elif choice == "2":
        await test_emergency_call()
    elif choice == "3":
        await test_voice_call()
        print()
        input("Press Enter to continue to emergency call test...")
        print()
        await test_emergency_call()
    elif choice == "0":
        print("Exiting...")
    else:
        print("Invalid choice. Exiting.")
    
    print()


if __name__ == "__main__":
    asyncio.run(main())
