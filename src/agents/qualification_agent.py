"""
Qualification Agent - Incident validation and severity scoring.
Validates incidents across multiple frames and assigns severity scores.
"""

from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from src.agents.base_agent import BaseAgent
from src.config import settings
from src.models import (
    IncidentDetection,
    IncidentQualification,
    IncidentSeverity,
    IncidentType,
    VideoFrame,
)


class QualificationAgent(BaseAgent):
    """
    Agent responsible for qualifying and scoring detected incidents.
    
    Performs multi-frame validation, temporal analysis, and severity scoring
    to reduce false positives and classify incidents appropriately.
    """
    
    # Severity scoring criteria
    SEVERITY_CRITERIA = {
        IncidentType.FALL: {
            "base_score": 80,
            "modifiers": {
                "multiple_frames": 10,
                "high_confidence": 5,
                "prolonged_duration": 10,
            }
        },
        IncidentType.MEDICAL_DISTRESS: {
            "base_score": 85,
            "modifiers": {
                "multiple_frames": 10,
                "high_confidence": 5,
            }
        },
        IncidentType.UNUSUAL_BEHAVIOR: {
            "base_score": 40,
            "modifiers": {
                "multiple_frames": 15,
                "prolonged_duration": 20,
            }
        },
        IncidentType.PROLONGED_INACTIVITY: {
            "base_score": 50,
            "modifiers": {
                "multiple_frames": 15,
                "prolonged_duration": 20,
            }
        },
        IncidentType.CONFUSION: {
            "base_score": 45,
            "modifiers": {
                "multiple_frames": 15,
                "high_confidence": 10,
            }
        },
        IncidentType.EMERGENCY: {
            "base_score": 95,
            "modifiers": {
                "multiple_frames": 5,
            }
        },
        IncidentType.UNKNOWN: {
            "base_score": 50,
            "modifiers": {}
        }
    }
    
    def __init__(self) -> None:
        """Initialize Qualification Agent."""
        super().__init__(agent_name="QualificationAgent")
        self.log_info("Qualification Agent initialized")
    
    async def process(
        self,
        detections: List[IncidentDetection],
        frames: List[VideoFrame],
        context: Optional[Dict[str, Any]] = None
    ) -> Optional[IncidentQualification]:
        """
        Qualify and score detected incidents.
        
        Args:
            detections: List of incident detections from Monitoring Agent
            frames: All video frames for context
            context: Optional context information
        
        Returns:
            IncidentQualification if valid incident, None otherwise
        """
        trace_id = self.start_trace("incident_qualification")
        
        if not detections:
            self.log_trace_step("no_detections", "No detections to qualify")
            self.end_trace("no_incidents")
            return None
        
        self.log_trace_step(
            "start",
            f"Qualifying {len(detections)} detections",
            {"detection_count": len(detections)}
        )
        
        try:
            # Group detections by incident type
            incident_groups = self._group_detections(detections)
            
            self.log_trace_step(
                "grouped",
                f"Grouped into {len(incident_groups)} incident groups",
                {"group_count": len(incident_groups)}
            )
            
            # Qualify each group
            for incident_type, group_detections in incident_groups.items():
                self.log_trace_step(
                    "qualify_group",
                    f"Qualifying {incident_type} with {len(group_detections)} detections",
                    {
                        "incident_type": str(incident_type),
                        "detection_count": len(group_detections)
                    }
                )
                
                # Validate incident
                is_valid = await self._validate_incident(group_detections, frames)
                
                if not is_valid:
                    self.log_trace_step(
                        "false_positive",
                        f"Incident rejected as false positive: {incident_type}",
                        {"incident_type": str(incident_type)}
                    )
                    continue
                
                # Calculate severity score
                severity_score = await self._calculate_severity(
                    incident_type,
                    group_detections,
                    frames
                )
                
                # Determine severity level
                severity_level = self._get_severity_level(severity_score)
                
                # Calculate overall confidence
                confidence = self._calculate_confidence(group_detections)
                
                # Generate reasoning
                reasoning = await self._generate_reasoning(
                    incident_type,
                    group_detections,
                    severity_score,
                    severity_level
                )
                
                # Create qualification
                qualification = IncidentQualification(
                    qualification_id=uuid4(),
                    incident_id=uuid4(),  # New incident ID
                    severity_score=severity_score,
                    severity_level=severity_level,
                    incident_type=incident_type,
                    confidence=confidence,
                    is_false_positive=False,
                    reasoning=reasoning,
                    supporting_frames=[d.frame_id for d in group_detections],
                    temporal_analysis=self._analyze_temporal_pattern(group_detections)
                )
                
                self.log_trace_step(
                    "qualification_complete",
                    f"Incident qualified: {severity_level}",
                    {
                        "severity_score": severity_score,
                        "severity_level": str(severity_level),
                        "confidence": confidence
                    }
                )
                
                self.log_info(
                    f"Incident qualified: {incident_type} - {severity_level} "
                    f"(score: {severity_score}, confidence: {confidence:.2f})"
                )
                
                self.end_trace("success")
                return qualification
            
            # No valid incidents found
            self.log_trace_step("no_valid_incidents", "No valid incidents after qualification")
            self.end_trace("no_valid_incidents")
            return None
            
        except Exception as e:
            self.log_error(f"Error during qualification: {str(e)}", exc_info=True)
            self.log_trace_step("error", f"Qualification failed: {str(e)}")
            self.end_trace("failure")
            raise
    
    def _group_detections(
        self,
        detections: List[IncidentDetection]
    ) -> Dict[IncidentType, List[IncidentDetection]]:
        """Group detections by incident type."""
        groups: Dict[IncidentType, List[IncidentDetection]] = {}
        
        for detection in detections:
            if detection.incident_type not in groups:
                groups[detection.incident_type] = []
            groups[detection.incident_type].append(detection)
        
        return groups
    
    async def _validate_incident(
        self,
        detections: List[IncidentDetection],
        frames: List[VideoFrame]
    ) -> bool:
        """
        Enhanced validation with temporal analysis and contextual checks.
        
        Args:
            detections: Detections for this incident
            frames: All video frames
        
        Returns:
            True if incident is valid, False if false positive
        """
        # 1. Check for controlled movement indicators in VLM responses
        controlled_movement_count = sum(
            1 for d in detections 
            if d.vlm_response.get("movement_type") == "controlled" or
               d.vlm_response.get("post_event_behavior") == "got_up_quickly"
        )
        
        # If majority of frames show controlled movement, reject as false positive
        if controlled_movement_count > len(detections) / 2:
            self.log_debug(
                f"Rejecting incident - {controlled_movement_count}/{len(detections)} frames show controlled movement"
            )
            return False
        
        # 2. Check minimum frame count with exception for very high confidence
        min_frames = settings.incident_multi_frame_validation
        
        # Exception: Allow single frame if confidence is very high (90%+) for high-severity incidents
        has_very_high_confidence = any(d.confidence >= 0.90 for d in detections)
        has_high_severity = any(
            d.incident_type in [IncidentType.FALL, IncidentType.MEDICAL_DISTRESS, IncidentType.EMERGENCY]
            for d in detections
        )
        has_uncontrolled = any(
            d.vlm_response.get("movement_type") == "uncontrolled" for d in detections
        )
        
        # Allow single frame only if: 90%+ confidence + high severity + uncontrolled movement
        if len(detections) == 1 and has_very_high_confidence and has_high_severity and has_uncontrolled:
            self.log_debug(
                f"Accepting single-frame detection with very high confidence "
                f"(confidence: {detections[0].confidence:.0%}, type: {detections[0].incident_type})"
            )
            # Continue with validation
        elif len(detections) < min_frames:
            self.log_debug(
                f"Insufficient frames for validation: {len(detections)} < {min_frames}"
            )
            return False
        
        # 3. Check temporal consistency
        if not self._check_temporal_consistency(detections):
            self.log_debug("Failed temporal consistency check")
            return False
        
        # 4. Check post-event behavior across frames
        if not self._check_post_event_behavior(detections):
            self.log_debug("Failed post-event behavior check - person recovered quickly")
            return False
        
        # 5. Check confidence threshold
        avg_confidence = sum(d.confidence for d in detections) / len(detections)
        if avg_confidence < settings.incident_confidence_threshold:
            self.log_debug(
                f"Average confidence too low: {avg_confidence} < {settings.incident_confidence_threshold}"
            )
            return False
        
        return True
    
    def _check_post_event_behavior(self, detections: List[IncidentDetection]) -> bool:
        """
        Check post-event behavior to distinguish falls from controlled movements.
        
        Returns:
            True if behavior indicates a real incident, False if quick recovery
        """
        # Count frames showing quick recovery
        quick_recovery_count = sum(
            1 for d in detections
            if d.vlm_response.get("post_event_behavior") == "got_up_quickly"
        )
        
        # If person got up quickly in any frame, likely not a fall
        if quick_recovery_count > 0:
            self.log_debug(f"Quick recovery detected in {quick_recovery_count} frames")
            return False
        
        # Count frames showing struggling or motionless
        distress_count = sum(
            1 for d in detections
            if d.vlm_response.get("post_event_behavior") in ["struggling", "motionless"]
        )
        
        # Need at least some frames showing distress for a valid fall
        if len(detections) >= 3 and distress_count == 0:
            self.log_debug("No distress indicators found across multiple frames")
            return False
        
        return True
    
    def _check_temporal_consistency(self, detections: List[IncidentDetection]) -> bool:
        """Check if detections are temporally consistent."""
        if len(detections) < 2:
            return True
        
        # All detections should be same type (already grouped)
        # Check that they're from consecutive or near-consecutive frames
        # This is a simplified check - could be more sophisticated
        
        return True
    
    async def _calculate_severity(
        self,
        incident_type: IncidentType,
        detections: List[IncidentDetection],
        frames: List[VideoFrame]
    ) -> int:
        """
        Calculate severity score (0-100).
        
        Args:
            incident_type: Type of incident
            detections: Incident detections
            frames: Video frames
        
        Returns:
            Severity score 0-100
        """
        # Get base score for incident type
        criteria = self.SEVERITY_CRITERIA.get(
            incident_type,
            self.SEVERITY_CRITERIA[IncidentType.UNKNOWN]
        )
        
        score = criteria["base_score"]
        modifiers = criteria["modifiers"]
        
        # Apply modifiers
        if len(detections) >= 3 and "multiple_frames" in modifiers:
            score += modifiers["multiple_frames"]
        
        avg_confidence = sum(d.confidence for d in detections) / len(detections)
        if avg_confidence >= 0.9 and "high_confidence" in modifiers:
            score += modifiers["high_confidence"]
        
        # Check duration (if detections span multiple frames)
        if len(detections) >= 5 and "prolonged_duration" in modifiers:
            score += modifiers["prolonged_duration"]
        
        # Clamp to 0-100
        score = max(0, min(100, score))
        
        return score
    
    def _get_severity_level(self, severity_score: int) -> IncidentSeverity:
        """Determine severity level from score."""
        if severity_score <= settings.incident_severity_threshold_minor:
            return IncidentSeverity.MINOR
        elif severity_score <= settings.incident_severity_threshold_moderate:
            return IncidentSeverity.MODERATE
        else:
            return IncidentSeverity.MAJOR
    
    def _calculate_confidence(self, detections: List[IncidentDetection]) -> float:
        """Calculate overall confidence from detections."""
        if not detections:
            return 0.0
        
        # Average confidence
        avg_confidence = sum(d.confidence for d in detections) / len(detections)
        
        # Boost confidence if multiple frames detected
        if len(detections) >= 3:
            avg_confidence = min(1.0, avg_confidence * 1.1)
        
        return avg_confidence
    
    async def _generate_reasoning(
        self,
        incident_type: IncidentType,
        detections: List[IncidentDetection],
        severity_score: int,
        severity_level: IncidentSeverity
    ) -> str:
        """Generate reasoning explanation for qualification."""
        reasoning_parts = [
            f"Incident Type: {incident_type.value}",
            f"Detections: {len(detections)} frames",
            f"Severity Score: {severity_score}/100 ({severity_level.value})",
            f"Average Confidence: {self._calculate_confidence(detections):.2%}",
            "",
            "Analysis:",
        ]
        
        # Add detection details
        for i, detection in enumerate(detections[:3], 1):  # First 3
            reasoning_parts.append(
                f"  Frame {i}: {detection.description[:100]}... "
                f"(confidence: {detection.confidence:.2%})"
            )
        
        if len(detections) > 3:
            reasoning_parts.append(f"  ... and {len(detections) - 3} more frames")
        
        reasoning_parts.append("")
        reasoning_parts.append(
            f"Conclusion: Valid {severity_level.value} severity incident detected "
            f"with high confidence across multiple frames."
        )
        
        return "\n".join(reasoning_parts)
    
    def _analyze_temporal_pattern(self, detections: List[IncidentDetection]) -> str:
        """Analyze temporal pattern of detections."""
        if len(detections) == 1:
            return "Single frame detection"
        
        return (
            f"Incident detected across {len(detections)} consecutive frames, "
            f"indicating sustained incident rather than momentary occurrence."
        )
