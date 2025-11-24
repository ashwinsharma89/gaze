"""
Video processing module for frame extraction and management.
"""

import os
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID, uuid4

import cv2
import numpy as np
from PIL import Image

from src.config import settings
from src.models import VideoFrame
from src.utils import logger


class VideoProcessor:
    """Handles video processing and frame extraction."""

    def __init__(self) -> None:
        """Initialize video processor."""
        self.logger = logger.bind(component="VideoProcessor")
        self.frame_storage_path = Path(settings.frame_storage_path)
        self.frame_storage_path.mkdir(parents=True, exist_ok=True)
        self.frame_rate = 2  # Reduced from default (was 4-8) - Process 2 frames per second for faster processing
        self.adaptive_sampling = True  # Skip alternate frames for efficiency
        self.adaptive_threshold = 30.0  # Disable adaptive sampling for videos < 30 seconds (prevents missing brief incidents)
        self.temporal_buffer = 1.0  # Seconds to add before/after incident window
        self.skip_factor = 2  # Process every 2nd frame for 2x speed boost

    def extract_frames(
        self,
        video_path: str,
        job_id: Optional[UUID] = None,
        time_window: Optional[Tuple[float, float]] = None,
        adaptive_sampling: Optional[bool] = None,
    ) -> Tuple[List[VideoFrame], Optional[str]]:
        """
        Extract frames from video at specified frame rate with optimizations.

        Args:
            video_path: Path to video file
            job_id: Optional job ID for organizing frames
            time_window: Optional (start_time, end_time) in seconds to focus extraction
            adaptive_sampling: If True, skip alternate frames (default: True)

        Returns:
            Tuple of (list of VideoFrame objects, error message if any)
        """
        if job_id is None:
            job_id = uuid4()

        self.logger.info(f"Starting frame extraction from {video_path}")

        if not os.path.exists(video_path):
            error_msg = f"Video file not found: {video_path}"
            self.logger.error(error_msg)
            return [], error_msg

        try:
            # Open video file
            cap = cv2.VideoCapture(video_path)

            if not cap.isOpened():
                error_msg = f"Failed to open video file: {video_path}"
                self.logger.error(error_msg)
                return [], error_msg

            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

            self.logger.info(
                f"Video properties - FPS: {fps}, Total frames: {total_frames}, "
                f"Duration: {duration:.2f}s, Resolution: {width}x{height}"
            )

            # Check video duration
            if duration > settings.video_max_duration:
                self.logger.warning(
                    f"Video duration ({duration:.2f}s) exceeds maximum "
                    f"({settings.video_max_duration}s). Processing anyway."
                )

            # Calculate frame interval
            frame_interval = int(fps / self.frame_rate) if fps > 0 else 1
            
            # Smart adaptive sampling: disable for short videos
            use_adaptive = adaptive_sampling if adaptive_sampling is not None else self.adaptive_sampling
            
            # Override: Disable adaptive sampling for short videos (< threshold)
            if use_adaptive and duration < self.adaptive_threshold:
                use_adaptive = False
                self.logger.info(
                    f"Adaptive sampling disabled for short video ({duration:.2f}s < {self.adaptive_threshold}s threshold)"
                )
            
            # Apply skip factor for faster processing
            frame_interval *= self.skip_factor
            
            if use_adaptive:
                frame_interval *= 2  # Skip every other frame on top of skip factor
                self.logger.info(f"Adaptive sampling + skip factor enabled: Extracting 1 frame every {frame_interval} frames")
            else:
                self.logger.info(f"Skip factor {self.skip_factor}x: Extracting 1 frame every {frame_interval} frames")
            
            # Calculate time window if specified
            start_frame = 0
            end_frame = total_frames
            if time_window:
                start_time, end_time = time_window
                start_frame = max(0, int(start_time * fps))
                end_frame = min(total_frames, int(end_time * fps))
                self.logger.info(f"Time window: {start_time:.2f}s - {end_time:.2f}s (frames {start_frame}-{end_frame})")

            # Create job-specific directory
            job_dir = self.frame_storage_path / str(job_id)
            job_dir.mkdir(parents=True, exist_ok=True)

            frames: List[VideoFrame] = []
            frame_count = 0
            
            # Skip to start frame if time window specified
            if time_window and start_frame > 0:
                cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
                frame_count = start_frame

            while True:
                ret, frame = cap.read()

                if not ret:
                    break
                
                # Stop if beyond time window
                if time_window and frame_count >= end_frame:
                    break

                # Extract frame at specified interval
                if frame_count % frame_interval == 0:
                    timestamp = frame_count / fps if fps > 0 else 0
                    frame_id = uuid4()

                    # Save frame
                    frame_filename = f"frame_{frame_count:06d}_{frame_id}.jpg"
                    frame_path = job_dir / frame_filename

                    # Convert BGR to RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(frame_rgb)
                    img.save(str(frame_path), quality=95)

                    # Create VideoFrame object
                    video_frame = VideoFrame(
                        frame_id=frame_id,
                        timestamp=timestamp,
                        frame_number=frame_count,
                        file_path=str(frame_path),
                        width=width,
                        height=height,
                    )

                    frames.append(video_frame)

                    self.logger.debug(
                        f"Extracted frame {len(frames)} at {timestamp:.2f}s"
                    )

                frame_count += 1

            cap.release()

            self.logger.info(
                f"Frame extraction complete. Extracted {len(frames)} frames from {frame_count} total frames"
            )
            
            if time_window:
                self.logger.info(f"Focused extraction saved {total_frames - (end_frame - start_frame)} frames")
            if use_adaptive:
                self.logger.info(f"Adaptive sampling reduced frames by ~50%")

            return frames, None

        except Exception as e:
            error_msg = f"Error extracting frames: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            return [], error_msg

    def get_frame_image(self, frame_path: str) -> Optional[np.ndarray]:
        """
        Load frame image from file.

        Args:
            frame_path: Path to frame image

        Returns:
            Frame image as numpy array or None if error
        """
        try:
            if not os.path.exists(frame_path):
                self.logger.error(f"Frame file not found: {frame_path}")
                return None

            img = cv2.imread(frame_path)
            if img is None:
                self.logger.error(f"Failed to load frame: {frame_path}")
                return None

            return img

        except Exception as e:
            self.logger.error(f"Error loading frame: {str(e)}", exc_info=True)
            return None

    def cleanup_frames(self, job_id: UUID, keep_key_frames: bool = True) -> None:
        """
        Clean up extracted frames for a job.

        Args:
            job_id: Job ID
            keep_key_frames: Whether to keep key frames (incident frames)
        """
        try:
            job_dir = self.frame_storage_path / str(job_id)

            if not job_dir.exists():
                self.logger.warning(f"Job directory not found: {job_dir}")
                return

            if keep_key_frames:
                # TODO: Implement selective cleanup based on incident data
                self.logger.info(f"Keeping key frames for job {job_id}")
            else:
                # Delete all frames
                import shutil
                shutil.rmtree(job_dir)
                self.logger.info(f"Cleaned up all frames for job {job_id}")

        except Exception as e:
            self.logger.error(f"Error cleaning up frames: {str(e)}", exc_info=True)

    def get_video_info(self, video_path: str) -> Optional[dict]:
        """
        Get video information without extracting frames.

        Args:
            video_path: Path to video file

        Returns:
            Dictionary with video info or None if error
        """
        try:
            cap = cv2.VideoCapture(video_path)

            if not cap.isOpened():
                return None

            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

            cap.release()

            return {
                "fps": fps,
                "total_frames": total_frames,
                "duration": duration,
                "width": width,
                "height": height,
                "resolution": f"{width}x{height}",
            }

        except Exception as e:
            self.logger.error(f"Error getting video info: {str(e)}", exc_info=True)
            return None
    
    def extract_frames_two_pass(
        self,
        video_path: str,
        job_id: Optional[UUID] = None,
    ) -> Tuple[List[VideoFrame], Optional[str], Optional[Dict[str, Any]]]:
        """
        Two-pass frame extraction:
        Pass 1: Quick scan with adaptive sampling to detect incident timeframes
        Pass 2: Focused extraction around detected incidents
        
        Args:
            video_path: Path to video file
            job_id: Optional job ID for organizing frames
        
        Returns:
            Tuple of (frames, error, metadata with optimization stats)
        """
        if job_id is None:
            job_id = uuid4()
        
        self.logger.info("Starting two-pass optimized frame extraction")
        
        # Pass 1: Quick scan with adaptive sampling
        self.logger.info("Pass 1: Quick scan for incident detection")
        quick_frames, error = self.extract_frames(
            video_path=video_path,
            job_id=job_id,
            adaptive_sampling=True  # Skip alternate frames
        )
        
        if error:
            return [], error, None
        
        metadata = {
            "pass1_frames": len(quick_frames),
            "optimization": "two_pass",
            "adaptive_sampling": True,
            "temporal_windowing": False
        }
        
        # For now, return quick scan results
        # In future, we can add Pass 2 based on detected incidents
        return quick_frames, None, metadata
    
    def calculate_incident_window(
        self,
        incident_timestamps: List[float],
        buffer_seconds: Optional[float] = None
    ) -> Optional[Tuple[float, float]]:
        """
        Calculate optimal time window around incidents.
        
        Args:
            incident_timestamps: List of timestamps where incidents detected
            buffer_seconds: Buffer to add before/after (default: self.temporal_buffer)
        
        Returns:
            (start_time, end_time) tuple or None if no incidents
        """
        if not incident_timestamps:
            return None
        
        buffer = buffer_seconds if buffer_seconds is not None else self.temporal_buffer
        
        min_time = min(incident_timestamps) - buffer
        max_time = max(incident_timestamps) + buffer
        
        return (max(0, min_time), max_time)
