"""
Guardian Gaze Control System - Central monitoring and response system.
Handles severe incidents (severity > 70) with operator alerts and emergency response.
"""

import asyncio
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from src.integrations.communication.email_client import EmailClient
from src.integrations.communication.sms_client import SMSClient
from src.integrations.communication.voice_client import VoiceClient
from src.integrations.communication.whatsapp_client import WhatsAppClient
from src.models import IncidentSynopsis
from src.utils import logger


class ControlCenter:
    """
    Guardian Gaze Control Center for severe incident management.
    
    Monitors incidents with severity > 70 and coordinates emergency response
    including operator alerts and emergency services notification.
    """
    
    # Emergency location details
    EMERGENCY_LOCATION = "Manyata Tech Park, H2 Building, Bangalore"
    EMERGENCY_LOCATION_COORDINATES = "13.0358° N, 77.6208° E"
    
    # Emergency contact numbers
    EMERGENCY_SERVICES = "+91-112"  # India Emergency (Police, Fire, Ambulance)
    AMBULANCE_DIRECT = "+91-108"    # India Ambulance
    
    # Control center operator contacts
    OPERATOR_CONTACTS = [
        {
            "name": "Control Center Operator 1",
            "phone": "+919873471606",
            "whatsapp": "+919873471606",
            "email": "operator1@guardiangaze.com"
        },
        {
            "name": "Control Center Operator 2",
            "phone": "+919488154007",
            "whatsapp": "+919488154007",
            "email": "operator2@guardiangaze.com"
        }
    ]
    
    def __init__(self) -> None:
        """Initialize Control Center."""
        self.logger = logger.bind(component="ControlCenter")
        
        # Initialize communication clients
        self.voice_client = VoiceClient()
        self.whatsapp_client = WhatsAppClient()
        self.email_client = EmailClient()
        self.sms_client = SMSClient()
        
        self.logger.info("Guardian Gaze Control Center initialized")
    
    async def handle_severe_incident(
        self,
        synopsis: IncidentSynopsis,
        evidence_paths: List[str]
    ) -> dict:
        """
        Handle severe incident (severity > 70).
        
        Triggers:
        1. Operator alarm alerts
        2. WhatsApp notifications
        3. Voice calls to operators
        4. Email with evidence
        5. Emergency services notification
        
        Args:
            synopsis: Incident synopsis
            evidence_paths: Paths to evidence snapshots
        
        Returns:
            Dictionary with alert status
        """
        severity_score = synopsis.metadata.get("severity_score", 0)
        
        if severity_score <= 70:
            self.logger.info(f"Incident severity {severity_score} <= 70, skipping control center")
            return {"handled": False, "reason": "Severity below threshold"}
        
        self.logger.warning(
            f"🚨 SEVERE INCIDENT DETECTED - Severity {severity_score}/100 - "
            f"Activating Control Center Response"
        )
        
        results = {
            "incident_id": str(synopsis.incident_id),
            "severity": severity_score,
            "handled": True,
            "operator_alerts": [],
            "emergency_services": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # 1. Send operator alarm alerts (HIGHEST PRIORITY)
        self.logger.info("🚨 STEP 1: Sending operator alarm alerts")
        operator_results = await self._alert_operators(synopsis, evidence_paths)
        results["operator_alerts"] = operator_results
        
        # 2. Notify emergency services (if critical)
        if severity_score >= 90:
            self.logger.critical("🚨 CRITICAL INCIDENT - Notifying emergency services")
            emergency_results = await self._notify_emergency_services(synopsis)
            results["emergency_services"] = emergency_results
        
        return results
    
    async def _alert_operators(
        self,
        synopsis: IncidentSynopsis,
        evidence_paths: List[str]
    ) -> List[dict]:
        """
        Send alarm alerts to control center operators.
        
        Args:
            synopsis: Incident synopsis
            evidence_paths: Evidence file paths
        
        Returns:
            List of alert results
        """
        severity_score = synopsis.metadata.get("severity_score", 0)
        results = []
        
        for operator in self.OPERATOR_CONTACTS:
            operator_result = {
                "operator": operator["name"],
                "phone": operator["phone"],
                "alerts": {}
            }
            
            # 1. VOICE CALL (Immediate alarm)
            self.logger.info(f"📞 Calling operator: {operator['name']}")
            voice_success = await self._call_operator(operator, synopsis)
            operator_result["alerts"]["voice_call"] = voice_success
            
            # 2. WHATSAPP (Rich alert with details)
            self.logger.info(f"📱 Sending WhatsApp to operator: {operator['name']}")
            whatsapp_success = await self._whatsapp_operator(operator, synopsis)
            operator_result["alerts"]["whatsapp"] = whatsapp_success
            
            # 3. EMAIL (Detailed report with evidence)
            self.logger.info(f"📧 Sending email to operator: {operator['name']}")
            email_success = await self._email_operator(operator, synopsis, evidence_paths)
            operator_result["alerts"]["email"] = email_success
            
            results.append(operator_result)
        
        return results
    
    async def _call_operator(
        self,
        operator: dict,
        synopsis: IncidentSynopsis
    ) -> bool:
        """Make voice call to operator."""
        severity_score = synopsis.metadata.get("severity_score", 0)
        
        try:
            success = await self.voice_client.make_emergency_call(
                to=operator["phone"],
                incident_type=synopsis.incident_type.value,
                severity=severity_score,
                location=f"{synopsis.location or 'Unknown'} - {self.EMERGENCY_LOCATION}",
                timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            )
            
            if success:
                self.logger.info(f"✅ Voice call sent to {operator['name']}")
            else:
                self.logger.error(f"❌ Voice call failed to {operator['name']}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error calling operator: {str(e)}", exc_info=True)
            return False
    
    async def _whatsapp_operator(
        self,
        operator: dict,
        synopsis: IncidentSynopsis
    ) -> bool:
        """Send WhatsApp alert to operator."""
        severity_score = synopsis.metadata.get("severity_score", 0)
        
        message = f"""🚨 *CONTROL CENTER ALERT*

⚠️⚠️⚠️ *SEVERE INCIDENT DETECTED* ⚠️⚠️⚠️

*OPERATOR ACTION REQUIRED*

*Incident Details:*
• Type: {synopsis.incident_type.value.upper()}
• Severity: {severity_score}/100 (SEVERE)
• Location: {synopsis.location or 'Unknown'}
• Facility: {self.EMERGENCY_LOCATION}
• Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

*Person Status:*
{chr(10).join(['⚠️ ' + obs for obs in synopsis.key_observations[:3]])}

*IMMEDIATE OPERATOR ACTIONS:*
1️⃣ Acknowledge this alert immediately
2️⃣ Review incident evidence in dashboard
3️⃣ Dispatch on-site security/medical team
4️⃣ Call emergency services if needed: {self.EMERGENCY_SERVICES}
5️⃣ Monitor situation until resolved

*Emergency Location Details:*
📍 {self.EMERGENCY_LOCATION}
🗺️ Coordinates: {self.EMERGENCY_LOCATION_COORDINATES}

*Incident ID:* {synopsis.incident_id}

---
_Guardian Gaze Control Center_
_Respond immediately - Lives depend on it_"""
        
        try:
            success = await self.whatsapp_client.send(
                to=operator["whatsapp"],
                message=message
            )
            
            if success:
                self.logger.info(f"✅ WhatsApp sent to {operator['name']}")
            else:
                self.logger.error(f"❌ WhatsApp failed to {operator['name']}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error sending WhatsApp: {str(e)}", exc_info=True)
            return False
    
    async def _email_operator(
        self,
        operator: dict,
        synopsis: IncidentSynopsis,
        evidence_paths: List[str]
    ) -> bool:
        """Send email with evidence to operator."""
        severity_score = synopsis.metadata.get("severity_score", 0)
        
        subject = f"🚨 SEVERE INCIDENT ALERT - {synopsis.incident_type.value.upper()} - Severity {severity_score}/100"
        
        body = f"""GUARDIAN GAZE CONTROL CENTER
SEVERE INCIDENT ALERT - OPERATOR ACTION REQUIRED

INCIDENT SUMMARY:
================
Incident ID: {synopsis.incident_id}
Type: {synopsis.incident_type.value.upper()}
Severity: {severity_score}/100 (SEVERE)
Location: {synopsis.location or 'Unknown'}
Facility: {self.EMERGENCY_LOCATION}
Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

INCIDENT DESCRIPTION:
====================
{synopsis.summary}

{synopsis.detailed_description}

KEY OBSERVATIONS:
================
{chr(10).join(['• ' + obs for obs in synopsis.key_observations])}

RECOMMENDED ACTIONS:
===================
{chr(10).join(['• ' + action for action in synopsis.recommended_actions])}

OPERATOR RESPONSIBILITIES:
=========================
1. Acknowledge this alert immediately
2. Review attached evidence snapshots
3. Dispatch on-site response team to:
   {self.EMERGENCY_LOCATION}
   Coordinates: {self.EMERGENCY_LOCATION_COORDINATES}
4. Call emergency services if required:
   Emergency: {self.EMERGENCY_SERVICES}
   Ambulance: {self.AMBULANCE_DIRECT}
5. Monitor and document response
6. Update incident status in system

EVIDENCE FILES:
==============
{len(evidence_paths)} snapshot(s) attached for verification

EMERGENCY CONTACT INFORMATION:
============================
Emergency Services: {self.EMERGENCY_SERVICES}
Ambulance Direct: {self.AMBULANCE_DIRECT}
Location: {self.EMERGENCY_LOCATION}

This is an automated alert from Guardian Gaze Control Center.
Immediate action is required to ensure safety.

---
Guardian Gaze Control Center
Protecting Lives Through AI Monitoring"""
        
        try:
            success = await self.email_client.send(
                to=operator["email"],
                subject=subject,
                body=body,
                attachments=evidence_paths
            )
            
            if success:
                self.logger.info(f"✅ Email sent to {operator['name']}")
            else:
                self.logger.error(f"❌ Email failed to {operator['name']}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Error sending email: {str(e)}", exc_info=True)
            return False
    
    async def _notify_emergency_services(
        self,
        synopsis: IncidentSynopsis
    ) -> List[dict]:
        """
        Notify emergency services for critical incidents.
        
        Args:
            synopsis: Incident synopsis
        
        Returns:
            List of notification results
        """
        severity_score = synopsis.metadata.get("severity_score", 0)
        results = []
        
        # Emergency services message
        emergency_message = f"""EMERGENCY ALERT - Guardian Gaze AI Monitoring System

CRITICAL INCIDENT DETECTED

Type: {synopsis.incident_type.value.upper()}
Severity: {severity_score}/100 (CRITICAL)

LOCATION:
{self.EMERGENCY_LOCATION}
Coordinates: {self.EMERGENCY_LOCATION_COORDINATES}

SITUATION:
{synopsis.summary}

IMMEDIATE MEDICAL ATTENTION REQUIRED

Contact: Guardian Gaze Control Center
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Incident ID: {synopsis.incident_id}"""
        
        # Note: In production, this would integrate with emergency services API
        # For now, we log and prepare the notification
        
        self.logger.critical(
            f"🚨 EMERGENCY SERVICES NOTIFICATION PREPARED:\n{emergency_message}"
        )
        
        results.append({
            "service": "Emergency Services",
            "number": self.EMERGENCY_SERVICES,
            "status": "prepared",
            "message": "Emergency notification prepared (manual dispatch required)"
        })
        
        results.append({
            "service": "Ambulance",
            "number": self.AMBULANCE_DIRECT,
            "status": "prepared",
            "message": "Ambulance notification prepared (manual dispatch required)"
        })
        
        return results
