"""
WhatsApp client using Twilio WhatsApp API.
"""

from typing import List, Optional

from twilio.rest import Client

from src.config import settings
from src.utils import logger


class WhatsAppClient:
    """Twilio WhatsApp client."""
    
    def __init__(
        self,
        account_sid: Optional[str] = None,
        auth_token: Optional[str] = None,
        from_number: Optional[str] = None
    ) -> None:
        """
        Initialize WhatsApp client.
        
        Args:
            account_sid: Twilio account SID (defaults to settings)
            auth_token: Twilio auth token (defaults to settings)
            from_number: From WhatsApp number (defaults to settings)
        """
        self.account_sid = account_sid or settings.twilio_account_sid
        self.auth_token = auth_token or settings.twilio_auth_token
        self.from_number = from_number or settings.twilio_whatsapp_number
        self.logger = logger.bind(component="WhatsAppClient")
        
        if self.account_sid and self.auth_token:
            self.client = Client(self.account_sid, self.auth_token)
            self.logger.info("WhatsApp client initialized")
        else:
            self.client = None
            self.logger.warning("WhatsApp client initialized without credentials (dry-run mode)")
    
    async def send(
        self,
        to: str,
        message: str,
        media: Optional[List[str]] = None
    ) -> bool:
        """
        Send WhatsApp message.
        
        Args:
            to: Recipient WhatsApp number (E.164 format)
            message: Message text
            media: Optional list of media URLs to send
        
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if not self.client:
                self.logger.warning(
                    f"[DRY-RUN] Would send WhatsApp to {to}: {message[:50]}..."
                )
                return True
            
            # Ensure WhatsApp format
            if not to.startswith("whatsapp:"):
                to = f"whatsapp:{to}"
            
            # Send message
            twilio_message = self.client.messages.create(
                body=message,
                from_=self.from_number,
                to=to,
                media_url=media if media else None
            )
            
            if twilio_message.sid:
                self.logger.info(
                    f"WhatsApp sent successfully to {to} (SID: {twilio_message.sid})"
                )
                return True
            else:
                self.logger.error(f"Failed to send WhatsApp to {to}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending WhatsApp: {str(e)}", exc_info=True)
            return False
