"""
Feedback system for false positive incidents to improve model accuracy.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from uuid import UUID

from src.models.operator_review import (
    FalsePositiveCategory,
    FalsePositiveFeedback,
)
from src.utils.logger import logger


class FeedbackSystem:
    """
    Manages feedback loop for false positive incidents.
    Stores false positive data for model retraining and improvement.
    """
    
    def __init__(
        self,
        feedback_dir: str = "data/feedback",
        training_data_dir: str = "data/training/false_positives"
    ):
        """
        Initialize feedback system.
        
        Args:
            feedback_dir: Directory to store feedback data
            training_data_dir: Directory for training dataset
        """
        self.feedback_dir = Path(feedback_dir)
        self.training_data_dir = Path(training_data_dir)
        
        self.feedback_dir.mkdir(parents=True, exist_ok=True)
        self.training_data_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger = logger.bind(component="FeedbackSystem")
        self.logger.info("Feedback system initialized")
    
    def submit_false_positive(
        self,
        incident_id: UUID,
        review_id: UUID,
        detection_frames: List[int],
        confidence: float,
        severity: int,
        category: FalsePositiveCategory,
        reason: str,
        evidence_paths: List[str],
        video_path: str,
        video_timestamp: float,
        operator_id: str,
        operator_notes: str,
        model_version: Optional[str] = None
    ) -> FalsePositiveFeedback:
        """
        Submit false positive feedback for model improvement.
        
        Args:
            incident_id: Incident ID
            review_id: Review ID
            detection_frames: Original detection frames
            confidence: Original confidence score
            severity: Original severity score
            category: False positive category
            reason: Reason for false positive
            evidence_paths: Paths to evidence snapshots
            video_path: Path to video file
            video_timestamp: Timestamp in video
            operator_id: Operator who marked it
            operator_notes: Operator notes
            model_version: Model version that made detection
        
        Returns:
            FalsePositiveFeedback object
        """
        feedback = FalsePositiveFeedback(
            incident_id=incident_id,
            review_id=review_id,
            original_detection_frames=detection_frames,
            original_confidence=confidence,
            original_severity=severity,
            category=category,
            reason=reason,
            evidence_snapshot_paths=evidence_paths,
            video_path=video_path,
            video_timestamp=video_timestamp,
            operator_id=operator_id,
            operator_notes=operator_notes,
            model_version_when_detected=model_version,
            submitted_for_training=True
        )
        
        # Save feedback
        self._save_feedback(feedback)
        
        # Add to training dataset
        self._add_to_training_dataset(feedback)
        
        self.logger.warning(
            f"📝 FALSE POSITIVE FEEDBACK SUBMITTED - "
            f"Incident: {incident_id}, Category: {category.value}"
        )
        
        # Log statistics
        self._log_feedback_stats()
        
        return feedback
    
    def get_feedback_by_category(
        self,
        category: FalsePositiveCategory
    ) -> List[FalsePositiveFeedback]:
        """Get all feedback for a specific category."""
        feedback_list = []
        
        for file_path in self.feedback_dir.glob("*.json"):
            try:
                with open(file_path, "r") as f:
                    data = json.load(f)
                    feedback = FalsePositiveFeedback(**data)
                    
                    if feedback.category == category:
                        feedback_list.append(feedback)
            except Exception as e:
                self.logger.error(f"Error loading feedback {file_path}: {e}")
        
        return feedback_list
    
    def get_all_feedback(self) -> List[FalsePositiveFeedback]:
        """Get all false positive feedback."""
        feedback_list = []
        
        for file_path in self.feedback_dir.glob("*.json"):
            try:
                with open(file_path, "r") as f:
                    data = json.load(f)
                    feedback = FalsePositiveFeedback(**data)
                    feedback_list.append(feedback)
            except Exception as e:
                self.logger.error(f"Error loading feedback {file_path}: {e}")
        
        return feedback_list
    
    def get_feedback_stats(self) -> dict:
        """Get statistics about false positive feedback."""
        all_feedback = self.get_all_feedback()
        
        if not all_feedback:
            return {
                "total_feedback": 0,
                "by_category": {},
                "avg_original_confidence": 0.0,
                "avg_original_severity": 0.0
            }
        
        # Count by category
        category_counts = {}
        for feedback in all_feedback:
            cat = feedback.category.value
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        # Calculate averages
        avg_confidence = sum(f.original_confidence for f in all_feedback) / len(all_feedback)
        avg_severity = sum(f.original_severity for f in all_feedback) / len(all_feedback)
        
        return {
            "total_feedback": len(all_feedback),
            "by_category": category_counts,
            "avg_original_confidence": round(avg_confidence, 2),
            "avg_original_severity": round(avg_severity, 1),
            "most_common_category": max(category_counts, key=category_counts.get) if category_counts else None
        }
    
    def export_training_dataset(self, output_path: str) -> dict:
        """
        Export false positive data as training dataset.
        
        Args:
            output_path: Path to export dataset
        
        Returns:
            Export statistics
        """
        all_feedback = self.get_all_feedback()
        
        training_data = {
            "dataset_type": "false_positives",
            "created_at": datetime.utcnow().isoformat(),
            "total_samples": len(all_feedback),
            "samples": []
        }
        
        for feedback in all_feedback:
            sample = {
                "incident_id": str(feedback.incident_id),
                "category": feedback.category.value,
                "reason": feedback.reason,
                "video_path": feedback.video_path,
                "timestamp": feedback.video_timestamp,
                "frames": feedback.original_detection_frames,
                "evidence_paths": feedback.evidence_snapshot_paths,
                "original_confidence": feedback.original_confidence,
                "original_severity": feedback.original_severity,
                "operator_notes": feedback.operator_notes,
                "label": "not_a_fall"  # Ground truth label
            }
            training_data["samples"].append(sample)
        
        # Save dataset
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, "w") as f:
            json.dump(training_data, f, indent=2)
        
        self.logger.info(
            f"📊 Training dataset exported: {len(all_feedback)} samples to {output_path}"
        )
        
        return {
            "total_samples": len(all_feedback),
            "output_path": str(output_path),
            "categories": self.get_feedback_stats()["by_category"]
        }
    
    def _save_feedback(self, feedback: FalsePositiveFeedback) -> None:
        """Save feedback to disk."""
        file_path = self.feedback_dir / f"{feedback.feedback_id}.json"
        
        with open(file_path, "w") as f:
            json.dump(feedback.model_dump(mode="json"), f, indent=2, default=str)
    
    def _add_to_training_dataset(self, feedback: FalsePositiveFeedback) -> None:
        """Add feedback to training dataset directory."""
        # Create category subdirectory
        category_dir = self.training_data_dir / feedback.category.value
        category_dir.mkdir(parents=True, exist_ok=True)
        
        # Save feedback in training directory
        file_path = category_dir / f"{feedback.incident_id}.json"
        
        training_sample = {
            "incident_id": str(feedback.incident_id),
            "label": "not_a_fall",
            "category": feedback.category.value,
            "reason": feedback.reason,
            "video_path": feedback.video_path,
            "timestamp": feedback.video_timestamp,
            "frames": feedback.original_detection_frames,
            "evidence_paths": feedback.evidence_snapshot_paths,
            "operator_notes": feedback.operator_notes,
            "created_at": feedback.created_at.isoformat()
        }
        
        with open(file_path, "w") as f:
            json.dump(training_sample, f, indent=2)
        
        feedback.training_dataset_added = True
        self._save_feedback(feedback)
    
    def _log_feedback_stats(self) -> None:
        """Log feedback statistics."""
        stats = self.get_feedback_stats()
        
        self.logger.info(
            f"📊 Feedback Stats - Total: {stats['total_feedback']}, "
            f"Categories: {stats['by_category']}, "
            f"Avg Confidence: {stats['avg_original_confidence']}, "
            f"Avg Severity: {stats['avg_original_severity']}"
        )
