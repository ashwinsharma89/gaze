"""
Operator action handler for control system.
Handles operator decisions and executes actions.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from src.control_system.feedback_system import FeedbackSystem
from src.control_system.incident_queue import IncidentQueueManager
from src.integrations.communication.email_client import EmailClient
from src.integrations.communication.voice_client import VoiceClient
from src.integrations.communication.whatsapp_client import WhatsAppClient
from src.models.incident import IncidentSynopsis
from src.models.operator_review import (
    FalsePositiveCategory,
    IncidentReviewStatus,
    OperatorAction,
    OperatorActionType,
    OperatorReview,
)
from src.utils.logger import logger


class OperatorActionHandler:
    """Handles operator actions on incidents."""
    
    def __init__(self):
        """Initialize operator action handler."""
        self.logger = logger.bind(component="OperatorActions")
        
        # Initialize communication clients
        self.voice_client = VoiceClient()
        self.whatsapp_client = WhatsAppClient()
        self.email_client = EmailClient()
        
        # Initialize systems
        self.queue_manager = IncidentQueueManager()
        self.feedback_system = FeedbackSystem()
        
        # Operator contacts
        self.operator_contacts = {
            "operator1": {
                "name": "Control Center Operator 1",
                "phone": "+919873471606",
                "email": "operator1@guardiangaze.com"
            },
            "operator2": {
                "name": "Control Center Operator 2",
                "phone": "+919488154007",
                "email": "operator2@guardiangaze.com"
            }
        }
        
        # Emergency numbers
        self.emergency_numbers = {
            "emergency": "+91-112",
            "ambulance": "+91-108"
        }
        
        self.logger.info("Operator action handler initialized")
    
    async def confirm_incident(
        self,
        incident_id: UUID,
        operator_id: str,
        operator_name: str,
        notes: str = ""
    ) -> OperatorReview:
        """
        Confirm incident as real (not false positive).
        
        Args:
            incident_id: Incident ID
            operator_id: Operator ID
            operator_name: Operator name
            notes: Operator notes
        
        Returns:
            OperatorReview object
        """
        review = OperatorReview(
            incident_id=incident_id,
            operator_id=operator_id,
            operator_name=operator_name,
            status=IncidentReviewStatus.CONFIRMED,
            is_confirmed=True,
            is_false_positive=False,
            operator_notes=notes,
            review_started_at=datetime.utcnow(),
            review_completed_at=datetime.utcnow()
        )
        
        # Update queue
        self.queue_manager.complete_review(incident_id, IncidentReviewStatus.CONFIRMED)
        
        self.logger.info(f"✅ Incident {incident_id} CONFIRMED by {operator_name}")
        
        return review
    
    async def mark_false_positive(
        self,
        incident_id: UUID,
        review_id: UUID,
        operator_id: str,
        operator_name: str,
        category: FalsePositiveCategory,
        reason: str,
        synopsis: IncidentSynopsis,
        evidence_paths: List[str],
        video_path: str,
        notes: str = ""
    ) -> OperatorReview:
        """
        Mark incident as false positive and submit feedback.
        
        Args:
            incident_id: Incident ID
            review_id: Review ID
            operator_id: Operator ID
            operator_name: Operator name
            category: False positive category
            reason: Reason for false positive
            synopsis: Incident synopsis
            evidence_paths: Evidence snapshot paths
            video_path: Video path
            notes: Additional operator notes
        
        Returns:
            OperatorReview object
        """
        review = OperatorReview(
            incident_id=incident_id,
            operator_id=operator_id,
            operator_name=operator_name,
            status=IncidentReviewStatus.FALSE_POSITIVE,
            is_confirmed=False,
            is_false_positive=True,
            false_positive_category=category,
            false_positive_reason=reason,
            operator_notes=notes,
            review_started_at=datetime.utcnow(),
            review_completed_at=datetime.utcnow(),
            feedback_submitted=True
        )
        
        # Submit feedback for model improvement
        detection_frames = synopsis.metadata.get("detection_frames", [])
        confidence = synopsis.metadata.get("confidence", 0.0)
        severity = synopsis.metadata.get("severity_score", 0)
        
        feedback = self.feedback_system.submit_false_positive(
            incident_id=incident_id,
            review_id=review_id,
            detection_frames=detection_frames,
            confidence=confidence,
            severity=severity,
            category=category,
            reason=reason,
            evidence_paths=evidence_paths,
            video_path=video_path,
            video_timestamp=detection_frames[0] / 30.0 if detection_frames else 0.0,
            operator_id=operator_id,
            operator_notes=notes
        )
        
        review.feedback_data = {
            "feedback_id": str(feedback.feedback_id),
            "category": category.value,
            "submitted_for_training": True
        }
        
        # Update queue
        self.queue_manager.complete_review(incident_id, IncidentReviewStatus.FALSE_POSITIVE)
        
        self.logger.warning(
            f"❌ Incident {incident_id} marked FALSE POSITIVE by {operator_name} - "
            f"Category: {category.value}, Feedback submitted for model improvement"
        )
        
        return review
    
    async def send_voice_call(
        self,
        incident_id: UUID,
        review_id: UUID,
        operator_id: str,
        synopsis: IncidentSynopsis,
        target_phone: str
    ) -> OperatorAction:
        """
        Send voice call alert.
        
        Args:
            incident_id: Incident ID
            review_id: Review ID
            operator_id: Operator ID
            synopsis: Incident synopsis
            target_phone: Target phone number
        
        Returns:
            OperatorAction object
        """
        action = OperatorAction(
            review_id=review_id,
            incident_id=incident_id,
            operator_id=operator_id,
            action_type=OperatorActionType.VOICE_CALL,
            target=target_phone
        )
        
        try:
            severity = synopsis.metadata.get("severity_score", 0)
            timestamp = synopsis.timestamp.strftime("%Y-%m-%d %H:%M:%S") if synopsis.timestamp else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            await self.voice_client.make_emergency_call(
                to=target_phone,
                incident_type=synopsis.incident_type.value,
                severity=severity,
                location=synopsis.location or "Unknown",
                timestamp=timestamp
            )
            
            action.success = True
            self.logger.info(f"📞 Voice call sent to {target_phone}")
            
        except Exception as e:
            action.success = False
            action.error_message = str(e)
            self.logger.error(f"❌ Voice call failed: {e}")
        
        return action
    
    async def send_whatsapp(
        self,
        incident_id: UUID,
        review_id: UUID,
        operator_id: str,
        synopsis: IncidentSynopsis,
        evidence_paths: List[str],
        target_phone: str
    ) -> OperatorAction:
        """
        Send WhatsApp alert with evidence.
        
        Args:
            incident_id: Incident ID
            review_id: Review ID
            operator_id: Operator ID
            synopsis: Incident synopsis
            evidence_paths: Evidence snapshot paths
            target_phone: Target phone number
        
        Returns:
            OperatorAction object
        """
        action = OperatorAction(
            review_id=review_id,
            incident_id=incident_id,
            operator_id=operator_id,
            action_type=OperatorActionType.WHATSAPP,
            target=target_phone
        )
        
        try:
            severity = synopsis.metadata.get("severity_score", 0)
            
            # Create message
            message = self._format_whatsapp_message(synopsis, severity, evidence_paths)
            
            await self.whatsapp_client.send(
                to=target_phone,
                body=message
            )
            
            action.success = True
            self.logger.info(f"📱 WhatsApp sent to {target_phone}")
            
        except Exception as e:
            action.success = False
            action.error_message = str(e)
            self.logger.error(f"❌ WhatsApp failed: {e}")
        
        return action
    
    async def send_email(
        self,
        incident_id: UUID,
        review_id: UUID,
        operator_id: str,
        synopsis: IncidentSynopsis,
        evidence_paths: List[str],
        target_email: str
    ) -> OperatorAction:
        """
        Send email alert with evidence attachments.
        
        Args:
            incident_id: Incident ID
            review_id: Review ID
            operator_id: Operator ID
            synopsis: Incident synopsis
            evidence_paths: Evidence snapshot paths
            target_email: Target email address
        
        Returns:
            OperatorAction object
        """
        action = OperatorAction(
            review_id=review_id,
            incident_id=incident_id,
            operator_id=operator_id,
            action_type=OperatorActionType.EMAIL,
            target=target_email
        )
        
        try:
            severity = synopsis.metadata.get("severity_score", 0)
            
            # Create email content
            subject = f"🚨 URGENT: {synopsis.incident_type.value.upper()} Detected - Severity {severity}/100"
            body = self._format_email_body(synopsis, severity)
            
            await self.email_client.send(
                to=target_email,
                subject=subject,
                body=body,
                attachments=evidence_paths
            )
            
            action.success = True
            self.logger.info(f"📧 Email sent to {target_email} with {len(evidence_paths)} attachments")
            
        except Exception as e:
            action.success = False
            action.error_message = str(e)
            self.logger.error(f"❌ Email failed: {e}")
        
        return action
    
    async def call_emergency_services(
        self,
        incident_id: UUID,
        review_id: UUID,
        operator_id: str,
        synopsis: IncidentSynopsis,
        service_type: str = "emergency"
    ) -> OperatorAction:
        """
        Call emergency services.
        
        Args:
            incident_id: Incident ID
            review_id: Review ID
            operator_id: Operator ID
            synopsis: Incident synopsis
            service_type: "emergency" (112) or "ambulance" (108)
        
        Returns:
            OperatorAction object
        """
        action = OperatorAction(
            review_id=review_id,
            incident_id=incident_id,
            operator_id=operator_id,
            action_type=OperatorActionType.EMERGENCY_CALL,
            target=self.emergency_numbers.get(service_type, "+91-112")
        )
        
        # Note: In production, this would actually call emergency services
        # For now, we log it as "prepared"
        
        self.logger.warning(
            f"🚑 EMERGENCY CALL PREPARED - {service_type.upper()} "
            f"({action.target}) for incident {incident_id}"
        )
        
        action.success = True
        action.notes = f"Emergency call prepared for {service_type}"
        
        return action
    
    def _format_whatsapp_message(
        self,
        synopsis: IncidentSynopsis,
        severity: int,
        evidence_paths: List[str]
    ) -> str:
        """Format WhatsApp message."""
        return f"""🚨 *GUARDIAN GAZE ALERT*

