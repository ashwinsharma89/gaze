"""
Detailed test for video 1.mp4 to capture full qualification data including severity.
"""

import asyncio
import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.orchestrator import IncidentOrchestrator
from src.config import settings


async def main():
    """Test video 1.mp4 with full details."""
    
    print("=" * 70)
    print("VIDEO 1.MP4 - DETAILED FALL ANALYSIS")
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
    
    import time
    start_time = time.time()
    
    result = await orchestrator.process_video(str(video_path))
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    print()
    print("=" * 70)
    print("RESULTS")
    print("=" * 70)
    print()
    
    print(f"📊 Incident ID: {result.incident_id}")
    print(f"📊 Status: {result.status.value}")
    print(f"⏱️  Processing Time: {processing_time:.1f}s")
    print()
    
    if result.qualification:
        print("🎯 INCIDENT QUALIFICATION:")
        print("-" * 70)
        print(f"Type: {result.qualification.incident_type.value}")
        print(f"Severity Level: {result.qualification.severity_level.value}")
        print(f"Severity Score: {result.qualification.severity_score}/100")
        print(f"Confidence: {result.qualification.confidence:.1%}")
        print()
        print(f"Reasoning:")
        print(f"{result.qualification.reasoning}")
        print()
        print(f"Supporting Frames: {len(result.qualification.supporting_frames)}")
        print(f"Frame IDs: {[str(f)[:8] for f in result.qualification.supporting_frames]}")
        print()
        print(f"Metadata:")
        for key, value in result.qualification.metadata.items():
            print(f"  {key}: {value}")
    else:
        print("⚠️ No qualification data available")
        print()
        print("Result object attributes:")
        print(f"  status: {result.status}")
        print(f"  incident_id: {result.incident_id}")
        print(f"  qualification: {result.qualification}")
        print(f"  metadata: {result.metadata}")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
