"""
Data models for incident detection and management.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class IncidentSeverity(str, Enum):
    """Incident severity levels."""

    MINOR = "minor"  # 0-40
    MODERATE = "moderate"  # 41-70
    MAJOR = "major"  # 71-100


class IncidentType(str, Enum):
    """Types of incidents that can be detected."""

    FALL = "fall"
    MEDICAL_DISTRESS = "medical_distress"
    UNUSUAL_BEHAVIOR = "unusual_behavior"
    PROLONGED_INACTIVITY = "prolonged_inactivity"
    CONFUSION = "confusion"
    EMERGENCY = "emergency"
    UNKNOWN = "unknown"


class DistressType(str, Enum):
    """Types of audio distress detected."""
    
    SCREAM = "scream"
    GROAN = "groan"
    HELP_CALL = "help_call"
    FALL_SOUND = "fall_sound"
    LABORED_BREATHING = "labored_breathing"
    UNUSUAL_SILENCE = "unusual_silence"
    UNKNOWN = "unknown"


class IncidentStatus(str, Enum):
    """Incident processing status."""

    DETECTED = "detected"
    ANALYZING = "analyzing"
    QUALIFIED = "qualified"
    REPORTING = "reporting"
    REPORTED = "reported"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"


class VideoFrame(BaseModel):
    """Represents a single video frame."""

    frame_id: UUID = Field(default_factory=uuid4)
    timestamp: float = Field(description="Timestamp in video (seconds)")
    frame_number: int = Field(description="Frame number in sequence")
    file_path: str = Field(description="Path to saved frame image")
    width: int
    height: int
    extracted_at: datetime = Field(default_factory=datetime.utcnow)


class AudioSegment(BaseModel):
    """Represents an audio segment from video."""

    segment_id: UUID = Field(default_factory=uuid4)
    start_time: float = Field(description="Start time in seconds")
    end_time: float = Field(description="End time in seconds")
    file_path: Optional[str] = None
    transcription: Optional[str] = None
    audio_features: Optional[Dict[str, float]] = None
    contains_distress: bool = False
    confidence: float = 0.0


class IncidentDetection(BaseModel):
    """Initial incident detection from VLM."""

    detection_id: UUID = Field(default_factory=uuid4)
    frame_id: UUID
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    incident_type: IncidentType
    confidence: float = Field(ge=0.0, le=1.0)
    description: str
    bounding_box: Optional[Dict[str, int]] = None
    vlm_response: Dict[str, Any] = Field(default_factory=dict)


class IncidentQualification(BaseModel):
    """Qualified incident after agentic analysis."""

    qualification_id: UUID = Field(default_factory=uuid4)
    incident_id: UUID
    severity_score: int = Field(ge=0, le=100, description="Severity score 0-100")
    severity_level: IncidentSeverity
    incident_type: IncidentType
    confidence: float = Field(ge=0.0, le=1.0)
    is_false_positive: bool = False
    reasoning: str = Field(description="Agent reasoning for qualification")
    supporting_frames: List[UUID] = Field(default_factory=list)
    temporal_analysis: Optional[str] = None
    qualified_at: datetime = Field(default_factory=datetime.utcnow)

    @field_validator("severity_level", mode="before")
    @classmethod
    def determine_severity_level(cls, v: Any, info: Any) -> IncidentSeverity:
        """Determine severity level from score if not provided."""
        if isinstance(v, IncidentSeverity):
            return v

        score = info.data.get("severity_score", 0)
        if score <= 40:
            return IncidentSeverity.MINOR
        elif score <= 70:
            return IncidentSeverity.MODERATE
        else:
            return IncidentSeverity.MAJOR


class IncidentSynopsis(BaseModel):
    """Structured synopsis of an incident."""

    synopsis_id: UUID = Field(default_factory=uuid4)
    incident_id: UUID
    title: str
    summary: str = Field(description="Concise summary of incident")
    detailed_description: str = Field(description="Detailed incident description")
    severity_level: IncidentSeverity
    incident_type: IncidentType
    location: Optional[str] = None
    timestamp: datetime
    duration_seconds: Optional[float] = None
    key_observations: List[str] = Field(default_factory=list)
    recommended_actions: List[str] = Field(default_factory=list)
    attached_frames: List[str] = Field(default_factory=list, description="Frame file paths")
    attached_audio: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Incident(BaseModel):
    """Complete incident record."""

    incident_id: UUID = Field(default_factory=uuid4)
    video_id: UUID
    status: IncidentStatus = IncidentStatus.DETECTED
    
    # Detection data
    detections: List[IncidentDetection] = Field(default_factory=list)
    frames: List[VideoFrame] = Field(default_factory=list)
    audio_segments: List[AudioSegment] = Field(default_factory=list)
    
    # Audio analysis (optional - only if video has audio)
    audio_analysis: Optional["AudioAnalysis"] = None
    
    # Qualification data
    qualification: Optional[IncidentQualification] = None
    
    # Synopsis data
    synopsis: Optional[IncidentSynopsis] = None
    
    # Reporting data
    reported_channels: List[str] = Field(default_factory=list)
    acknowledgments: Dict[str, datetime] = Field(default_factory=dict)
    
    # Timestamps
    detected_at: datetime = Field(default_factory=datetime.utcnow)
    qualified_at: Optional[datetime] = None
    reported_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    
    # Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @property
    def severity_level(self) -> Optional[IncidentSeverity]:
        """Get incident severity level."""
        if self.qualification:
            return self.qualification.severity_level
        return None

    @property
    def severity_score(self) -> Optional[int]:
        """Get incident severity score."""
        if self.qualification:
            return self.qualification.severity_score
        return None

    @property
    def is_major_incident(self) -> bool:
        """Check if this is a major incident."""
        return self.severity_level == IncidentSeverity.MAJOR if self.severity_level else False

    @property
    def requires_immediate_action(self) -> bool:
        """Check if incident requires immediate action."""
        return self.is_major_incident and not self.resolved_at


class VideoProcessingJob(BaseModel):
    """Represents a video processing job."""

    job_id: UUID = Field(default_factory=uuid4)
    video_path: str
    video_duration: Optional[float] = None
    frame_count: Optional[int] = None
    status: str = "pending"  # pending, processing, completed, failed
    incidents_detected: List[UUID] = Field(default_factory=list)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AudioAnalysis(BaseModel):
    """Audio analysis results for distress detection."""
    
    analysis_id: UUID = Field(default_factory=uuid4)
    has_audio: bool = Field(description="Whether video has audio track")
    distress_detected: bool = Field(default=False, description="Whether distress sounds detected")
    distress_type: Optional[DistressType] = Field(default=None, description="Type of distress detected")
    confidence: float = Field(default=0.0, ge=0.0, le=1.0, description="Confidence score")
    audio_features: Dict[str, Any] = Field(default_factory=dict, description="Extracted audio features")
    timestamp: float = Field(default=0.0, description="Timestamp in video (seconds)")
    detected_sounds: List[str] = Field(default_factory=list, description="List of detected sounds")
    transcription: Optional[str] = Field(default=None, description="Speech transcription if available")
    created_at: datetime = Field(default_factory=datetime.now)
    
    @property
    def is_high_confidence(self) -> bool:
        """Check if detection has high confidence."""
        return self.confidence >= 0.7
    
    @property
    def requires_attention(self) -> bool:
        """Check if audio analysis requires attention."""
        return self.distress_detected and self.is_high_confidence