*Incident Type:* {synopsis.incident_type.value.upper()}
*Severity:* {severity}/100 ({synopsis.severity_level.value})
*Location:* {synopsis.location}
*Time:* {synopsis.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

*Summary:*
{synopsis.summary}

*Evidence:* {len(evidence_paths)} snapshots captured

*Action Required:*
{chr(10).join(f'• {action}' for action in synopsis.recommended_actions[:3])}

*Incident ID:* {synopsis.incident_id}
"""
    
    def _format_email_body(self, synopsis: IncidentSynopsis, severity: int) -> str:
        """Format email body."""
        return f"""
<html>
<body>
<h2>🚨 GUARDIAN GAZE INCIDENT ALERT</h2>

<h3>Incident Details:</h3>
<ul>
<li><strong>Type:</strong> {synopsis.incident_type.value.upper()}</li>
<li><strong>Severity:</strong> {severity}/100 ({synopsis.severity_level.value})</li>
<li><strong>Location:</strong> {synopsis.location}</li>
<li><strong>Time:</strong> {synopsis.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</li>
<li><strong>Incident ID:</strong> {synopsis.incident_id}</li>
</ul>

<h3>Summary:</h3>
<p>{synopsis.summary}</p>

<h3>Detailed Description:</h3>
<p>{synopsis.detailed_description}</p>

<h3>Recommended Actions:</h3>
<ul>
{''.join(f'<li>{action}</li>' for action in synopsis.recommended_actions)}
</ul>

<h3>Evidence:</h3>
<p>Please see attached snapshots showing the incident progression.</p>

<hr>
<p><em>This is an automated alert from Guardian Gaze AI Monitoring System</em></p>
</body>
</html>
"""
