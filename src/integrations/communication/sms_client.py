"""
SMS client using Twilio.
"""

from typing import Optional

from twilio.rest import Client

from src.config import settings
from src.utils import logger


class SMSClient:
    """Twilio SMS client."""
    
    def __init__(
        self,
        account_sid: Optional[str] = None,
        auth_token: Optional[str] = None,
        from_number: Optional[str] = None
    ) -> None:
        """
        Initialize SMS client.
        
        Args:
            account_sid: Twilio account SID (defaults to settings)
            auth_token: Twilio auth token (defaults to settings)
            from_number: From phone number (defaults to settings)
        """
        self.account_sid = account_sid or settings.twilio_account_sid
        self.auth_token = auth_token or settings.twilio_auth_token
        self.from_number = from_number or settings.twilio_phone_number
        self.logger = logger.bind(component="SMSClient")
        
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
            self.logger.info("SMS client initialized")
        else:
            self.client = None
            self.logger.warning("SMS client initialized without credentials (dry-run mode)")
    
    async def send(self, to: str, message: str) -> bool:
        """
        Send SMS message.
        
        Args:
            to: Recipient phone number (E.164 format)
            message: Message text
        
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if not self.client:
                self.logger.warning(f"[DRY-RUN] Would send SMS to {to}: {message[:50]}...")
                return True
            
            # Send SMS
            twilio_message = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to
            )
            
            if twilio_message.sid:
                self.logger.info(f"SMS sent successfully to {to} (SID: {twilio_message.sid})")
                return True
            else:
                self.logger.error(f"Failed to send SMS to {to}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending SMS: {str(e)}", exc_info=True)
            return False
