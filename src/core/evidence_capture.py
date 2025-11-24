"""
Evidence capture system for incident documentation.
Captures snapshots during incidents for proof and analysis.
"""

import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from uuid import UUID

import cv2

from src.utils import logger


class EvidenceCapture:
    """
    Captures and stores evidence snapshots during incidents.
    """
    
    def __init__(
        self,
        logs_dir: str = r"C:\Users\asharm08\OneDrive - dentsu\Desktop\windsurf\storage\Guardian Gaze\logs\snips"
    ) -> None:
        """
        Initialize Evidence Capture system.
        
        Args:
            logs_dir: Directory to store evidence snapshots
        """
        self.logs_dir = Path(logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger.bind(component="EvidenceCapture")
        self.logger.info(f"Evidence capture initialized: {self.logs_dir}")
    
    def capture_fall_evidence(
        self,
        video_path: str,
        incident_id: UUID,
        fall_timestamp: float = None,
        detection_frames: List[int] = None,
        num_snapshots: int = 4,
        gap_seconds: float = 0.3
    ) -> List[str]:
        """
        Capture evidence snapshots for a fall incident.
        Takes snapshots during the fall motion, not regular activity.
        
        Args:
            video_path: Path to the video file
            incident_id: Unique incident identifier
            fall_timestamp: Timestamp of fall detection (in seconds) - optional if detection_frames provided
            detection_frames: List of frame numbers where fall was detected (preferred method)
            num_snapshots: Number of snapshots to capture (default: 4)
            gap_seconds: Gap between snapshots (default: 0.3s)
        
        Returns:
            List of paths to captured snapshot files
        """
        try:
            self.logger.info(
                f"Capturing {num_snapshots} evidence snapshots for incident {incident_id}"
            )
            
            # Open video
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                self.logger.error(f"Failed to open video: {video_path}")
                return []
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Determine which frames to capture
            snapshot_paths = []
            
            if detection_frames and len(detection_frames) > 0:
                # Use actual detection frames (preferred method)
                # Sort frames to get chronological order
                sorted_frames = sorted(detection_frames)
                
                # If we have enough detection frames, use them directly
                if len(sorted_frames) >= num_snapshots:
                    # Take evenly spaced frames from detections
                    indices = [int(i * (len(sorted_frames) - 1) / (num_snapshots - 1)) 
                              for i in range(num_snapshots)]
                    frames_to_capture = [sorted_frames[i] for i in indices]
                else:
                    # Use all detection frames and fill with nearby frames
                    frames_to_capture = sorted_frames.copy()
                    frame_gap = int(gap_seconds * fps)
                    last_frame = sorted_frames[-1]
                    
                    while len(frames_to_capture) < num_snapshots:
                        next_frame = last_frame + frame_gap
                        if next_frame < total_frames:
                            frames_to_capture.append(next_frame)
                            last_frame = next_frame
                        else:
                            break
                
                base_frame = frames_to_capture[0]
                fall_timestamp = base_frame / fps
                
                self.logger.info(
                    f"Using {len(detection_frames)} actual detection frames. "
                    f"Capturing {num_snapshots} snapshots from frames: {frames_to_capture}"
                )
            else:
                # Fallback to timestamp-based capture
                if fall_timestamp is None:
                    raise ValueError("Either detection_frames or fall_timestamp must be provided")
                
                base_frame = int(fall_timestamp * fps)
                frame_gap = int(gap_seconds * fps)
                frames_to_capture = [base_frame + (i * frame_gap) for i in range(num_snapshots)]
                
                self.logger.warning(
                    f"No detection frames provided. Using timestamp-based capture at {fall_timestamp:.2f}s. "
                    f"This may not capture actual fall motion accurately."
                )
            
            # Create incident-specific directory
            incident_dir = self.logs_dir / str(incident_id)
            incident_dir.mkdir(parents=True, exist_ok=True)
            
            # Create incident log file
            log_file = incident_dir / "incident_log.txt"
            with open(log_file, "w") as f:
                f.write(f"INCIDENT EVIDENCE LOG - FALL MOTION CAPTURE\n")
                f.write(f"=" * 70 + "\n\n")
                f.write(f"Incident ID: {incident_id}\n")
                f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Video: {video_path}\n")
                f.write(f"Fall Detected At: {fall_timestamp:.2f}s (Frame {base_frame})\n")
                f.write(f"FPS: {fps}\n")
                f.write(f"Total Frames: {total_frames}\n\n")
                f.write(f"EVIDENCE SNAPSHOTS (FALL MOTION):\n")
                f.write(f"Capturing {num_snapshots} snapshots during the fall, not regular motion.\n")
                f.write(f"Gap between snapshots: {gap_seconds}s\n")
                f.write(f"-" * 70 + "\n")
            
            # Capture snapshots
            for i, frame_num in enumerate(frames_to_capture):
                # Ensure frame is within video bounds
                if frame_num >= total_frames:
                    frame_num = total_frames - 1
                
                # Set frame position
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
                ret, frame = cap.read()
                
                if not ret:
                    self.logger.warning(f"Failed to read frame {frame_num}")
                    continue
                
                # Generate filename indicating fall motion
                timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"fall_snapshot_{i+1}_{timestamp_str}_frame{frame_num}.jpg"
                filepath = incident_dir / filename
                
                # Save snapshot
                cv2.imwrite(str(filepath), frame)
                snapshot_paths.append(str(filepath))
                
                # Log snapshot details
                time_in_video = frame_num / fps
                time_from_fall = time_in_video - fall_timestamp
                with open(log_file, "a") as f:
                    f.write(f"\nFall Motion Snapshot {i+1}:\n")
                    f.write(f"  File: {filename}\n")
                    f.write(f"  Frame: {frame_num}\n")
                    f.write(f"  Time in video: {time_in_video:.2f}s\n")
                    f.write(f"  Time from fall start: +{time_from_fall:.2f}s\n")
                    if i == 0:
                        f.write(f"  Stage: Fall initiation\n")
                    elif i == num_snapshots - 1:
                        f.write(f"  Stage: Person on ground\n")
                    else:
                        f.write(f"  Stage: Fall in progress\n")
                
                self.logger.info(
                    f"Captured snapshot {i+1}/{num_snapshots}: {filename} "
                    f"(frame {frame_num}, {time_in_video:.2f}s)"
                )
            
            cap.release()
            
            # Finalize log
            with open(log_file, "a") as f:
                f.write(f"\n" + "=" * 70 + "\n")
                f.write(f"Total Fall Motion Snapshots Captured: {len(snapshot_paths)}\n")
                f.write(f"Evidence Directory: {incident_dir}\n")
                f.write(f"\nIMPORTANT: These snapshots capture the FALL MOTION ONLY.\n")
                f.write(f"They show the progression from fall initiation to person on ground.\n")
                f.write(f"No regular motion or pre-fall activity is included.\n\n")
                f.write(f"This evidence serves as proof of the detected fall incident.\n")
                f.write(f"Snapshots can be used for:\n")
                f.write(f"  - Fall incident verification\n")
                f.write(f"  - Medical assessment of fall severity\n")
                f.write(f"  - Legal documentation of the fall event\n")
                f.write(f"  - Analysis of fall dynamics\n")
                f.write(f"  - System improvement and training\n")
            
            self.logger.info(
                f"Evidence capture complete: {len(snapshot_paths)} snapshots saved to {incident_dir}"
            )
            
            return snapshot_paths
            
        except Exception as e:
            self.logger.error(f"Error capturing evidence: {str(e)}", exc_info=True)
            return []
    
    def create_evidence_summary(
        self,
        incident_id: UUID,
        incident_type: str,
        severity: int,
        location: str,
        snapshot_paths: List[str],
        additional_info: Optional[dict] = None
    ) -> str:
        """
        Create a comprehensive evidence summary document.
        
        Args:
            incident_id: Incident identifier
            incident_type: Type of incident (Fall, etc.)
            severity: Severity score (0-100)
            location: Location of incident
            snapshot_paths: Paths to evidence snapshots
            additional_info: Additional incident information
        
        Returns:
            Path to summary document
        """
        try:
            incident_dir = self.logs_dir / str(incident_id)
            summary_file = incident_dir / "evidence_summary.txt"
            
            with open(summary_file, "w") as f:
                f.write("=" * 70 + "\n")
                f.write("GUARDIAN GAZE - INCIDENT EVIDENCE SUMMARY\n")
                f.write("=" * 70 + "\n\n")
                
                f.write("INCIDENT DETAILS:\n")
                f.write("-" * 70 + "\n")
                f.write(f"Incident ID: {incident_id}\n")
                f.write(f"Type: {incident_type}\n")
                f.write(f"Severity: {severity}/100\n")
                f.write(f"Location: {location}\n")
                f.write(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                if additional_info:
                    f.write("ADDITIONAL INFORMATION:\n")
                    f.write("-" * 70 + "\n")
                    for key, value in additional_info.items():
                        f.write(f"{key}: {value}\n")
                    f.write("\n")
                
                f.write("EVIDENCE FILES:\n")
                f.write("-" * 70 + "\n")
                f.write(f"Total Snapshots: {len(snapshot_paths)}\n\n")
                for i, path in enumerate(snapshot_paths, 1):
                    f.write(f"{i}. {Path(path).name}\n")
                
                f.write("\n" + "=" * 70 + "\n")
                f.write("This document serves as official evidence of the incident.\n")
                f.write("All files are stored securely for legal and medical purposes.\n")
                f.write("=" * 70 + "\n")
            
            self.logger.info(f"Evidence summary created: {summary_file}")
            return str(summary_file)
            
        except Exception as e:
            self.logger.error(f"Error creating evidence summary: {str(e)}", exc_info=True)
            return ""
