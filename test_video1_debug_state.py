"""
Debug test to capture full state and qualification data.
"""

import asyncio
import sys
from pathlib import Path
import json

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.orchestrator import IncidentOrchestrator
from src.config import settings


async def main():
    """Test video 1.mp4 with state debugging."""
    
    print("=" * 70)
    print("VIDEO 1.MP4 - DEBUG STATE CAPTURE")
    print("=" * 70)
    print()
    
    # Video path
    video_path = Path("tests/fixtures/videos/1.mp4")
    
    if not video_path.exists():
        print(f"❌ Video not found: {video_path}")
        return
    
    # Initialize orchestrator
    orchestrator = IncidentOrchestrator()
    
    # Process video
    print("🎬 Processing video...")
    print()
    
    result = await orchestrator.process_video(str(video_path))
    
    print()
    print("=" * 70)
    print("INCIDENT OBJECT INSPECTION")
    print("=" * 70)
    print()
    
    print(f"Type: {type(result)}")
    print(f"Attributes: {dir(result)}")
    print()
    
    print("=" * 70)
    print("INCIDENT DETAILS")
    print("=" * 70)
    print()
    
    print(f"incident_id: {result.incident_id}")
    print(f"video_id: {result.video_id}")
    print(f"status: {result.status}")
    print(f"detected_at: {result.detected_at}")
    print(f"qualified_at: {result.qualified_at}")
    print(f"reported_at: {result.reported_at}")
    print()
    
    print(f"frames count: {len(result.frames)}")
    print(f"detections count: {len(result.detections)}")
    print()
    
    print("=" * 70)
    print("DETECTIONS")
    print("=" * 70)
    print()
    
    if result.detections:
        for i, detection in enumerate(result.detections, 1):
            print(f"Detection {i}:")
            print(f"  Frame ID: {detection.frame_id}")
            print(f"  Type: {detection.incident_type}")
            print(f"  Confidence: {detection.confidence:.1%}")
            print(f"  Description: {detection.description[:100]}...")
            print(f"  VLM Response Keys: {list(detection.vlm_response.keys())}")
            print(f"  Movement Type: {detection.vlm_response.get('movement_type', 'NOT SET')}")
            print(f"  Post-Event Behavior: {detection.vlm_response.get('post_event_behavior', 'NOT SET')}")
            print()
    else:
        print("No detections found")
        print()
    
    print("=" * 70)
    print("QUALIFICATION")
    print("=" * 70)
    print()
    
    if result.qualification:
        q = result.qualification
        print(f"✅ Qualification exists!")
        print()
        print(f"incident_id: {q.incident_id}")
        print(f"incident_type: {q.incident_type}")
        print(f"severity_level: {q.severity_level}")
        print(f"severity_score: {q.severity_score}/100")
        print(f"confidence: {q.confidence:.1%}")
        print()
        print(f"reasoning: {q.reasoning}")
        print()
        print(f"supporting_frames: {len(q.supporting_frames)}")
        print(f"timestamp: {q.timestamp}")
        print()
        print(f"metadata: {json.dumps(q.metadata, indent=2, default=str)}")
    else:
        print("❌ No qualification data")
        print()
        print("This means the qualification agent either:")
        print("1. Didn't run")
        print("2. Returned None (rejected as false positive)")
        print("3. Had an error")
    
    print()
    print("=" * 70)
    print("SYNOPSIS")
    print("=" * 70)
    print()
    
    if result.synopsis:
        print(f"✅ Synopsis exists!")
        print(f"Title: {result.synopsis.title}")
        print(f"Summary: {result.synopsis.summary[:200]}...")
    else:
        print("❌ No synopsis")
    
    print()
    print("=" * 70)
    print("METADATA")
    print("=" * 70)
    print()
    
    print(json.dumps(result.metadata, indent=2, default=str))
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
