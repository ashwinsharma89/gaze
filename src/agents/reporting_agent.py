"""
Reporting Agent - Multi-channel incident reporting.
Delivers incident reports via Email, WhatsApp, SMS, and Voice.
"""

from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.agents.base_agent import BaseAgent
from src.agents.synopsis_agent import SynopsisAgent
from src.config import settings
from src.integrations.communication.email_client import EmailClient
from src.integrations.communication.sms_client import SMSClient
from src.integrations.communication.whatsapp_client import WhatsAppClient
from src.integrations.communication.voice_client import VoiceClient
from src.models import (
    Contact,
    ContactPriority,
    IncidentSeverity,
    IncidentSynopsis,
    Report,
    ReportContent,
    ReportingChannel,
    ReportingJob,
    ReportStatus,
)


class ReportingAgent(BaseAgent):
    """
    Agent responsible for multi-channel incident reporting.
    
    Delivers incident reports through Email, WhatsApp, SMS, and Voice
    with appropriate formatting for each channel.
    """
    
    def __init__(
        self,
        email_client: Optional[EmailClient] = None,
        sms_client: Optional[SMSClient] = None,
        whatsapp_client: Optional[WhatsAppClient] = None,
        voice_client: Optional[VoiceClient] = None
    ) -> None:
        """
        Initialize Reporting Agent.
        
        Args:
            email_client: Optional email client
            sms_client: Optional SMS client
            whatsapp_client: Optional WhatsApp client
            voice_client: Optional voice client
        """
        super().__init__(agent_name="ReportingAgent")
        
        # Initialize communication clients
        self.email_client = email_client or EmailClient()
        self.sms_client = sms_client or SMSClient()
        self.whatsapp_client = whatsapp_client or WhatsAppClient()
        self.voice_client = voice_client or VoiceClient()
        
        # Initialize synopsis agent for formatting
        self.synopsis_agent = SynopsisAgent()
        
        self.log_info("Reporting Agent initialized")
    
    async def process(
        self,
        synopsis: IncidentSynopsis,
        contacts: List[Contact],
        context: Optional[Dict[str, Any]] = None
    ) -> ReportingJob:
        """
        Send incident reports through multiple channels.
        
        Args:
            synopsis: Incident synopsis from Synopsis Agent
            contacts: List of contacts to notify
            context: Optional context information
        
        Returns:
            ReportingJob with delivery status
        """
        trace_id = self.start_trace("multi_channel_reporting")
        
        self.log_trace_step(
            "start",
            f"Starting reporting for incident {synopsis.incident_id}",
            {
                "incident_id": str(synopsis.incident_id),
                "severity": str(synopsis.severity_level),
                "contact_count": len(contacts)
            }
        )
        
        # Create reporting job
        job = ReportingJob(
            job_id=uuid4(),
            incident_id=synopsis.incident_id,
            severity_level=synopsis.severity_level.value
        )
        
        try:
            # Select contacts based on severity
            target_contacts = self._select_contacts(contacts, synopsis.severity_level)
            
            self.log_trace_step(
                "contacts_selected",
                f"Selected {len(target_contacts)} contacts for notification",
                {"target_count": len(target_contacts)}
            )
            
            # Send voice calls for severity >= 40 (BEFORE other channels for urgency)
            severity_score = synopsis.metadata.get("severity_score", 0)
            if severity_score >= 40:
                self.log_info(f"Severity {severity_score} >= 40: Initiating voice calls")
                for contact in target_contacts:
                    if contact.phone and contact.active:
                        voice_report = await self._send_voice_call(
                            synopsis=synopsis,
                            contact=contact
                        )
                        job.reports.append(voice_report)
                        job.total_reports += 1
                        if voice_report.status == ReportStatus.SENT:
                            job.sent_reports += 1
                        else:
                            job.failed_reports += 1
            
            # Send reports to each contact
            for contact in target_contacts:
                self.log_trace_step(
                    "notify_contact",
                    f"Notifying contact: {contact.name}",
                    {
                        "contact_name": contact.name,
                        "priority": str(contact.priority),
                        "channels": [str(ch) for ch in contact.preferred_channels]
                    }
                )
                
                # Send through each preferred channel
                for channel in contact.preferred_channels:
                    report = await self._send_report(
                        synopsis=synopsis,
                        contact=contact,
                        channel=channel
                    )
                    
                    job.reports.append(report)
                    job.total_reports += 1
                    
                    if report.status == ReportStatus.SENT:
                        job.sent_reports += 1
                    else:
                        job.failed_reports += 1
            
            job.completed_at = None  # Will be set when all async operations complete
            
            self.log_trace_step(
                "complete",
                f"Reporting complete: {job.sent_reports} sent, {job.failed_reports} failed",
                {
                    "total": job.total_reports,
                    "sent": job.sent_reports,
                    "failed": job.failed_reports,
                    "success_rate": job.success_rate
                }
            )
            
            self.log_info(
                f"Reporting job complete: {job.sent_reports}/{job.total_reports} sent "
                f"({job.success_rate:.0%} success rate)"
            )
            
            self.end_trace("success")
            return job
            
        except Exception as e:
            self.log_error(f"Error during reporting: {str(e)}", exc_info=True)
            self.log_trace_step("error", f"Reporting failed: {str(e)}")
            self.end_trace("failure")
            raise
    
    def _select_contacts(
        self,
        contacts: List[Contact],
        severity: IncidentSeverity
    ) -> List[Contact]:
        """
        Select contacts to notify based on severity.
        
        Args:
            contacts: All available contacts
            severity: Incident severity
        
        Returns:
            Filtered list of contacts to notify
        """
        if severity == IncidentSeverity.MAJOR:
            # Notify everyone for major incidents
            return [c for c in contacts if c.active]
        
        elif severity == IncidentSeverity.MODERATE:
            # Notify primary and secondary contacts
            return [
                c for c in contacts
                if c.active and c.priority in [ContactPriority.PRIMARY, ContactPriority.SECONDARY]
            ]
        
        else:
            # Notify primary contacts only for minor incidents
            return [
                c for c in contacts
                if c.active and c.priority == ContactPriority.PRIMARY
            ]
    
    async def _send_report(
        self,
        synopsis: IncidentSynopsis,
        contact: Contact,
        channel: ReportingChannel
    ) -> Report:
        """
        Send report through specific channel.
        
        Args:
            synopsis: Incident synopsis
            contact: Contact to notify
            channel: Communication channel
        
        Returns:
            Report with delivery status
        """
        # Format content for channel
        if channel == ReportingChannel.EMAIL:
            content = self.synopsis_agent.format_for_email(synopsis)
        elif channel == ReportingChannel.SMS:
            content = self.synopsis_agent.format_for_sms(synopsis)
        elif channel == ReportingChannel.WHATSAPP:
            content = self.synopsis_agent.format_for_whatsapp(synopsis)
        else:
            # Unsupported channel
            self.log_warning(f"Unsupported channel: {channel}")
            return Report(
                report_id=uuid4(),
                incident_id=synopsis.incident_id,
                contact_id=contact.contact_id,
                channel=channel,
                content=content if 'content' in locals() else None,
                status=ReportStatus.FAILED,
                error_message="Unsupported channel"
            )
        
        # Create report
        report = Report(
            report_id=uuid4(),
            incident_id=synopsis.incident_id,
            contact_id=contact.contact_id,
            channel=channel,
            content=content,
            status=ReportStatus.SENDING
        )
        
        # Send through appropriate client
        try:
            success = False
            
            if channel == ReportingChannel.EMAIL and contact.email:
                success = await self.email_client.send(
                    to=contact.email,
                    subject=content.subject,
                    body=content.body,
                    html=content.html_body,
                    attachments=content.attachments
                )
            
            elif channel == ReportingChannel.SMS and contact.phone:
                success = await self.sms_client.send(
                    to=contact.phone,
                    message=content.body
                )
            
            elif channel == ReportingChannel.WHATSAPP and contact.whatsapp:
                success = await self.whatsapp_client.send(
                    to=contact.whatsapp,
                    message=content.body,
                    media=content.attachments
                )
            
            # Update report status
            if success:
                report.status = ReportStatus.SENT
                self.log_info(f"Report sent via {channel} to {contact.name}")
            else:
                report.status = ReportStatus.FAILED
                report.error_message = "Delivery failed"
                self.log_warning(f"Failed to send report via {channel} to {contact.name}")
            
        except Exception as e:
            report.status = ReportStatus.FAILED
            report.error_message = str(e)
            self.log_error(
                f"Error sending report via {channel} to {contact.name}: {str(e)}",
                exc_info=True
            )
        
        return report
    
    async def _send_voice_call(
        self,
        synopsis: IncidentSynopsis,
        contact: Contact
    ) -> Report:
        """
        Send voice call alert.
        
        Args:
            synopsis: Incident synopsis
            contact: Contact to call
        
        Returns:
            Report with delivery status
        """
        from datetime import datetime
        
        # Get severity score from metadata
        severity_score = synopsis.metadata.get("severity_score", 0)
        
        # Create voice call content
        voice_message = f"Emergency call for {synopsis.incident_type.value} incident, severity {severity_score}/100"
        content = ReportContent(
            channel=ReportingChannel.VOICE_CALL,
            body=voice_message,
            metadata={
                "incident_type": synopsis.incident_type.value,
                "severity": severity_score,
                "location": synopsis.location or "Unknown"
            }
        )
        
        # Create report
        report = Report(
            report_id=uuid4(),
            incident_id=synopsis.incident_id,
            contact_id=contact.contact_id,
            channel=ReportingChannel.VOICE_CALL,
            content=content,
            status=ReportStatus.SENDING
        )
        
        try:
            # Make emergency call
            success = await self.voice_client.make_emergency_call(
                to=contact.phone,
                incident_type=synopsis.incident_type.value,
                severity=severity_score,
                location=synopsis.location or "Unknown location",
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            
            if success:
                report.status = ReportStatus.SENT
                self.log_info(f"Voice call initiated to {contact.name} ({contact.phone})")
            else:
                report.status = ReportStatus.FAILED
                report.error_message = "Voice call failed to initiate"
                self.log_warning(f"Failed to initiate voice call to {contact.name}")
        
        except Exception as e:
            report.status = ReportStatus.FAILED
            report.error_message = str(e)
            self.log_error(
                f"Error initiating voice call to {contact.name}: {str(e)}",
                exc_info=True
            )
        
        return report
    
    async def retry_failed_reports(self, job: ReportingJob) -> ReportingJob:
        """
        Retry failed reports in a job.
        
        Args:
            job: Reporting job with failed reports
        
        Returns:
            Updated reporting job
        """
        failed_reports = [r for r in job.reports if r.can_retry]
        
        if not failed_reports:
            self.log_info("No reports eligible for retry")
            return job
        
        self.log_info(f"Retrying {len(failed_reports)} failed reports")
        
        for report in failed_reports:
            report.retry_count += 1
            # TODO: Implement retry logic
            # This would re-send the report through the appropriate channel
        
        return job
