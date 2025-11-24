"""
Test video 2.mp4 with full detail analysis.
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
    """Test video 2.mp4 with full detail."""
    
    print("=" * 70)
    print("VIDEO 2.MP4 - FULL DETAIL ANALYSIS")
    print("=" * 70)
    print()
    
    print(f"Configuration:")
    print(f"  Model: {settings.vlm_detailed_model}")
    print(f"  Frame Rate: {settings.video_frame_rate} FPS")
    print(f"  Adaptive Sampling: DISABLED (full detail)")
    print()
    
    # Video path
    video_path = Path("tests/fixtures/videos/2.mp4")
    
    if not video_path.exists():
        print(f"❌ Video not found: {video_path}")
        return
    
    # Initialize orchestrator
    orchestrator = IncidentOrchestrator()
    
    # Process video with full detail
    print("🎬 Processing video...")
    print()
    
    import time
    start_time = time.time()
    
    result = await orchestrator.process_video(
        str(video_path),
        context={"adaptive_sampling": False}  # Disable for full detail
    )
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    print()
    print("=" * 70)
    print("RESULTS")
    print("=" * 70)
    print()
    
    print(f"📊 Status: {result.status.value}")
    print(f"📊 Frames: {len(result.frames)}")
    print(f"📊 Detections: {len(result.detections)}")
    print(f"⏱️  Processing Time: {processing_time:.1f}s")
    print()
    
    if result.detections:
        print("🔍 DETECTIONS:")
        print("-" * 70)
        for i, detection in enumerate(result.detections, 1):
            print(f"Detection {i}:")
            print(f"  Type: {detection.incident_type.value}")
            print(f"  Confidence: {detection.confidence:.0%}")
            print(f"  Movement: {detection.vlm_response.get('movement_type', 'N/A')}")
            print(f"  Post-Event: {detection.vlm_response.get('post_event_behavior', 'N/A')}")
            print(f"  Description: {detection.description[:100]}...")
            print()
    
    print("=" * 70)
    print("QUALIFICATION")
    print("=" * 70)
    print()
    
    if result.qualification:
        q = result.qualification
        print("✅ INCIDENT QUALIFIED")
        print()
        print(f"🎯 Incident Type: {q.incident_type.value.upper()}")
        print(f"🎯 Severity Level: {q.severity_level.value.upper()}")
        print(f"📊 SEVERITY SCORE: {q.severity_score}/100")
        print(f"📊 Confidence: {q.confidence:.1%}")
        print()
    else:
        print("✅ NO INCIDENT QUALIFIED")
        print()
        if len(result.detections) == 0:
            print("No detections found - video shows normal activity")
        elif len(result.detections) < 2:
            print(f"⚠️  Only {len(result.detections)} detection(s) found")
            print(f"   Minimum required: 2 frames for qualification")
            print()
            print("This is likely a false positive that was correctly filtered out.")
        else:
            print("Detections were rejected by qualification agent")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
