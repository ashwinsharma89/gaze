"""
Test video 6.mp4 with FULL DETAIL to check for missed fall.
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
    """Test video 6.mp4 with full detail."""
    
    print("=" * 70)
    print("VIDEO 6.MP4 - FULL DETAIL ANALYSIS")
    print("=" * 70)
    print("⚠️  USER REPORTS: This video contains a FALL")
    print("   Investigating why it wasn't detected...")
    print()
    
    print(f"Configuration:")
    print(f"  Model: {settings.vlm_detailed_model}")
    print(f"  Frame Rate: {settings.video_frame_rate} FPS")
    print(f"  Adaptive Sampling: DISABLED (full detail)")
    print()
    
    # Video path
    video_path = Path("tests/fixtures/videos/6.mp4")
    
    if not video_path.exists():
        print(f"❌ Video not found: {video_path}")
        return
    
    # Get video info first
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
    
    # Initialize orchestrator
    orchestrator = IncidentOrchestrator()
    
    # Process video with FULL DETAIL
    print("🎬 Processing with FULL DETAIL (no adaptive sampling)...")
    print()
    
    import time
    start_time = time.time()
    
    result = await orchestrator.process_video(
        str(video_path),
        context={"adaptive_sampling": False}  # Force full detail
    )
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    print()
    print("=" * 70)
    print("RESULTS")
    print("=" * 70)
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
        print("=" * 70)
        for i, detection in enumerate(result.detections, 1):
            # Find the frame
            frame = next((f for f in result.frames if f.frame_id == detection.frame_id), None)
            timestamp = frame.timestamp if frame else 0
            frame_num = frame.frame_number if frame else 0
            
            print(f"\nDetection {i}:")
            print(f"  Frame Number: {frame_num}")
            print(f"  Timestamp: {timestamp:.2f}s")
            print(f"  Type: {detection.incident_type.value}")
            print(f"  Confidence: {detection.confidence:.0%}")
            print(f"  Movement: {detection.vlm_response.get('movement_type', 'N/A')}")
            print(f"  Post-Event: {detection.vlm_response.get('post_event_behavior', 'N/A')}")
            print(f"  Severity Estimate: {detection.vlm_response.get('severity_estimate', 'N/A')}")
            print(f"  Description: {detection.description[:150]}...")
            print()
    else:
        print("❌ NO DETECTIONS FOUND")
        print()
        print("This is unexpected if the video contains a fall.")
        print("Possible reasons:")
        print("  1. Fall might be very brief or subtle")
        print("  2. Person might be sitting/lying down normally")
        print("  3. VLM might not recognize it as a fall")
        print("  4. Frame rate might miss the fall moment")
    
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
        print(f"💭 Reasoning:")
        print(f"{q.reasoning}")
        print()
        print("✅ FALL DETECTED - System working correctly!")
    else:
        print("❌ NO INCIDENT QUALIFIED")
        print()
        if len(result.detections) == 0:
            print("⚠️  ISSUE: No detections found at all")
            print()
            print("Recommendations:")
            print("  1. Review video manually to confirm fall exists")
            print("  2. Check timestamp of fall in video")
            print("  3. May need to adjust detection sensitivity")
            print("  4. Consider if it's a different type of incident")
        elif len(result.detections) < 2:
            print(f"⚠️  ISSUE: Only {len(result.detections)} detection(s) found")
            print(f"   System requires 2+ frames for qualification")
            print()
            print("This suggests:")
            print("  - Fall might be very brief (< 1 second)")
            print("  - Only captured in 1 frame at 3 FPS")
            print("  - May need higher frame rate for brief incidents")
        else:
            print(f"⚠️  ISSUE: {len(result.detections)} detections found but rejected")
            print()
            print("Qualification agent rejected these detections.")
            print("Possible reasons:")
            print("  - Controlled movement detected")
            print("  - Person got up quickly")
            print("  - Failed temporal consistency check")
    
    print()
    print("=" * 70)
    print("ANALYSIS SUMMARY")
    print("=" * 70)
    print()
    
    if result.qualification:
        print("✅ FALL DETECTED - System working correctly")
    elif len(result.detections) > 0:
        print("⚠️  FALL DETECTED but REJECTED by qualification")
        print("   Review detection details above")
    else:
        print("❌ FALL NOT DETECTED")
        print("   This needs investigation")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
