"""
Simple email client using SMTP (Gmail).
Alternative to SendGrid for quick setup.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

from src.utils import logger


class SimpleEmailClient:
    """Simple SMTP email client using Gmail."""
    
    def __init__(
        self,
        smtp_server: str = "smtp.gmail.com",
        smtp_port: int = 587,
        sender_email: Optional[str] = None,
        sender_password: Optional[str] = None
    ) -> None:
        """
        Initialize simple email client.
        
        Args:
            smtp_server: SMTP server address
            smtp_port: SMTP port (587 for TLS)
            sender_email: Sender email address
            sender_password: Sender email password/app password
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.logger = logger.bind(component="SimpleEmailClient")
        
        if self.sender_email and self.sender_password:
            self.logger.info("Simple email client initialized")
        else:
            self.logger.warning("Email client initialized without credentials (dry-run mode)")
    
    async def send(
        self,
        to: str,
        subject: str,
        body: str,
        html: Optional[str] = None
    ) -> bool:
        """
        Send email using SMTP.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Plain text body
            html: HTML body (optional)
        
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if not self.sender_email or not self.sender_password:
                self.logger.warning(f"[DRY-RUN] Would send email to {to}: {subject}")
                self.logger.info(f"Email body preview: {body[:100]}...")
                return True
            
            # Create message
            message = MIMEMultipart("alternative")
            message["From"] = self.sender_email
            message["To"] = to
            message["Subject"] = subject
            
            # Add plain text part
            part1 = MIMEText(body, "plain")
            message.attach(part1)
            
            # Add HTML part if provided
            if html:
                part2 = MIMEText(html, "html")
                message.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Secure the connection
                server.login(self.sender_email, self.sender_password)
                server.sendmail(self.sender_email, to, message.as_string())
            
            self.logger.info(f"Email sent successfully to {to}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error sending email: {str(e)}", exc_info=True)
            return False
    
    async def send_test_email(self, to: str) -> bool:
        """
        Send a test email.
        
        Args:
            to: Recipient email address
        
        Returns:
            True if sent successfully
        """
        subject = "🚨 Guardian Gaze Test Alert"
        body = """
This is a test email from Guardian Gaze AI Monitoring System.

If you received this email, the email alert system is working correctly!

Guardian Gaze Team
"""
        html = """
<html>
<body style="font-family: Arial, sans-serif;">
    <h2 style="color: #2196f3;">🚨 Guardian Gaze Test Alert</h2>
    <p>This is a test email from Guardian Gaze AI Monitoring System.</p>
    <p>If you received this email, the email alert system is working correctly!</p>
    <hr>
    <p style="color: #666; font-size: 12px;">Guardian Gaze Team</p>
</body>
</html>
"""
        return await self.send(to, subject, body, html)
