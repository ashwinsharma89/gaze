"""
Data models for multi-channel reporting.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, EmailStr, Field


class ReportingChannel(str, Enum):
    """Available reporting channels."""

    EMAIL = "email"
    WHATSAPP = "whatsapp"
    SMS = "sms"
    VOICE_CALL = "voice_call"
    TELEGRAM = "telegram"


class ReportStatus(str, Enum):
    """Report delivery status."""

    PENDING = "pending"
    SENDING = "sending"
    SENT = "sent"
    DELIVERED = "delivered"
    FAILED = "failed"
    ACKNOWLEDGED = "acknowledged"


class ContactPriority(str, Enum):
    """Contact priority levels."""

    PRIMARY = "primary"
    SECONDARY = "secondary"
    EMERGENCY = "emergency"


class Contact(BaseModel):
    """Contact information for reporting."""

    contact_id: UUID = Field(default_factory=uuid4)
    name: str
    priority: ContactPriority
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    whatsapp: Optional[str] = None
    preferred_channels: List[ReportingChannel] = Field(default_factory=list)
    active: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ReportContent(BaseModel):
    """Content for a specific reporting channel."""

    channel: ReportingChannel
    subject: Optional[str] = None
    body: str
    html_body: Optional[str] = None
    attachments: List[str] = Field(default_factory=list, description="File paths")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Report(BaseModel):
    """Individual report sent through a channel."""

    report_id: UUID = Field(default_factory=uuid4)
    incident_id: UUID
    contact_id: UUID
    channel: ReportingChannel
    status: ReportStatus = ReportStatus.PENDING
    
    # Content
    content: ReportContent
    
    # Delivery tracking
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    acknowledged_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None
    
    # Error handling
    error_message: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    
    # External IDs (from APIs)
    external_id: Optional[str] = None  # Twilio SID, SendGrid message ID, etc.
    
    # Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @property
    def can_retry(self) -> bool:
        """Check if report can be retried."""
        return self.retry_count < self.max_retries and self.status == ReportStatus.FAILED


class ReportingJob(BaseModel):
    """Batch reporting job for an incident."""

    job_id: UUID = Field(default_factory=uuid4)
    incident_id: UUID
    severity_level: str
    
    # Reports to send
    reports: List[Report] = Field(default_factory=list)
    
    # Status tracking
    total_reports: int = 0
    sent_reports: int = 0
    failed_reports: int = 0
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @property
    def is_complete(self) -> bool:
        """Check if all reports have been processed."""
        return (self.sent_reports + self.failed_reports) >= self.total_reports

    @property
    def success_rate(self) -> float:
        """Calculate success rate."""
        if self.total_reports == 0:
            return 0.0
        return self.sent_reports / self.total_reports


class EmailTemplate(BaseModel):
    """Email template for incident reporting."""

    template_id: str
    subject_template: str
    body_template: str
    html_template: Optional[str] = None
    variables: List[str] = Field(default_factory=list)


class SMSTemplate(BaseModel):
    """SMS template for incident reporting."""

    template_id: str
    message_template: str
    max_length: int = 160
    variables: List[str] = Field(default_factory=list)


class WhatsAppTemplate(BaseModel):
    """WhatsApp template for incident reporting."""

    template_id: str
    template_name: str  # Registered template name
    message_template: str
    supports_media: bool = True
    variables: List[str] = Field(default_factory=list)


class VoiceCallScript(BaseModel):
    """Voice call script for incident reporting."""

    script_id: str
    script_template: str
    voice: str = "alice"
    language: str = "en-US"
    variables: List[str] = Field(default_factory=list)
