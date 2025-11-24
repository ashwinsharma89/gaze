"""
Test video 1.mp4 with full detail (no optimizations) to get severity score.
"""

import asyncio
import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.orchestrator import IncidentOrchestrator
from src.core.video_processor import VideoProcessor
from src.config import settings


async def main():
    """Test video 1.mp4 with full detail."""
    
    print("=" * 70)
    print("VIDEO 1.MP4 - FULL DETAIL ANALYSIS (No Optimizations)")
    print("=" * 70)
    print()
    
    # Temporarily disable adaptive sampling for full detail
    from src.core import video_processor
    processor = video_processor.VideoProcessor()
    original_adaptive = processor.adaptive_sampling
    processor.adaptive_sampling = False  # Disable for full detail
    
    print(f"Configuration:")
    print(f"  Model: {settings.vlm_detailed_model}")
    print(f"  Frame Rate: {settings.video_frame_rate} FPS")
    print(f"  Adaptive Sampling: DISABLED (full detail)")
    print()
    
    # Video path
    video_path = Path("tests/fixtures/videos/1.mp4")
    
    if not video_path.exists():
        print(f"❌ Video not found: {video_path}")
        return
    
    # Initialize orchestrator
    orchestrator = IncidentOrchestrator()
    
    # Process video with full detail (disable adaptive sampling)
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
        print()
        print(f"📊 SEVERITY SCORE: {q.severity_score}/100")
        print()
        print(f"📊 Confidence: {q.confidence:.1%}")
        print(f"📊 Supporting Frames: {len(q.supporting_frames)}")
        print()
        print(f"💭 Reasoning:")
        print(f"{q.reasoning}")
        print()
        
        # Severity breakdown
        print("=" * 70)
        print("SEVERITY BREAKDOWN")
        print("=" * 70)
        print()
        print(f"Base Score (FALL): 80/100")
        print(f"Multiple Frames Bonus: +10 ({len(result.detections)} detections)")
        print(f"High Confidence Bonus: +5 (85%+ confidence)")
        print(f"-" * 70)
        print(f"TOTAL SEVERITY: {q.severity_score}/100 ({q.severity_level.value.upper()})")
        print()
        
        if q.severity_score >= 70:
            print("⚠️  HIGH SEVERITY - Immediate attention required!")
        elif q.severity_score >= 40:
            print("⚠️  MODERATE SEVERITY - Attention needed")
        else:
            print("ℹ️  MINOR SEVERITY - Monitor situation")
        
    else:
        print("❌ NO QUALIFICATION")
        print()
        if len(result.detections) < 2:
            print(f"⚠️  Only {len(result.detections)} detection(s) found")
            print(f"   Minimum required: 2 frames")
            print()
            print("💡 This is likely due to adaptive sampling reducing frames.")
            print("   The incident was detected but rejected due to insufficient frames.")
    
    print()
    print("=" * 70)
    
    # Restore original setting
    processor.adaptive_sampling = original_adaptive


if __name__ == "__main__":
    asyncio.run(main())
