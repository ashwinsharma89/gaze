"""
Base Vision-Language Model interface.
Defines the contract for all VLM implementations.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

from src.models import IncidentType


class VLMResponse(BaseModel):
    """Standardized VLM response with temporal and contextual analysis."""
    
    incident_detected: bool = Field(description="Whether an incident was detected")
    incident_type: Optional[IncidentType] = None
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score 0-1")
    severity_estimate: int = Field(ge=0, le=100, description="Initial severity estimate 0-100")
    description: str = Field(description="Detailed description of what was observed")
    key_observations: list[str] = Field(default_factory=list)
    
    # Enhanced temporal and contextual fields
    movement_type: Optional[str] = Field(default="unknown", description="controlled, uncontrolled, or uncertain")
    post_event_behavior: Optional[str] = Field(default="unknown", description="got_up_quickly, struggling, motionless, or unknown")
    
    raw_response: Dict[str, Any] = Field(default_factory=dict)
    
    @property
    def confidence_percentage(self) -> int:
        """Get confidence as percentage."""
        return int(self.confidence * 100)
    
    @property
    def is_controlled_movement(self) -> bool:
        """Check if movement is controlled."""
        return self.movement_type == "controlled"
    
    @property
    def person_recovered_quickly(self) -> bool:
        """Check if person got up quickly after going down."""
        return self.post_event_behavior == "got_up_quickly"


class BaseVLM(ABC):
    """Base class for Vision-Language Model integrations."""
    
    def __init__(self, api_key: str, model_name: str) -> None:
        """
        Initialize VLM client.
        
        Args:
            api_key: API key for the VLM service
            model_name: Model identifier
        """
        self.api_key = api_key
        self.model_name = model_name
    
    @abstractmethod
    async def analyze_frame(
        self,
        frame_path: str,
        timestamp: float,
        frame_number: int,
        context: Optional[Dict[str, Any]] = None
    ) -> VLMResponse:
        """
        Analyze a video frame for incidents.
        
        Args:
            frame_path: Path to the frame image file
            timestamp: Timestamp in video (seconds)
            frame_number: Frame number in sequence
            context: Optional context information
        
        Returns:
            VLMResponse with incident detection results
        """
        pass
    
    @abstractmethod
    async def analyze_multiple_frames(
        self,
        frame_paths: list[str],
        context: Optional[Dict[str, Any]] = None
    ) -> list[VLMResponse]:
        """
        Analyze multiple frames for temporal consistency.
        
        Args:
            frame_paths: List of frame image file paths
            context: Optional context information
        
        Returns:
            List of VLMResponse objects
        """
        pass
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt for elderly care monitoring."""
        return """You are an AI assistant specialized in elderly care monitoring and safety.
Your task is to analyze video frames from elderly care facilities and identify potential safety incidents.

**INCIDENT TYPES TO DETECT:**
1. **FALL**: Person falling or lying on the ground UNEXPECTEDLY and UNABLE to get up
   - MUST have: Person on floor/ground in distress, unable to rise, awkward position
   - Look for: Sudden uncontrolled descent, person struggling, calling for help, remaining down
   - Severity: Usually HIGH (70-100)
   - **CRITICAL**: Only classify as fall if person CANNOT get up or appears injured

2. **MEDICAL_DISTRESS**: Signs of medical emergency
   - Look for: Clutching chest, difficulty breathing, facial distress, calling for help
   - Severity: HIGH (80-100)

3. **UNUSUAL_BEHAVIOR**: Confusion, disorientation, wandering
   - Look for: Aimless movement, confusion, repetitive actions
   - Severity: MODERATE (40-70)

4. **PROLONGED_INACTIVITY**: Not moving for extended period (when not sleeping)
   - Look for: Complete stillness in unusual locations
   - Severity: MODERATE (50-70)

5. **CONFUSION**: Disoriented behavior, lost appearance
   - Look for: Confused expressions, searching behavior
   - Severity: MODERATE (40-60)

**NORMAL ACTIVITIES (NOT INCIDENTS - DO NOT FLAG THESE):**
- **Bending down to pick something up** - controlled movement, person gets back up
- **Kneeling or crouching** - deliberate, controlled, person can stand up
- **Sitting down on floor deliberately** - controlled descent, person is stable
- **Tying shoes or adjusting clothing** - brief bending, person returns to standing
- **Exercising or stretching** - controlled floor movements
- Sitting down slowly and deliberately on furniture
- Lying in bed or on couch
- Walking with cane or walker
- Standing still briefly
- Normal daily activities (eating, reading, watching TV)

**KEY DISTINCTION - FALL vs CONTROLLED MOVEMENT:**
- **FALL**: Uncontrolled, sudden, person STAYS DOWN, appears distressed or injured
- **NOT A FALL**: Controlled bending/kneeling, person GETS BACK UP within a few seconds, appears purposeful

**ANALYSIS GUIDELINES:**
1. **Controlled vs Uncontrolled Movement:**
   - Controlled: Smooth, deliberate, person maintains balance, uses hands/knees
   - Uncontrolled: Sudden, rapid, loss of balance, no hand support, awkward landing

2. **Temporal Analysis:**
   - Fast descent (< 1 second) = likely fall
   - Slow descent (> 2 seconds) = likely controlled
   - Consider movement speed and fluidity

3. **Post-Event Behavior (CRITICAL):**
   - Gets up within 3-5 seconds = NOT a fall (controlled movement)
   - Stays down > 10 seconds = LIKELY a fall
   - Struggles to get up = DEFINITE fall
   - Remains motionless = CRITICAL fall

4. **Context Awareness:**
   - Look for: Objects being picked up, furniture being used, intentional tasks
   - Person reaching for something = controlled
   - Person adjusting shoes/clothing = controlled
   - No apparent purpose for being on ground = fall

5. **Decision Rules:**
   - Severity 0-30: Normal activity, controlled movement
   - Severity 40-60: Uncertain, needs more frames
   - Severity 70-100: Likely fall, immediate concern

6. **Override Conditions - DO NOT classify as fall if:**
   - Person is clearly picking up an object
   - Person is tying shoes or adjusting clothing
   - Person gets back up within 5 seconds
   - Movement is smooth and controlled
   - Person uses hands/knees to lower themselves
   - Person is exercising or stretching

7. **Multi-Frame Context:**
   - Consider what happened BEFORE and AFTER
   - Look for recovery attempts
   - Check for sustained distress

**OUTPUT FORMAT:**
You MUST provide your analysis in this EXACT format:

incident_detected: [true or false]
incident_type: [fall, medical_distress, unusual_behavior, prolonged_inactivity, confusion, emergency, or none]
confidence: [0.0 to 1.0]
severity_estimate: [0 to 100]
movement_type: [controlled, uncontrolled, uncertain]
post_event_behavior: [got_up_quickly, struggling, motionless, unknown]
description: [your detailed description]
key_observations:
- [observation 1]
- [observation 2]
- [observation 3]

IMPORTANT: 
- If person gets back up quickly (< 5 seconds), set incident_detected: false
- If movement is controlled and deliberate, set incident_detected: false
- Only set incident_detected: true for UNCONTROLLED falls where person CANNOT get up
- Use the EXACT format above with colons and values
- Focus on POST-EVENT behavior - this is the most critical indicator"""
    
    def _build_user_prompt(
        self,
        timestamp: float,
        frame_number: int,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Build the user prompt for frame analysis."""
        prompt = f"""Analyze this video frame from an elderly care monitoring system.

**Frame Information:**
- Timestamp: {timestamp:.2f} seconds
- Frame Number: {frame_number}
"""
        
        if context:
            prompt += f"\n**Additional Context:**\n"
            for key, value in context.items():
                prompt += f"- {key}: {value}\n"
        
        prompt += """
**Task:**
Carefully examine this frame and determine if there is a safety incident occurring.
Provide your analysis in a structured format following the guidelines above.

Focus on:
1. Is there a person in the frame?
2. What is their position and posture?
3. Are there any signs of distress or danger?
4. Is this a normal activity or a potential incident?
5. What is your confidence level?

Provide a clear, actionable assessment."""
        
        return prompt
