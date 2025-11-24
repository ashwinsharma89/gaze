"""
Incident queue management for operator review.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from uuid import UUID

from src.models.operator_review import (
    IncidentQueue,
    IncidentReviewStatus,
)
from src.utils.logger import logger


class IncidentQueueManager:
    """Manages queue of incidents awaiting operator review."""
    
    def __init__(self, queue_dir: str = "data/incident_queue"):
        """
        Initialize incident queue manager.
        
        Args:
            queue_dir: Directory to store queue data
        """
        self.queue_dir = Path(queue_dir)
        self.queue_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger.bind(component="IncidentQueue")
        
        # In-memory queue (priority sorted)
        self.queue: List[IncidentQueue] = []
        
        # Load existing queue
        self._load_queue()
        
        self.logger.info(f"Incident queue initialized: {len(self.queue)} items")
    
    def add_incident(
        self,
        incident_id: UUID,
        severity_score: int,
        evidence_paths: List[str],
        video_clip_path: Optional[str] = None
    ) -> IncidentQueue:
        """
        Add incident to queue for operator review.
        
        Args:
            incident_id: Unique incident identifier
            severity_score: Severity score (0-100)
            evidence_paths: Paths to evidence snapshots
            video_clip_path: Path to video clip
        
        Returns:
            IncidentQueue object
        """
        # Calculate priority based on severity
        priority = self._calculate_priority(severity_score)
        
        queue_item = IncidentQueue(
            incident_id=incident_id,
            severity_score=severity_score,
            priority=priority,
            evidence_paths=evidence_paths,
            video_clip_path=video_clip_path,
            status=IncidentReviewStatus.PENDING
        )
        
        # Add to queue
        self.queue.append(queue_item)
        
        # Sort by priority (1=highest)
        self.queue.sort(key=lambda x: (x.priority, x.queued_at))
        
        # Save to disk
        self._save_queue_item(queue_item)
        
        self.logger.warning(
            f"🚨 NEW INCIDENT QUEUED - ID: {incident_id}, "
            f"Severity: {severity_score}, Priority: {priority}"
        )
        
        return queue_item
    
    def get_next_incident(self, operator_id: str) -> Optional[IncidentQueue]:
        """
        Get next incident for operator to review.
        
        Args:
            operator_id: Operator ID
        
        Returns:
            Next incident in queue or None
        """
        for item in self.queue:
            if item.status == IncidentReviewStatus.PENDING:
                # Assign to operator
                item.status = IncidentReviewStatus.UNDER_REVIEW
                item.assigned_operator = operator_id
                item.assigned_at = datetime.utcnow()
                
                self._save_queue_item(item)
                
                self.logger.info(
                    f"Incident {item.incident_id} assigned to {operator_id}"
                )
                
                return item
        
        return None
    
    def complete_review(
        self,
        incident_id: UUID,
        status: IncidentReviewStatus
    ) -> bool:
        """
        Mark incident review as complete.
        
        Args:
            incident_id: Incident ID
            status: Final status (CONFIRMED or FALSE_POSITIVE)
        
        Returns:
            True if successful
        """
        for item in self.queue:
            if item.incident_id == incident_id:
                item.status = status
                item.completed_at = datetime.utcnow()
                
                # Calculate time in queue
                if item.queued_at and item.completed_at:
                    delta = item.completed_at - item.queued_at
                    item.time_in_queue_seconds = delta.total_seconds()
                
                self._save_queue_item(item)
                
                self.logger.info(
                    f"Review completed for {incident_id}: {status.value}"
                )
                
                return True
        
        return False
    
    def get_pending_count(self) -> int:
        """Get count of pending incidents."""
        return sum(
            1 for item in self.queue
            if item.status == IncidentReviewStatus.PENDING
        )
    
    def get_all_pending(self) -> List[IncidentQueue]:
        """Get all pending incidents."""
        return [
            item for item in self.queue
            if item.status == IncidentReviewStatus.PENDING
        ]
    
    def get_incident(self, incident_id: UUID) -> Optional[IncidentQueue]:
        """Get specific incident from queue."""
        for item in self.queue:
            if item.incident_id == incident_id:
                return item
        return None
    
    def _calculate_priority(self, severity_score: int) -> int:
        """
        Calculate priority based on severity.
        
        Args:
            severity_score: Severity (0-100)
        
        Returns:
            Priority (1=highest, 5=lowest)
        """
        if severity_score >= 90:
            return 1  # Critical
        elif severity_score >= 80:
            return 2  # High
        elif severity_score >= 70:
            return 3  # Medium
        elif severity_score >= 50:
            return 4  # Low
        else:
            return 5  # Very low
    
    def _save_queue_item(self, item: IncidentQueue) -> None:
        """Save queue item to disk."""
        file_path = self.queue_dir / f"{item.incident_id}.json"
        
        with open(file_path, "w") as f:
            json.dump(item.model_dump(mode="json"), f, indent=2, default=str)
    
    def _load_queue(self) -> None:
        """Load queue from disk."""
        self.queue = []
        
        for file_path in self.queue_dir.glob("*.json"):
            try:
                with open(file_path, "r") as f:
                    data = json.load(f)
                    item = IncidentQueue(**data)
                    
                    # Only load pending and under_review items
                    if item.status in [
                        IncidentReviewStatus.PENDING,
                        IncidentReviewStatus.UNDER_REVIEW
                    ]:
                        self.queue.append(item)
            except Exception as e:
                self.logger.error(f"Error loading queue item {file_path}: {e}")
        
        # Sort by priority
        self.queue.sort(key=lambda x: (x.priority, x.queued_at))
    
    def get_queue_stats(self) -> Dict:
        """Get queue statistics."""
        return {
            "total_items": len(self.queue),
            "pending": sum(1 for i in self.queue if i.status == IncidentReviewStatus.PENDING),
            "under_review": sum(1 for i in self.queue if i.status == IncidentReviewStatus.UNDER_REVIEW),
            "priority_1": sum(1 for i in self.queue if i.priority == 1),
            "priority_2": sum(1 for i in self.queue if i.priority == 2),
            "priority_3": sum(1 for i in self.queue if i.priority == 3),
        }
