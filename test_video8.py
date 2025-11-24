"""
Test video 8.mp4 with detailed analysis.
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
    """Test video 8.mp4."""
    
    print("=" * 70)
    print("VIDEO 8.MP4 - DETAILED ANALYSIS")
    print("=" * 70)
    print()
    
    print(f"Configuration:")
    print(f"  Model: {settings.vlm_detailed_model}")
    print(f"  Frame Rate: {settings.video_frame_rate} FPS")
    print(f"  Adaptive Threshold: 30 seconds")
    print(f"  High Confidence: 90%+")
    print()
    
    # Video path
    video_path = Path("tests/fixtures/videos/8.mp4")
    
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
        print("✅ NO DETECTIONS FOUND")
        print("   Video shows normal activity")
    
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
    else:
        print("✅ NO INCIDENT QUALIFIED")
        print()
        if len(result.detections) == 0:
            print("✅ No detections found - video shows normal activity")
        elif len(result.detections) == 1:
            det_conf = result.detections[0].confidence
            if det_conf < 0.90:
                print(f"✅ Single detection with {det_conf:.0%} confidence")
                print(f"   Below 90% threshold for single-frame acceptance")
                print(f"   Correctly filtered out")
            else:
                print(f"⚠️  Single detection with {det_conf:.0%} confidence")
                print(f"   Should have been accepted (≥90% threshold)")
                print(f"   Check qualification logs for reason")
        else:
            print(f"⚠️  {len(result.detections)} detections found but rejected")
            print(f"   Check qualification agent logs")
    
    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print()
    
    if result.qualification:
        print(f"⚠️  INCIDENT DETECTED: {result.qualification.incident_type.value.upper()}")
        print(f"   Severity: {result.qualification.severity_score}/100")
        print(f"   Confidence: {result.qualification.confidence:.0%}")
    else:
        print("✅ NO INCIDENT - Normal Activity")
    
    print()
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
