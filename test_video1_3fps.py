"""
Test video 1.mp4 (fall video) with 3 FPS and Claude Sonnet 4.5.
This video contains an actual fall incident.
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
    """Test video 1.mp4 with 3 FPS."""
    
    print("=" * 70)
    print("VIDEO 1.MP4 TEST - FALL DETECTION")
    print("=" * 70)
    print()
    print(f"Configuration:")
    print(f"  Model: {settings.vlm_detailed_model}")
    print(f"  Frame Rate: {settings.video_frame_rate} FPS")
    print(f"  Batch Size: {settings.vlm_batch_size}")
    print(f"  Two-Stage: {settings.enable_two_stage_analysis}")
    print()
    
    # Video path
    video_path = Path("tests/fixtures/videos/1.mp4")
    
    if not video_path.exists():
        print(f"❌ Video not found: {video_path}")
        return
    
    print(f"📹 Video: {video_path}")
    print(f"📝 Expected: FALL INCIDENT DETECTED")
    print()
    
    # Initialize orchestrator
    print("Initializing orchestrator...")
    orchestrator = IncidentOrchestrator()
    print("✅ Orchestrator ready")
    print()
    
    # Process video
    print("🎬 Starting video processing...")
    print("-" * 70)
    print()
    
    import time
    start_time = time.time()
    
    result = await orchestrator.process_video(str(video_path))
    
    end_time = time.time()
    processing_time = end_time - start_time
    
    print()
    print("=" * 70)
    print("PROCESSING COMPLETE")
    print("=" * 70)
    print()
    print(f"📊 Incident ID: {result.incident_id}")
    print(f"📊 Status: {result.status.value}")
    print(f"📊 Frames Analyzed: {result.metadata.get('frames_analyzed', 'N/A')}")
    print(f"📊 Detections: {result.metadata.get('detections_count', 'N/A')}")
    print(f"⏱️  Processing Time: {processing_time:.1f} seconds")
    
    if result.metadata.get('frames_analyzed'):
        fps = result.metadata['frames_analyzed'] / processing_time
        print(f"⚡ Processing Speed: {fps:.2f} FPS")
    
    print()
    
    # Check if incident was detected
    if result.status.value == "detected":
        print("✅ INCIDENT DETECTED")
        print("-" * 70)
        
        if result.qualification:
            print(f"Type: {result.qualification.incident_type.value}")
            print(f"Severity: {result.qualification.severity_score}/100 ({result.qualification.severity_level.value})")
            print(f"Confidence: {result.qualification.confidence:.0%}")
            print()
            print(f"Reasoning: {result.qualification.reasoning}")
            print()
            print(f"Supporting Frames: {len(result.qualification.supporting_frames)}")
        else:
            print("⚠️ No qualification details available")
    else:
        print("❌ NO INCIDENT DETECTED")
        print("-" * 70)
        print("This is INCORRECT - video 1.mp4 contains a fall!")
    
    print()
    print("=" * 70)
    print("PERFORMANCE SUMMARY")
    print("=" * 70)
    
    frames = result.metadata.get('frames_analyzed', 0)
    print(f"Total Time: {processing_time:.1f}s")
    print(f"Frames: {frames}")
    
    if frames > 0:
        fps = frames / processing_time
        time_per_frame = processing_time / frames
        print(f"Speed: {fps:.2f} FPS")
        print(f"Batch Size: {settings.vlm_batch_size} frames")
        
        # Estimate for different batch sizes
        batch_count = (frames + settings.vlm_batch_size - 1) // settings.vlm_batch_size
        print(f"Batches: {batch_count}")
        print()
        print("BATCH SIZE COMPARISON:")
        print("-" * 70)
        print(f"Time per frame: {time_per_frame:.2f}s")
        print(f"Batch=5 estimate: ~{(frames / 5) * time_per_frame * 1.4:.1f}s")
        print(f"Batch=7 actual: {processing_time:.1f}s")
        print(f"Batch=10 estimate: ~{(frames / 10) * time_per_frame * 0.8:.1f}s")
    
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
