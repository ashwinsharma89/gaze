"""
Direct Twilio test using the exact credentials from your curl command.
"""

from twilio.rest import Client

# Provide your credentials via environment variables or replace with test placeholders
import os

ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "********************************")
FROM_NUMBER = os.getenv("TWILIO_FROM_NUMBER", "+1XXXXXXXXXX")
TO_NUMBER = os.getenv("TWILIO_TO_NUMBER", "+1XXXXXXXXXX")

print("=" * 70)
print("DIRECT TWILIO TEST")
print("=" * 70)
print()
print(f"Account SID: {ACCOUNT_SID}")
print(f"From: {FROM_NUMBER}")
print(f"To: {TO_NUMBER}")
print()

# Initialize Twilio client
client = Client(ACCOUNT_SID, AUTH_TOKEN)

# Test 1: Send SMS
print("TEST 1: Sending SMS...")
print("-" * 70)
try:
    message = client.messages.create(
        body="🚨 GUARDIAN GAZE ALERT: Fall detected at Living Room. Severity: 85/100. Check dashboard immediately.",
        from_=FROM_NUMBER,
        to=TO_NUMBER
    )
    print(f"✅ SMS SENT!")
    print(f"   Message SID: {message.sid}")
    print(f"   Status: {message.status}")
    print(f"   To: {message.to}")
except Exception as e:
    print(f"❌ SMS FAILED: {e}")

print()

# Test 2: Make Voice Call
print("TEST 2: Making Voice Call...")
print("-" * 70)
try:
    call = client.calls.create(
        twiml='<Response><Say>This is Guardian Gaze AI monitoring system. A Fall has been detected. Severity level: 85 out of 100. Immediate action required.</Say></Response>',
        from_=FROM_NUMBER,
        to=TO_NUMBER
    )
    print(f"✅ VOICE CALL SENT!")
    print(f"   Call SID: {call.sid}")
    print(f"   Status: {call.status}")
    print(f"   To: {call.to}")
except Exception as e:
    print(f"❌ VOICE CALL FAILED: {e}")

print()
print("=" * 70)
print("✅ TEST COMPLETE")
print("=" * 70)
print()
print("Check phone +919873471606 for:")
print("1. SMS message with alert")
print("2. Voice call with emergency message")
