"""
Email client using SendGrid.
"""

from typing import List, Optional

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Attachment, Content, Email, Mail, To

from src.config import settings
from src.utils import logger


class EmailClient:
    """SendGrid email client."""
    
    def __init__(self, api_key: Optional[str] = None) -> None:
        """
        Initialize email client.
        
        Args:
            api_key: SendGrid API key (defaults to settings)
        """
        self.api_key = api_key or settings.sendgrid_api_key
        self.from_email = settings.sendgrid_from_email
        self.from_name = settings.sendgrid_from_name
        self.logger = logger.bind(component="EmailClient")
        
        if self.api_key:
            self.client = SendGridAPIClient(self.api_key)
            self.logger.info("Email client initialized")
        else:
            self.client = None
            self.logger.warning("Email client initialized without API key (dry-run mode)")
    
    async def send(
        self,
        to: str,
        subject: str,
        body: str,
        html: Optional[str] = None,
        attachments: Optional[List[str]] = None
    ) -> bool:
        """
        Send email.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Plain text body
            html: HTML body (optional)
            attachments: List of file paths to attach
        
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if not self.client:
                self.logger.warning(f"[DRY-RUN] Would send email to {to}: {subject}")
                return True
            
            # Create message
            message = Mail(
                from_email=Email(self.from_email, self.from_name),
                to_emails=To(to),
                subject=subject,
                plain_text_content=Content("text/plain", body)
            )
            
            # Add HTML content if provided
            if html:
                message.add_content(Content("text/html", html))
            
            # Add attachments if provided
            if attachments:
                for file_path in attachments:
                    try:
                        with open(file_path, 'rb') as f:
                            file_data = f.read()
                            import base64
                            encoded = base64.b64encode(file_data).decode()
                            
                            attachment = Attachment()
                            attachment.file_content = encoded
                            attachment.file_name = file_path.split('/')[-1]
                            attachment.file_type = "image/jpeg"
                            attachment.disposition = "attachment"
                            
                            message.add_attachment(attachment)
                    except Exception as e:
                        self.logger.error(f"Failed to attach file {file_path}: {str(e)}")
            
            # Send email
            response = self.client.send(message)
            
            if response.status_code in [200, 201, 202]:
                self.logger.info(f"Email sent successfully to {to}")
                return True
            else:
                self.logger.error(f"Failed to send email: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending email: {str(e)}", exc_info=True)
            return False
