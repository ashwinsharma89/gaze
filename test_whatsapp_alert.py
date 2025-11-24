"""
Test WhatsApp alert functionality.
"""

import asyncio
from src.integrations.communication.whatsapp_client import WhatsAppClient
from src.config import settings


async def test_whatsapp():
    """Test sending a WhatsApp message."""
    
    print("=" * 70)
    print("WHATSAPP ALERT TEST")
    print("=" * 70)
    print()
    
    # Initialize WhatsApp client
    whatsapp = WhatsAppClient()
    
    # Check if credentials are configured
    if not whatsapp.client:
        print("❌ WhatsApp client not configured!")
        print()
        print("Please set the following in your .env file:")
        print("  - TWILIO_ACCOUNT_SID")
        print("  - TWILIO_AUTH_TOKEN")
        print("  - TWILIO_WHATSAPP_NUMBER")
        print()
        print("Example .env configuration:")
        print("─" * 70)
        print("TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
        print("TWILIO_AUTH_TOKEN=your_auth_token_here")
        print("TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886")
        print("─" * 70)
        print()
        print("See WHATSAPP_SETUP_GUIDE.md for detailed setup instructions.")
        return
    
    print(f"✅ WhatsApp client initialized")
    print(f"   Account SID: {settings.twilio_account_sid[:10]}...")
    print(f"   From Number: {settings.twilio_whatsapp_number}")
    print()
    
    # Get recipient number
    to_number = input("Enter recipient phone number (E.164 format, e.g., +1234567890): ").strip()
    
    if not to_number:
        print("❌ No phone number provided. Exiting.")
        return
    
    if not to_number.startswith("+"):
        print("⚠️  Warning: Phone number should start with '+' (E.164 format)")
        to_number = "+" + to_number
    
    print()
    print(f"📱 Sending test message to: {to_number}")
    print()
    
    # Test message - Realistic incident alert
    from datetime import datetime
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    message = f"""🚨 *URGENT: FALL INCIDENT DETECTED*

⚠️ *An elderly person has fallen and requires immediate attention!*

*Incident Details:*
• Type: Fall Detected
• Severity: MAJOR (85/100)
• Confidence: 92%
• Time: {current_time}
• Location: Living Room Camera

*Person Status:*
⚠️ Person lying on floor
⚠️ Uncontrolled fall detected
⚠️ No recovery attempt observed

*IMMEDIATE ACTIONS REQUIRED:*
🚨 Call emergency services (911) NOW
👤 Check on the person immediately
⚠️ Do NOT move if injury suspected
📞 Contact family members

*Technical Info:*
• Detection: 3 consecutive frames
• Processing: Real-time AI analysis
• Alert ID: TEST-{datetime.now().strftime('%H%M%S')}

---
_Guardian Gaze AI Monitoring System_
_This is a test alert to verify the system is working_"""
    
    # Send message
    print("Sending message...")
    success = await whatsapp.send(
        to=to_number,
        message=message
    )
    
    print()
    if success:
        print("✅ WhatsApp message sent successfully!")
        print()
        print("📱 Check your WhatsApp to confirm receipt.")
        print()
        print("If you don't receive the message:")
        print("  1. Verify you joined the Twilio WhatsApp sandbox")
        print("  2. Check the phone number format (+1234567890)")
        print("  3. Review Twilio Console logs for errors")
    else:
        print("❌ Failed to send WhatsApp message")
        print()
        print("Troubleshooting:")
        print("  1. Check the error logs above")
        print("  2. Verify Twilio credentials in .env")
        print("  3. Ensure recipient joined WhatsApp sandbox")
        print("  4. Check Twilio Console for detailed error messages")
    
    print()
    print("=" * 70)


async def test_whatsapp_with_formatting():
    """Test WhatsApp message with rich formatting."""
    
    print("=" * 70)
    print("WHATSAPP FORMATTING TEST")
    print("=" * 70)
    print()
    
    whatsapp = WhatsAppClient()
    
    if not whatsapp.client:
        print("❌ WhatsApp client not configured. Run basic test first.")
        return
    
    to_number = input("Enter recipient phone number (E.164 format): ").strip()
    if not to_number.startswith("+"):
        to_number = "+" + to_number
    
    # Rich formatted message - Critical incident
    from datetime import datetime
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    incident_id = f"INC-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    
    message = f"""🚨 *CRITICAL: SEVERE FALL DETECTED*

⚠️⚠️⚠️ *EMERGENCY - IMMEDIATE RESPONSE REQUIRED* ⚠️⚠️⚠️

*Incident Summary:*
An elderly person has experienced a severe fall and is lying motionless on the floor. This is a critical situation requiring immediate medical attention.

*Incident Details:*
• Type: Fall (Uncontrolled)
• Severity: CRITICAL (100/100)
• Confidence: 95%
• Time: {current_time}
• Location: Living Room Camera
• Duration: Person on floor for 2+ seconds

*Person Status:*
🚨 Person lying motionless on floor
🚨 Uncontrolled fall detected
🚨 No recovery attempt observed
🚨 Prolonged ground contact

*IMMEDIATE ACTIONS - DO NOW:*
1️⃣ Call emergency services (911) IMMEDIATELY
2️⃣ Go to the person's location RIGHT NOW
3️⃣ Check consciousness and breathing
4️⃣ Do NOT move if injury suspected
5️⃣ Stay with person until help arrives
6️⃣ Contact family members immediately

*Medical Considerations:*
⚠️ Possible head trauma
⚠️ Potential fractures
⚠️ Risk of internal injuries
⚠️ Time-critical situation

*Technical Details:*
• Frames Analyzed: 28
• Detections: 8 consecutive frames
• Processing: Real-time AI analysis
• Alert ID: {incident_id}
• System: Guardian Gaze AI v1.0

---
_🚨 This is a CRITICAL ALERT - Take immediate action_
_Guardian Gaze AI Monitoring System_"""
    
    print(f"📱 Sending formatted alert to: {to_number}")
    print()
    
    success = await whatsapp.send(to=to_number, message=message)
    
    print()
    if success:
        print("✅ Formatted alert sent successfully!")
        print("   Check WhatsApp to see the rich formatting")
    else:
        print("❌ Failed to send formatted alert")
    
    print()
    print("=" * 70)


async def main():
    """Main test menu."""
    
    print()
    print("╔" + "═" * 68 + "╗")
    print("║" + " " * 20 + "GUARDIAN GAZE" + " " * 35 + "║")
    print("║" + " " * 18 + "WhatsApp Alert Testing" + " " * 28 + "║")
    print("╚" + "═" * 68 + "╝")
    print()
    
    print("Select test to run:")
    print("  1. Basic WhatsApp Test (simple message)")
    print("  2. Formatted Alert Test (incident simulation)")
    print("  3. Run both tests")
    print("  0. Exit")
    print()
    
    choice = input("Enter choice (0-3): ").strip()
    
    print()
    
    if choice == "1":
        await test_whatsapp()
    elif choice == "2":
        await test_whatsapp_with_formatting()
    elif choice == "3":
        await test_whatsapp()
        print()
        input("Press Enter to continue to formatting test...")
        print()
        await test_whatsapp_with_formatting()
    elif choice == "0":
        print("Exiting...")
    else:
        print("Invalid choice. Exiting.")
    
    print()


if __name__ == "__main__":
    asyncio.run(main())
