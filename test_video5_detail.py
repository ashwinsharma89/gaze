"""
Test video 5.mp4 with detailed analysis.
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
    """Test video 5.mp4."""
    
    print("=" * 70)
    print("VIDEO 5.MP4 - DETAILED ANALYSIS")
    print("=" * 70)
    print()
    
    print(f"Configuration:")
    print(f"  Model: {settings.vlm_detailed_model}")
    print(f"  Frame Rate: {settings.video_frame_rate} FPS")
    print(f"  Smart Adaptive: ENABLED (auto-disabled for short videos)")
    print()
    
    # Video path
    video_path = Path("tests/fixtures/videos/5.mp4")
    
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
    
    # Get video info
    from src.core.video_processor import VideoProcessor
    processor = VideoProcessor()
    video_info = processor.get_video_info(str(video_path))
    
    if video_info:
        print(f"📹 Video Info:")
        print(f"   Duration: {video_info['duration']:.2f}s")
        print(f"   FPS: {video_info['fps']:.2f}")
        print(f"   Total Frames: {video_info['total_frames']}")
        print(f"   Resolution: {video_info['resolution']}")
        print()
    
    print(f"📊 Status: {result.status.value}")
    print(f"📊 Frames Analyzed: {len(result.frames)}")
    print(f"📊 Detections: {len(result.detections)}")
    print(f"⏱️  Processing Time: {processing_time:.1f}s")
    
    if len(result.frames) > 0:
        fps = len(result.frames) / processing_time
        print(f"⚡ Processing Speed: {fps:.2f} FPS")
    
    print()
    
    if result.detections:
        print("🔍 DETECTIONS FOUND:")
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
        print("⚠️  INCIDENT QUALIFIED")
        print()
        print(f"🎯 Incident Type: {q.incident_type.value.upper()}")
        print(f"🎯 Severity Level: {q.severity_level.value.upper()}")
        print(f"📊 SEVERITY SCORE: {q.severity_score}/100")
        print(f"📊 Confidence: {q.confidence:.1%}")
        print()
        print(f"💭 Reasoning:")
        print(f"{q.reasoning}")
        print()
        print("⚠️  This video was expected to be NORMAL activity.")
        print("   If qualified as incident, this may be a FALSE POSITIVE.")
    else:
        print("✅ NO INCIDENT QUALIFIED")
        print()
        if len(result.detections) == 0:
            print("✅ No detections found - video shows normal activity")
        elif len(result.detections) < 2:
            print(f"✅ Only {len(result.detections)} detection(s) found")
            print(f"   Below minimum threshold (2 frames required)")
            print(f"   Correctly filtered out as potential false positive")
        else:
            print(f"✅ {len(result.detections)} detections found but rejected by qualification")
            print(f"   Likely controlled movement or false positive")
        print()
        print("✅ CORRECT RESULT - Video shows normal activity")
    
    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    
    is_correct = result.qualification is None
    
    if is_correct:
        print("✅ TEST PASSED")
        print("   Video 5.mp4 correctly identified as normal activity")
    else:
        print("❌ TEST FAILED")
        print("   Video 5.mp4 incorrectly identified as incident")
        print("   This is a FALSE POSITIVE")
    
    print()
    
    # Note about adaptive sampling
    if video_info and video_info['duration'] < 10.0:
        print("💡 NOTE:")
        print(f"   Video duration ({video_info['duration']:.2f}s) < 10s threshold")
        print("   Smart adaptive sampling was DISABLED for full detail")
        print("   This ensures no incidents are missed in short videos")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
