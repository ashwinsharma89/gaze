"""
Data models for operator review and feedback system.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class IncidentReviewStatus(str, Enum):
    """Status of incident review by operator."""
    
    PENDING = "pending"  # Waiting for operator review
    UNDER_REVIEW = "under_review"  # Operator is reviewing
    CONFIRMED = "confirmed"  # Operator confirmed as real incident
    FALSE_POSITIVE = "false_positive"  # Operator marked as false positive
    ESCALATED = "escalated"  # Escalated to supervisor


class OperatorActionType(str, Enum):
    """Types of actions operator can take."""
    
    VOICE_CALL = "voice_call"
    WHATSAPP = "whatsapp"
    EMAIL = "email"
    EMERGENCY_CALL = "emergency_call"
    MARK_FALSE_POSITIVE = "mark_false_positive"
    CONFIRM_INCIDENT = "confirm_incident"
    ADD_NOTES = "add_notes"


class FalsePositiveCategory(str, Enum):
    """Categories for false positive classification."""
    
    NORMAL_MOVEMENT = "normal_movement"  # Person walking, sitting normally
    PET_DETECTED = "pet_detected"  # Pet mistaken for person
    SHADOW_LIGHTING = "shadow_lighting"  # Shadows or lighting changes
    OBJECT_MOVEMENT = "object_movement"  # Moving objects (chair, etc.)
    CAMERA_SHAKE = "camera_shake"  # Camera movement/shake
    PARTIAL_OCCLUSION = "partial_occlusion"  # Person partially out of frame
    OTHER = "other"  # Other reasons


class OperatorReview(BaseModel):
    """Operator review of an incident."""
    
    review_id: UUID = Field(default_factory=uuid4)
    incident_id: UUID
    operator_id: str = Field(description="Operator username/ID")
    operator_name: str
    
    # Review status
    status: IncidentReviewStatus = IncidentReviewStatus.PENDING
    
    # Timestamps
    received_at: datetime = Field(default_factory=datetime.utcnow)
    review_started_at: Optional[datetime] = None
    review_completed_at: Optional[datetime] = None
    
    # Review details
    is_confirmed: bool = False
    is_false_positive: bool = False
    
    # False positive details (if applicable)
    false_positive_category: Optional[FalsePositiveCategory] = None
    false_positive_reason: Optional[str] = None
    
    # Operator notes
    operator_notes: str = ""
    
    # Actions taken
    actions_taken: List[OperatorActionType] = Field(default_factory=list)
    
    # Response time metrics
    response_time_seconds: Optional[float] = None
    
    # Feedback for model improvement
    feedback_submitted: bool = False
    feedback_data: Dict[str, Any] = Field(default_factory=dict)


class OperatorAction(BaseModel):
    """Individual action taken by operator."""
    
    action_id: UUID = Field(default_factory=uuid4)
    review_id: UUID
    incident_id: UUID
    operator_id: str
    
    # Action details
    action_type: OperatorActionType
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Action result
    success: bool = False
    error_message: Optional[str] = None
    
    # Additional details
    target: Optional[str] = None  # Phone number, email, etc.
    notes: Optional[str] = None


class FalsePositiveFeedback(BaseModel):
    """Feedback data for false positive incidents to improve model."""
    
    feedback_id: UUID = Field(default_factory=uuid4)
    incident_id: UUID
    review_id: UUID
    
    # Incident details
    original_detection_frames: List[int] = Field(default_factory=list)
    original_confidence: float
    original_severity: int
    
    # False positive classification
    category: FalsePositiveCategory
    reason: str
    
    # Evidence paths for retraining
    evidence_snapshot_paths: List[str] = Field(default_factory=list)
    video_path: str
    video_timestamp: float
    
    # Operator details
    operator_id: str
    operator_notes: str
    
    # Model improvement metadata
    submitted_for_training: bool = False
    training_dataset_added: bool = False
    model_version_when_detected: Optional[str] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processed_at: Optional[datetime] = None


class IncidentQueue(BaseModel):
    """Queue item for operator review."""
    
    queue_id: UUID = Field(default_factory=uuid4)
    incident_id: UUID
    
    # Priority
    severity_score: int
    priority: int = Field(default=1, description="1=highest, 5=lowest")
    
    # Status
    status: IncidentReviewStatus = IncidentReviewStatus.PENDING
    assigned_operator: Optional[str] = None
    
    # Evidence
    evidence_paths: List[str] = Field(default_factory=list)
    video_clip_path: Optional[str] = None
    
    # Timestamps
    queued_at: datetime = Field(default_factory=datetime.utcnow)
    assigned_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Metrics
    time_in_queue_seconds: Optional[float] = None


class OperatorMetrics(BaseModel):
    """Metrics for operator performance."""
    
    operator_id: str
    operator_name: str
    
    # Review counts
    total_reviews: int = 0
    confirmed_incidents: int = 0
    false_positives: int = 0
    
    # Response times
    avg_response_time_seconds: float = 0.0
    fastest_response_seconds: Optional[float] = None
    slowest_response_seconds: Optional[float] = None
    
    # Accuracy (if verified later)
    correct_confirmations: int = 0
    incorrect_confirmations: int = 0
    accuracy_rate: float = 0.0
    
    # Period
    period_start: datetime
    period_end: datetime
