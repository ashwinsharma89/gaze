"""
Monitoring Agent - Video frame analysis and incident detection.
Uses Vision-Language Models to identify potential safety incidents.
"""

import asyncio
from typing import Any, Dict, List, Optional
from uuid import uuid4

from src.agents.base_agent import BaseAgent
from src.config import settings
from src.integrations.vlm import AnthropicVLM, BaseVLM
from src.models import IncidentDetection, IncidentType, VideoFrame


class MonitoringAgent(BaseAgent):
    """
    Agent responsible for monitoring video frames and detecting incidents.
    
    Uses VLM (Claude Sonnet 4 or GPT-4 Vision) to analyze frames and identify
    potential safety incidents in elderly care environments.
    """
    
    def __init__(self, vlm_client: Optional[BaseVLM] = None) -> None:
        """
        Initialize Monitoring Agent.
        
        Args:
            vlm_client: Optional VLM client (defaults to Anthropic)
        """
        super().__init__(agent_name="MonitoringAgent")
        
        # Initialize VLM client
        if vlm_client is None:
            if settings.vlm_provider == "anthropic":
                self.vlm_client = AnthropicVLM()
            else:
                # TODO: Add OpenAI VLM support
                raise ValueError(f"VLM provider '{settings.vlm_provider}' not yet implemented")
        else:
            self.vlm_client = vlm_client
        
        self.log_info(f"Monitoring Agent initialized with {settings.vlm_provider} VLM")
    
    async def process(
        self,
        frames: List[VideoFrame],
        context: Optional[Dict[str, Any]] = None
    ) -> List[IncidentDetection]:
        """
        Process video frames and detect incidents.
        
        Args:
            frames: List of video frames to analyze
            context: Optional context information
        
        Returns:
            List of detected incidents
        """
        trace_id = self.start_trace("frame_analysis_batch")
        
        self.log_trace_step(
            "start",
            f"Starting analysis of {len(frames)} frames",
            {"frame_count": len(frames)}
        )
        
        detections: List[IncidentDetection] = []
        batch_size = settings.vlm_batch_size
        consecutive_high_conf = 0
        
        self.log_info(f"Processing {len(frames)} frames with batch size {batch_size}")
        
        try:
            # Process frames in parallel batches
            for i in range(0, len(frames), batch_size):
                batch = frames[i:i+batch_size]
                
                self.log_trace_step(
                    "analyze_batch",
                    f"Analyzing batch {i//batch_size + 1} ({len(batch)} frames)",
                    {"batch_start": i, "batch_size": len(batch)}
                )
                
                # Create parallel tasks for batch
                tasks = [
                    self.vlm_client.analyze_frame(
                        frame_path=frame.file_path,
                        timestamp=frame.timestamp,
                        frame_number=frame.frame_number,
                        context=context
                    )
                    for frame in batch
                ]
                
                # Execute batch in parallel
                try:
                    responses = await asyncio.gather(*tasks, return_exceptions=True)
                except Exception as e:
                    self.log_error(f"Batch analysis failed: {str(e)}", exc_info=True)
                    continue
                
                # Process responses
                for frame, response in zip(batch, responses):
                    if isinstance(response, Exception):
                        self.log_error(f"Frame {frame.frame_number} analysis failed: {str(response)}", exc_info=False)
                        consecutive_high_conf = 0
                        continue
                    
                    # Validate response has required attributes
                    if not hasattr(response, 'incident_detected') or not hasattr(response, 'confidence'):
                        self.log_error(f"Frame {frame.frame_number} returned invalid response structure")
                        consecutive_high_conf = 0
                        continue
                    
                    # Check if incident detected
                    if response.incident_detected and response.confidence >= settings.incident_confidence_threshold:
                        # Ensure we have a valid incident type
                        incident_type = response.incident_type if response.incident_type else IncidentType.UNKNOWN

                        detection = IncidentDetection(
                            detection_id=uuid4(),
                            frame_id=frame.frame_id,
                            incident_type=incident_type,
                            confidence=response.confidence,
                            description=response.description,
                            vlm_response=response.raw_response
                        )
                        detections.append(detection)
                        self.log_info(f"Incident detected in frame {frame.frame_number}: {detection.incident_type} (confidence: {detection.confidence:.0%})")
                        
                        # Track consecutive high-confidence detections for early termination
                        if response.confidence >= 0.90 and response.severity_estimate >= 80:
                            consecutive_high_conf += 1
                        else:
                            consecutive_high_conf = 0
                    else:
                        consecutive_high_conf = 0
                
                # Early termination check
                if settings.enable_early_termination and consecutive_high_conf >= settings.early_termination_threshold:
                    self.log_info(
                        f"Early termination: {consecutive_high_conf} consecutive high-confidence detections. "
                        f"Incident confirmed. Skipping remaining {len(frames) - (i + len(batch))} frames."
                    )
                    break
            
            self.log_trace_step(
                "complete",
                f"Analysis complete. Detected {len(detections)} incidents",
                {"total_detections": len(detections)}
            )
            
            self.end_trace("success")
            
            return detections
            
        except Exception as e:
            self.log_error(f"Error during frame analysis: {str(e)}", exc_info=True)
            self.log_trace_step(
                "error",
                f"Analysis failed: {str(e)}",
                {"error": str(e)}
            )
            self.end_trace("failure")
            raise
    
    async def analyze_single_frame(
        self,
        frame: VideoFrame,
        context: Optional[Dict[str, Any]] = None
    ) -> Optional[IncidentDetection]:
        """
        Analyze a single frame for incidents.
        
        Args:
            frame: Video frame to analyze
            context: Optional context
        
        Returns:
            IncidentDetection if incident found, None otherwise
        """
        detections = await self.process([frame], context)
        return detections[0] if detections else None
    
    async def get_incident_summary(
        self,
        detections: List[IncidentDetection]
    ) -> Dict[str, Any]:
        """
        Get summary statistics of detected incidents.
        
        Args:
            detections: List of incident detections
        
        Returns:
            Summary dictionary
        """
        if not detections:
            return {
                "total_incidents": 0,
                "incident_types": {},
                "avg_confidence": 0.0,
                "max_confidence": 0.0
            }
        
        # Count by type
        type_counts: Dict[str, int] = {}
        for detection in detections:
            incident_type = str(detection.incident_type)
            type_counts[incident_type] = type_counts.get(incident_type, 0) + 1
        
        # Calculate confidence stats
        confidences = [d.confidence for d in detections]
        avg_confidence = sum(confidences) / len(confidences)
        max_confidence = max(confidences)
        
        return {
            "total_incidents": len(detections),
            "incident_types": type_counts,
            "avg_confidence": avg_confidence,
            "max_confidence": max_confidence,
            "detections": [
                {
                    "type": str(d.incident_type),
                    "confidence": d.confidence,
                    "description": d.description
                }
                for d in detections
            ]
        }
