"""
Voice call client using Twilio Voice API.
"""

from typing import Optional

from twilio.rest import Client

from src.config import settings
from src.utils import logger


class VoiceClient:
    """Twilio Voice client for emergency calls."""
    
    def __init__(
        self,
        account_sid: Optional[str] = None,
        auth_token: Optional[str] = None,
        from_number: Optional[str] = None
    ) -> None:
        """
        Initialize Voice client.
        
        Args:
            account_sid: Twilio account SID (defaults to settings)
            auth_token: Twilio auth token (defaults to settings)
            from_number: From phone number (defaults to settings)
        """
        self.account_sid = account_sid or settings.twilio_account_sid
        self.auth_token = auth_token or settings.twilio_auth_token
        self.from_number = from_number or settings.twilio_phone_number
        self.logger = logger.bind(component="VoiceClient")
        
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
            self.logger.info("Voice client initialized")
        else:
            self.client = None
            self.logger.warning("Voice client initialized without credentials (dry-run mode)")
    
    async def make_call(
        self,
        to: str,
        message: str,
        voice: str = "alice",
        language: str = "en-US"
    ) -> bool:
        """
        Make a voice call with text-to-speech message.
        
        Args:
            to: Recipient phone number (E.164 format)
            message: Message to speak (text-to-speech)
            voice: Twilio voice (alice, man, woman, etc.)
            language: Language code (en-US, en-GB, etc.)
        
        Returns:
            True if call initiated successfully, False otherwise
        """
        try:
            if not self.client:
                self.logger.warning(
                    f"[DRY-RUN] Would call {to} with message: {message[:50]}..."
                )
                return True
            
            # Create TwiML for text-to-speech
            twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="{voice}" language="{language}">{message}</Say>
    <Pause length="2"/>
    <Say voice="{voice}" language="{language}">Press any key to acknowledge this alert.</Say>
    <Gather numDigits="1" timeout="10"/>
    <Say voice="{voice}" language="{language}">Thank you. This call will now end.</Say>
</Response>"""
            
            # Make the call
            call = self.client.calls.create(
                twiml=twiml,
                to=to,
                from_=self.from_number
            )
            
            if call.sid:
                self.logger.info(
                    f"Voice call initiated to {to} (SID: {call.sid})"
                )
                return True
            else:
                self.logger.error(f"Failed to initiate call to {to}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error making voice call: {str(e)}", exc_info=True)
            return False
    
    async def make_emergency_call(
        self,
        to: str,
        incident_type: str,
        severity: int,
        location: str,
        timestamp: str
    ) -> bool:
        """
        Make an emergency voice call with incident details.
        
        Args:
            to: Recipient phone number
            incident_type: Type of incident (Fall, Medical Distress, etc.)
            severity: Severity score (0-100)
            location: Location/camera name
            timestamp: Incident timestamp
        
        Returns:
            True if call initiated successfully
        """
        # Create emergency message
        if severity >= 90:
            urgency = "CRITICAL EMERGENCY"
        elif severity >= 70:
            urgency = "URGENT ALERT"
        else:
            urgency = "ALERT"
        
        message = f"""
        {urgency}. This is Guardian Gaze AI monitoring system.
        
        A {incident_type} has been detected at {location}.
        
        Severity level: {severity} out of 100.
        
        Time of incident: {timestamp}.
        
        Immediate action is required. Please check on the person immediately.
        
        If this is a critical situation, call emergency services at 9 1 1.
        
        Do not move the person if injury is suspected.
        """
        
        return await self.make_call(
            to=to,
            message=message,
            voice="alice",
            language="en-US"
        )
