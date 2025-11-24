"""
Synopsis Agent - Incident report generation.
Creates structured, channel-specific incident reports.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.agents.base_agent import BaseAgent
from src.models import (
    IncidentQualification,
    IncidentSeverity,
    IncidentSynopsis,
    IncidentType,
    ReportContent,
    ReportingChannel,
    VideoFrame,
)


class SynopsisAgent(BaseAgent):
    """
    Agent responsible for generating incident synopses.
    
    Creates structured, consistent reports tailored for different
    communication channels (Email, WhatsApp, SMS, Voice).
    """
    
    # Recommended actions by severity
    RECOMMENDED_ACTIONS = {
        IncidentSeverity.MAJOR: [
            "🚨 Call emergency services (911) immediately",
            "Check on the individual in person RIGHT NOW",
            "Do not move the person if injury is suspected",
            "Stay with them until help arrives",
            "Document the incident with photos/video if safe"
        ],
        IncidentSeverity.MODERATE: [
            "⚠️ Check on the individual promptly (within 5-10 minutes)",
            "Assess if medical attention is needed",
            "Document the incident for medical records",
            "Monitor for any changes in condition",
            "Contact healthcare provider if symptoms persist"
        ],
        IncidentSeverity.MINOR: [
            "ℹ️ Check on the individual when convenient",
            "Document the incident for records",
            "Monitor for patterns or recurring issues",
            "Discuss with caregiver during next check-in"
        ]
    }
    
    # Incident type descriptions
    INCIDENT_DESCRIPTIONS = {
        IncidentType.FALL: "A fall or person found on the ground",
        IncidentType.MEDICAL_DISTRESS: "Signs of medical distress or emergency",
        IncidentType.UNUSUAL_BEHAVIOR: "Unusual or concerning behavior",
        IncidentType.PROLONGED_INACTIVITY: "Prolonged period of inactivity",
        IncidentType.CONFUSION: "Signs of confusion or disorientation",
        IncidentType.EMERGENCY: "Emergency situation requiring immediate attention",
        IncidentType.UNKNOWN: "Unclassified incident"
    }
    
    def __init__(self) -> None:
        """Initialize Synopsis Agent."""
        super().__init__(agent_name="SynopsisAgent")
        self.log_info("Synopsis Agent initialized")
    
    async def process(
        self,
        qualification: IncidentQualification,
        frames: List[VideoFrame],
        context: Optional[Dict[str, Any]] = None
    ) -> IncidentSynopsis:
        """
        Generate incident synopsis.
        
        Args:
            qualification: Qualified incident from Qualification Agent
            frames: Video frames (for attaching key frames)
            context: Optional context information
        
        Returns:
            IncidentSynopsis with structured report
        """
        trace_id = self.start_trace("synopsis_generation")
        
        self.log_trace_step(
            "start",
            f"Generating synopsis for {qualification.incident_type}",
            {
                "incident_id": str(qualification.incident_id),
                "severity": str(qualification.severity_level)
            }
        )
        
        try:
            # Generate title
            title = self._generate_title(qualification)
            
            # Generate summary
            summary = self._generate_summary(qualification)
            
            # Generate detailed description
            detailed_description = self._generate_detailed_description(
                qualification,
                context
            )
            
            # Extract key observations
            key_observations = self._extract_key_observations(qualification)
            
            # Get recommended actions
            recommended_actions = self.RECOMMENDED_ACTIONS[qualification.severity_level]
            
            # Select key frames to attach (3 frames: onset, peak, current)
            attached_frames = self._select_key_frames(
                qualification.supporting_frames,
                frames
            )
            
            # Generate frame metadata for report
            frame_metadata = self._generate_frame_metadata(
                qualification.supporting_frames,
                frames,
                attached_frames
            )
            
            # Create synopsis
            synopsis = IncidentSynopsis(
                synopsis_id=uuid4(),
                incident_id=qualification.incident_id,
                title=title,
                summary=summary,
                detailed_description=detailed_description,
                severity_level=qualification.severity_level,
                incident_type=qualification.incident_type,
                location=context.get("location") if context else None,
                timestamp=datetime.utcnow(),
                duration_seconds=self._calculate_duration(qualification, frames),
                key_observations=key_observations,
                recommended_actions=recommended_actions,
                attached_frames=attached_frames,
                metadata={
                    "severity_score": qualification.severity_score,
                    "confidence": qualification.confidence,
                    "frame_count": len(qualification.supporting_frames),
                    "frame_metadata": frame_metadata
                }
            )
            
            self.log_trace_step(
                "complete",
                "Synopsis generated successfully",
                {
                    "title": title,
                    "key_observations_count": len(key_observations),
                    "attached_frames_count": len(attached_frames)
                }
            )
            
            self.log_info(f"Synopsis generated: {title}")
            
            self.end_trace("success")
            return synopsis
            
        except Exception as e:
            self.log_error(f"Error generating synopsis: {str(e)}", exc_info=True)
            self.log_trace_step("error", f"Synopsis generation failed: {str(e)}")
            self.end_trace("failure")
            raise
    
    def _generate_title(self, qualification: IncidentQualification) -> str:
        """Generate incident title."""
        incident_name = qualification.incident_type.value.replace("_", " ").title()
        severity = qualification.severity_level.value.upper()
        
        return f"{incident_name} Detected - {severity} Severity"
    
    def _generate_summary(self, qualification: IncidentQualification) -> str:
        """Generate concise summary."""
        incident_desc = self.INCIDENT_DESCRIPTIONS.get(
            qualification.incident_type,
            "An incident"
        )
        
        severity = qualification.severity_level.value
        
        return (
            f"A {severity} severity incident was detected: {incident_desc}. "
            f"Confidence: {qualification.confidence:.0%}. "
            f"Immediate attention recommended."
        )
    
    def _generate_detailed_description(
        self,
        qualification: IncidentQualification,
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Generate detailed description with temporal and behavioral analysis."""
        parts = [
            f"**Incident Type:** {qualification.incident_type.value.replace('_', ' ').title()}",
            f"**Severity:** {qualification.severity_level.value.upper()} ({qualification.severity_score}/100)",
            f"**Confidence:** {qualification.confidence:.0%}",
            f"**Detection Time:** {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}",
            ""
        ]
        
        if context and context.get("location"):
            parts.append(f"**Location:** {context['location']}")
            parts.append("")
        
        parts.append("**Analysis:**")
        parts.append(qualification.reasoning)
        parts.append("")
        
        if qualification.temporal_analysis:
            parts.append("**Temporal Analysis:**")
            parts.append(qualification.temporal_analysis)
            parts.append("")
        
        parts.append(
            f"This incident was validated across {len(qualification.supporting_frames)} "
            f"video frames to ensure accuracy and reduce false positives."
        )
        
        return "\n".join(parts)
    
    def _extract_key_observations(
        self,
        qualification: IncidentQualification
    ) -> List[str]:
        """Extract key observations from qualification."""
        observations = []
        
        # Add severity-based observation
        if qualification.severity_level == IncidentSeverity.MAJOR:
            observations.append("High severity incident requiring immediate attention")
        elif qualification.severity_level == IncidentSeverity.MODERATE:
            observations.append("Moderate severity incident requiring prompt attention")
        else:
            observations.append("Minor incident for monitoring and documentation")
        
        # Add confidence observation
        if qualification.confidence >= 0.9:
            observations.append(f"Very high confidence detection ({qualification.confidence:.0%})")
        elif qualification.confidence >= 0.75:
            observations.append(f"High confidence detection ({qualification.confidence:.0%})")
        
        # Add multi-frame observation
        if len(qualification.supporting_frames) >= 5:
            observations.append(
                f"Sustained incident across {len(qualification.supporting_frames)} frames"
            )
        elif len(qualification.supporting_frames) >= 3:
            observations.append("Validated across multiple frames")
        
        # Add incident-specific observations
        if qualification.incident_type == IncidentType.FALL:
            observations.append("Person detected on ground or in fallen position")
        elif qualification.incident_type == IncidentType.MEDICAL_DISTRESS:
            observations.append("Signs of medical distress observed")
        
        return observations
    
    def _select_key_frames(
        self,
        supporting_frame_ids: List[Any],
        frames: List[VideoFrame]
    ) -> List[str]:
        """
        Select 3 key frames to attach to report.
        
        Strategy:
        - First frame: Incident onset/detection
        - Middle frame: Peak of incident
        - Last frame: Current state/outcome
        
        Returns:
            List of frame file paths (max 3)
        """
        # Create mapping of frame IDs to paths
        frame_map = {frame.frame_id: frame.file_path for frame in frames}
        
        # Get paths for supporting frames
        frame_paths = []
        for frame_id in supporting_frame_ids:
            if frame_id in frame_map:
                frame_paths.append(frame_map[frame_id])
        
        if not frame_paths:
            return []
        
        # Select 3 key frames: beginning, middle, end
        if len(frame_paths) == 1:
            # Only one frame available
            return frame_paths
        elif len(frame_paths) == 2:
            # Two frames: first and last
            return frame_paths
        elif len(frame_paths) >= 3:
            # Three or more: select first, middle, last
            middle_idx = len(frame_paths) // 2
            return [
                frame_paths[0],           # First detection
                frame_paths[middle_idx],  # Middle/peak
                frame_paths[-1]           # Latest state
            ]
        
        return frame_paths
    
    def _generate_frame_metadata(
        self,
        supporting_frame_ids: List[Any],
        frames: List[VideoFrame],
        selected_frame_paths: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Generate metadata for each selected frame.
        
        Returns:
            List of dicts with frame number, timestamp, caption
        """
        # Create mapping of paths to frames
        path_to_frame = {frame.file_path: frame for frame in frames}
        
        metadata = []
        captions = ["Initial detection", "Peak incident", "Current state"]
        
        for idx, frame_path in enumerate(selected_frame_paths):
            if frame_path in path_to_frame:
                frame = path_to_frame[frame_path]
                caption = captions[idx] if idx < len(captions) else f"Frame {idx + 1}"
                
                metadata.append({
                    "frame_number": frame.frame_number,
                    "timestamp": frame.timestamp,
                    "file_path": frame_path,
                    "caption": caption,
                    "position": idx + 1,
                    "total": len(selected_frame_paths)
                })
        
        return metadata
    
    def _calculate_duration(
        self,
        qualification: IncidentQualification,
        frames: List[VideoFrame]
    ) -> Optional[float]:
        """Calculate incident duration in seconds."""
        if len(qualification.supporting_frames) < 2:
            return None
        
        # Get timestamps of first and last supporting frames
        frame_map = {frame.frame_id: frame.timestamp for frame in frames}
        
        timestamps = [
            frame_map[fid]
            for fid in qualification.supporting_frames
            if fid in frame_map
        ]
        
        if len(timestamps) < 2:
            return None
        
        return max(timestamps) - min(timestamps)
    
    # Channel-specific formatting methods
    
    def format_for_email(self, synopsis: IncidentSynopsis) -> ReportContent:
        """Format synopsis for email delivery."""
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background-color: {'#d32f2f' if synopsis.severity_level == IncidentSeverity.MAJOR else '#f57c00' if synopsis.severity_level == IncidentSeverity.MODERATE else '#1976d2'}; color: white; padding: 20px; }}
                .content {{ padding: 20px; }}
                .section {{ margin-bottom: 20px; }}
                .section h2 {{ color: #1976d2; border-bottom: 2px solid #1976d2; padding-bottom: 5px; }}
                .severity-badge {{ display: inline-block; padding: 5px 15px; border-radius: 5px; font-weight: bold; background-color: {'#d32f2f' if synopsis.severity_level == IncidentSeverity.MAJOR else '#f57c00' if synopsis.severity_level == IncidentSeverity.MODERATE else '#1976d2'}; color: white; }}
                ul {{ padding-left: 20px; }}
                li {{ margin-bottom: 8px; }}
                .footer {{ background-color: #f5f5f5; padding: 15px; text-align: center; font-size: 0.9em; color: #666; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🚨 Guardian Gaze Alert</h1>
                <h2>{synopsis.title}</h2>
            </div>
            
            <div class="content">
                <div class="section">
                    <p><strong>Time:</strong> {synopsis.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}</p>
                    <p><strong>Severity:</strong> <span class="severity-badge">{synopsis.severity_level.value.upper()}</span></p>
                    {f'<p><strong>Location:</strong> {synopsis.location}</p>' if synopsis.location else ''}
                </div>
                
                <div class="section">
                    <h2>Summary</h2>
                    <p>{synopsis.summary}</p>
                </div>
                
                <div class="section">
                    <h2>Detailed Description</h2>
                    <pre style="white-space: pre-wrap; background-color: #f5f5f5; padding: 15px; border-radius: 5px;">{synopsis.detailed_description}</pre>
                </div>
                
                <div class="section">
                    <h2>Key Observations</h2>
                    <ul>
                        {''.join(f'<li>{obs}</li>' for obs in synopsis.key_observations)}
                    </ul>
                </div>
                
                <div class="section">
                    <h2>Recommended Actions</h2>
                    <ul>
                        {''.join(f'<li>{action}</li>' for action in synopsis.recommended_actions)}
                    </ul>
                </div>
            </div>
            
            <div class="footer">
                <p>This alert was generated by Guardian Gaze AI Monitoring System</p>
                <p>For support, contact: support@guardiangaze.ai</p>
            </div>
        </body>
        </html>
        """
        
        return ReportContent(
            channel=ReportingChannel.EMAIL,
            subject=synopsis.title,
            body=synopsis.summary,
            html_body=html_body,
            attachments=synopsis.attached_frames
        )
    
    def format_for_sms(self, synopsis: IncidentSynopsis) -> ReportContent:
        """Format synopsis for SMS delivery (160 char limit)."""
        severity_emoji = "🚨" if synopsis.severity_level == IncidentSeverity.MAJOR else "⚠️"
        
        body = (
            f"{severity_emoji} ALERT: {synopsis.incident_type.value.upper()} - "
            f"{synopsis.severity_level.value.upper()}. "
            f"{synopsis.timestamp.strftime('%H:%M')}. "
            f"{synopsis.recommended_actions[0][:50]}"
        )
        
        # Truncate to 160 characters
        return ReportContent(
            channel=ReportingChannel.SMS,
            body=body[:160]
        )
    
    def format_for_whatsapp(self, synopsis: IncidentSynopsis) -> ReportContent:
        """Format synopsis for WhatsApp delivery."""
        severity_emoji = "🚨" if synopsis.severity_level == IncidentSeverity.MAJOR else "⚠️" if synopsis.severity_level == IncidentSeverity.MODERATE else "ℹ️"
        
        body = f"""{severity_emoji} *Guardian Gaze Alert*

*{synopsis.title}*

📅 *Time:* {synopsis.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
📊 *Severity:* {synopsis.severity_level.value.upper()}
{f'📍 *Location:* {synopsis.location}' if synopsis.location else ''}

*Summary:*
{synopsis.summary}

*Key Observations:*
{''.join(f'• {obs}' + chr(10) for obs in synopsis.key_observations[:3])}

*Recommended Actions:*
{''.join(f'• {action}' + chr(10) for action in synopsis.recommended_actions[:2])}

_Check email for full details and images._
"""
        
        return ReportContent(
            channel=ReportingChannel.WHATSAPP,
            body=body,
            attachments=synopsis.attached_frames[:1]  # One key image
        )
