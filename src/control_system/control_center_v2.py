"""
Guardian Gaze Control System V2 - Operator-Controlled Response.
Queues incidents for operator review instead of automatic alerts.
"""

import asyncio
from datetime import datetime
from typing import List
from uuid import UUID

from src.control_system.incident_queue import IncidentQueueManager
from src.models import IncidentSynopsis
from src.utils import logger


class ControlCenterV2:
    """
    Guardian Gaze Control Center V2 - Operator-Controlled.
    
    Instead of automatic alerts, this version:
    1. Queues incidents for operator review
    2. Sends alarm notification to operator dashboard
    3. Operator reviews evidence and decides actions
    4. Operator manually triggers alerts if confirmed
    5. Operator can mark as false positive for model improvement
    """
    
    # Emergency location details
    EMERGENCY_LOCATION = "Manyata Tech Park, H2 Building, Bangalore"
    EMERGENCY_LOCATION_COORDINATES = "13.0358° N, 77.6208° E"
    
    # Emergency contact numbers
    EMERGENCY_SERVICES = "+91-112"
    AMBULANCE_DIRECT = "+91-108"
    
    def __init__(self) -> None:
        """Initialize Control Center V2."""
        self.logger = logger.bind(component="ControlCenterV2")
        
        # Initialize incident queue
        self.queue_manager = IncidentQueueManager()
        
        self.logger.info("Guardian Gaze Control Center V2 (Operator-Controlled) initialized")
    
    async def handle_severe_incident(
        self,
        synopsis: IncidentSynopsis,
        evidence_paths: List[str],
        video_path: str
    ) -> dict:
        """
        Handle severe incident by queuing for operator review.
        
        Args:
            synopsis: Incident synopsis
            evidence_paths: Paths to evidence snapshots
            video_path: Path to video file
        
        Returns:
            Dictionary with queue status
        """
        severity_score = synopsis.metadata.get("severity_score", 0)
        
        if severity_score <= 70:
            self.logger.info(f"Incident severity {severity_score} <= 70, skipping control center")
            return {
                "handled": False,
                "reason": "Severity below threshold",
                "severity": severity_score
            }
        
        self.logger.warning(
            f"🚨 SEVERE INCIDENT DETECTED - Severity {severity_score}/100 - "
            f"Queuing for Operator Review"
        )
        
        # Add to incident queue
        queue_item = self.queue_manager.add_incident(
            incident_id=synopsis.incident_id,
            severity_score=severity_score,
            evidence_paths=evidence_paths,
            video_clip_path=video_path
        )
        
        # Send alarm notification to operator dashboard
        await self._send_operator_alarm(synopsis, queue_item)
        
        # Get queue stats
        queue_stats = self.queue_manager.get_queue_stats()
        
        results = {
            "incident_id": str(synopsis.incident_id),
            "severity": severity_score,
            "handled": True,
            "queued_for_review": True,
            "queue_position": queue_item.priority,
            "timestamp": datetime.utcnow().isoformat(),
            "operator_action_required": True,
            "queue_stats": queue_stats,
            "message": (
                f"Incident queued for operator review. "
                f"Priority: {queue_item.priority}, "
                f"Pending incidents: {queue_stats['pending']}"
            )
        }
        
        self.logger.info(
            f"✅ Incident {synopsis.incident_id} queued for operator review - "
            f"Priority: {queue_item.priority}"
        )
        
        return results
    
    async def _send_operator_alarm(
        self,
        synopsis: IncidentSynopsis,
        queue_item
    ) -> None:
        """
        Send alarm notification to operator dashboard.
        
        In production, this would:
        - Send desktop notification
        - Play alarm sound
        - Send SMS to on-duty operator
        - Update dashboard in real-time
        
        Args:
            synopsis: Incident synopsis
            queue_item: Queue item
        """
        severity_score = synopsis.metadata.get("severity_score", 0)
        
        alarm_message = (
            f"🚨 NEW INCIDENT ALERT\n"
            f"Type: {synopsis.incident_type.value.upper()}\n"
            f"Severity: {severity_score}/100\n"
            f"Location: {synopsis.location}\n"
            f"Priority: {queue_item.priority}\n"
            f"OPERATOR REVIEW REQUIRED"
        )
        
        self.logger.warning(f"🔔 OPERATOR ALARM: {alarm_message}")
        
        # In production, send actual notifications:
        # - Desktop notification (via WebSocket to dashboard)
        # - SMS to on-duty operator
        # - Play alarm sound on operator workstation
        # - Flash dashboard alert
    
    def get_pending_incidents(self) -> List:
        """Get all pending incidents awaiting review."""
        return self.queue_manager.get_all_pending()
    
    def get_queue_stats(self) -> dict:
        """Get queue statistics."""
        return self.queue_manager.get_queue_stats()
