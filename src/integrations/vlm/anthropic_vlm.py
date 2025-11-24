"""
Anthropic Claude Vision-Language Model integration.
Two-Stage Analysis: Haiku 3.5 (pre-screening) + Sonnet 4.5 (detailed analysis).
Using the latest and best models from Anthropic (2025).
"""

import base64
from pathlib import Path
from typing import Any, Dict, Optional

import anthropic
from anthropic import AsyncAnthropic

from src.config import settings
from src.integrations.vlm.base_vlm import BaseVLM, VLMResponse
from src.models import IncidentType
from src.utils import logger


class AnthropicVLM(BaseVLM):
    """Anthropic Claude VLM implementation with two-stage analysis."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None
    ) -> None:
        """
        Initialize Anthropic VLM client with two-stage analysis.
        
        Args:
            api_key: Anthropic API key (defaults to settings)
            model_name: Model name (defaults to settings, uses detailed model)
        """
        api_key = api_key or settings.anthropic_api_key
        model_name = model_name or settings.vlm_detailed_model
        
        if not api_key:
            raise ValueError("Anthropic API key is required")
        
        super().__init__(api_key=api_key, model_name=model_name)
        
        self.client = AsyncAnthropic(api_key=api_key)
        self.logger = logger.bind(component="AnthropicVLM")
        
        # Two-stage models
        self.prescreening_model = settings.vlm_prescreening_model
        self.detailed_model = settings.vlm_detailed_model
        self.enable_two_stage = settings.enable_two_stage_analysis
        
        if self.enable_two_stage:
            self.logger.info(
                f"Initialized Two-Stage VLM: "
                f"Pre-screening={self.prescreening_model}, "
                f"Detailed={self.detailed_model}"
            )
        else:
            self.logger.info(f"Initialized Single-Stage VLM: {model_name}")
    
    async def analyze_frame(
        self,
        frame_path: str,
        timestamp: float,
        frame_number: int,
        context: Optional[Dict[str, Any]] = None
    ) -> VLMResponse:
        """
        Analyze a single frame using two-stage analysis:
        1. Fast pre-screening with Haiku
        2. Detailed analysis with Sonnet 4.5 (only if suspicious)
        
        Args:
            frame_path: Path to frame image
            timestamp: Timestamp in video
            frame_number: Frame number
            context: Optional context
        
        Returns:
            VLMResponse with detection results
        """
        try:
            self.logger.debug(
                f"Analyzing frame {frame_number} at {timestamp:.2f}s",
                frame_path=frame_path
            )
            
            # Read and encode image
            image_data = self._encode_image(frame_path)
            
            if self.enable_two_stage:
                # Stage 1: Fast pre-screening with Haiku
                prescreening_result = await self._prescreening_analysis(
                    image_data, timestamp, frame_number, context
                )
                
                # If no incident detected in pre-screening, return early
                if not prescreening_result.incident_detected or \
                   prescreening_result.confidence < settings.prescreening_confidence_threshold:
                    self.logger.debug(f"Frame {frame_number}: Pre-screening passed (no incident)")
                    return prescreening_result
                
                # Stage 2: Detailed analysis with Sonnet 4.5
                self.logger.debug(
                    f"Frame {frame_number}: Suspicious activity detected, "
                    f"running detailed analysis (confidence: {prescreening_result.confidence:.0%})"
                )
                return await self._detailed_analysis(
                    image_data, timestamp, frame_number, context
                )
            else:
                # Single-stage analysis (fallback)
                return await self._detailed_analysis(
                    image_data, timestamp, frame_number, context
                )
        except Exception as e:
            # Use repr() to avoid format string issues with error messages containing braces
            error_msg = repr(str(e))
            self.logger.error(f"Frame analysis failed: {error_msg}", exc_info=False)
            raise
    
    async def _prescreening_analysis(
        self,
        image_data: str,
        timestamp: float,
        frame_number: int,
        context: Optional[Dict[str, Any]] = None
    ) -> VLMResponse:
        """Fast pre-screening with Haiku."""
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(timestamp, frame_number, context)
        
        response = await self.client.messages.create(
            model=self.prescreening_model,
            max_tokens=settings.vlm_prescreening_max_tokens,
            temperature=settings.vlm_prescreening_temperature,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": user_prompt
                        }
                    ],
                }
            ],
        )
        
        return self._parse_response(response)
    
    async def _detailed_analysis(
        self,
        image_data: str,
        timestamp: float,
        frame_number: int,
        context: Optional[Dict[str, Any]] = None
    ) -> VLMResponse:
        """Detailed analysis with Sonnet 4.5."""
        system_prompt = self._build_system_prompt()
        user_prompt = self._build_user_prompt(timestamp, frame_number, context)
        
        response = await self.client.messages.create(
            model=self.detailed_model,
            max_tokens=settings.vlm_detailed_max_tokens,
            temperature=settings.vlm_detailed_temperature,
            system=system_prompt,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": user_prompt
                        }
                    ],
                }
            ],
        )
        
        return self._parse_response(response)
    
    async def analyze_multiple_frames(
        self,
        frame_paths: list[str],
        context: Optional[Dict[str, Any]] = None
    ) -> list[VLMResponse]:
        """
        Analyze multiple frames for temporal consistency.
        
        Args:
            frame_paths: List of frame paths
            context: Optional context
        
        Returns:
            List of VLMResponse objects
        """
        responses = []
        
        for i, frame_path in enumerate(frame_paths):
            response = await self.analyze_frame(
                frame_path=frame_path,
                timestamp=i * (1.0 / settings.video_frame_rate),
                frame_number=i,
                context=context
            )
            responses.append(response)
        
        return responses
    
    def _encode_image(self, image_path: str) -> str:
        """
        Encode image to base64.
        
        Args:
            image_path: Path to image file
        
        Returns:
            Base64 encoded image string
        """
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")
    
    def _parse_response(self, response: Any) -> VLMResponse:
        """
        Parse Claude API response into VLMResponse.
        
        Args:
            response: Claude API response
        
        Returns:
            Parsed VLMResponse
        """
        try:
            # Log the full response structure for debugging
            self.logger.debug(f"Response type: {type(response)}")
            self.logger.debug(f"Response attributes: {dir(response)}")
            
            # Check if response has content attribute
            if not hasattr(response, 'content'):
                self.logger.error(f"Response missing 'content' attribute. Response: {response}")
                raise AttributeError("Response object missing 'content' attribute")
            
            # Check if content is a list and has items
            if not response.content or len(response.content) == 0:
                self.logger.error(f"Response content is empty. Response: {response}")
                raise ValueError("Response content is empty")
            
            # Extract text content
            first_content = response.content[0]
            
            # Check if first content has 'text' attribute
            if not hasattr(first_content, 'text'):
                self.logger.error(f"Content item missing 'text' attribute. Content type: {type(first_content)}, Content: {first_content}")
                raise AttributeError(f"Content item has type '{type(first_content).__name__}' but expected text content")
            
            text_content = first_content.text
            
            self.logger.debug(f"VLM Response text (first 500 chars): {text_content[:500]}")
            
            # Parse the response text
            incident_detected = self._extract_boolean(text_content, "incident_detected")
            incident_type_str = self._extract_value(text_content, "incident_type")
            confidence = self._extract_float(text_content, "confidence")
            severity = self._extract_int(text_content, "severity_estimate")
            description = self._extract_value(text_content, "description") or text_content
            
            # Extract new temporal and contextual fields
            movement_type = self._extract_value(text_content, "movement_type") or "unknown"
            post_event_behavior = self._extract_value(text_content, "post_event_behavior") or "unknown"
            
            # Additional heuristic: if severity is high AND description mentions fall/floor, likely an incident
            # BUT: Don't override if severity is 0 (controlled movement) or if description mentions "bending" or "getting up"
            has_fall_keywords = ("lying on the floor" in text_content.lower() or
                                "on the ground" in text_content.lower() or
                                "fallen" in text_content.lower() or
                                "immediate response required" in text_content.lower())
            
            has_controlled_keywords = ("bending" in text_content.lower() or
                                      "getting up" in text_content.lower() or
                                      "getting back up" in text_content.lower() or
                                      "controlled" in text_content.lower() or
                                      "deliberate" in text_content.lower() or
                                      "picking" in text_content.lower())
            
            # Enhanced override logic with temporal and contextual checks
            if not incident_detected and severity >= 70 and has_fall_keywords and not has_controlled_keywords:
                # Additional checks: don't override if movement is controlled or person got up quickly
                if movement_type != "controlled" and post_event_behavior != "got_up_quickly":
                    self.logger.warning(f"Overriding incident_detected based on content analysis (severity: {severity})")
                    incident_detected = True
                    if not incident_type_str or incident_type_str == "none":
                        incident_type_str = "fall"
            
            # Override: If movement is controlled or person got up quickly, NOT an incident
            if incident_detected and (movement_type == "controlled" or post_event_behavior == "got_up_quickly"):
                self.logger.info(f"Overriding incident_detected to FALSE - controlled movement or quick recovery detected")
                incident_detected = False
                severity = min(severity, 30)  # Cap severity for controlled movements
            
            # Map incident type string to enum
            incident_type = None
            if incident_detected and incident_type_str:
                try:
                    # Clean the incident type string
                    clean_type = incident_type_str.lower().strip().replace(" ", "_")
                    incident_type = IncidentType(clean_type)
                except (ValueError, AttributeError) as e:
                    self.logger.warning(f"Could not parse incident type '{incident_type_str}': {e}")
                    # Default to unknown if type not recognized
                    incident_type = IncidentType.UNKNOWN
            
            # Extract key observations
            key_observations = self._extract_list(text_content, "key_observations")
            
            return VLMResponse(
                incident_detected=incident_detected,
                incident_type=incident_type,
                confidence=confidence,
                severity_estimate=severity,
                description=description,
                key_observations=key_observations,
                movement_type=movement_type,
                post_event_behavior=post_event_behavior,
                raw_response={
                    "text": text_content,
                    "model": response.model,
                    "usage": {
                        "input_tokens": response.usage.input_tokens,
                        "output_tokens": response.usage.output_tokens,
                    },
                    # Include temporal and contextual fields for qualification agent
                    "movement_type": movement_type,
                    "post_event_behavior": post_event_behavior,
                    "severity_estimate": severity,
                    "incident_detected": incident_detected,
                    "confidence": confidence
                }
            )
            
        except Exception as e:
            self.logger.error(f"Error parsing VLM response: {str(e)}", exc_info=True)
            # Return safe default - no incident detected
            return VLMResponse(
                incident_detected=False,
                confidence=0.0,
                severity_estimate=0,
                description=f"Error parsing response: {str(e)}",
                raw_response={"error": str(e), "text": text_content if 'text_content' in locals() else ""}
            )
    
    def _extract_boolean(self, text: str, key: str) -> bool:
        """Extract boolean value from text."""
        text_lower = text.lower()
        if f"{key}: true" in text_lower or f"{key}:true" in text_lower:
            return True
        if f"{key}: yes" in text_lower:
            return True
        return False
    
    def _extract_value(self, text: str, key: str) -> Optional[str]:
        """Extract string value from text."""
        try:
            # Look for pattern "key: value"
            lines = text.split('\n')
            for line in lines:
                if key.lower() in line.lower():
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        return parts[1].strip()
            return None
        except:
            return None
    
    def _extract_float(self, text: str, key: str) -> float:
        """Extract float value from text."""
        try:
            value_str = self._extract_value(text, key)
            if value_str:
                # Remove any non-numeric characters except . and -
                cleaned = ''.join(c for c in value_str if c.isdigit() or c in '.-')
                return float(cleaned)
            return 0.5  # Default confidence
        except:
            return 0.5
    
    def _extract_int(self, text: str, key: str) -> int:
        """Extract integer value from text."""
        try:
            value_str = self._extract_value(text, key)
            if value_str:
                # Remove any non-numeric characters
                cleaned = ''.join(c for c in value_str if c.isdigit())
                return int(cleaned)
            return 50  # Default severity
        except:
            return 50
    
    def _extract_list(self, text: str, key: str) -> list[str]:
        """Extract list of strings from text."""
        try:
            observations = []
            lines = text.split('\n')
            in_list = False
            
            for line in lines:
                if key.lower() in line.lower():
                    in_list = True
                    continue
                
                if in_list:
                    # Look for bullet points or numbered lists
                    line = line.strip()
                    if line.startswith('-') or line.startswith('•') or line[0:2].replace('.', '').isdigit():
                        # Remove bullet/number
                        cleaned = line.lstrip('-•0123456789. ')
                        if cleaned:
                            observations.append(cleaned)
                    elif not line:
                        # Empty line might end the list
                        if observations:
                            break
            
            return observations
        except:
            return []
