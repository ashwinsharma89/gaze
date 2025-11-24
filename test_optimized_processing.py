"""
Test optimized video processing with adaptive sampling and temporal windowing.
"""

import asyncio
import sys
from pathlib import Path
import time

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.video_processor import VideoProcessor
from src.core.orchestrator import IncidentOrchestrator
from src.config import settings


async def test_optimization_comparison():
    """Compare standard vs optimized processing."""
    
    print("=" * 80)
    print("OPTIMIZED VIDEO PROCESSING TEST")
    print("=" * 80)
    print()
    
    video_path = Path("tests/fixtures/videos/1.mp4")
    
    if not video_path.exists():
        print(f"❌ Video not found: {video_path}")
        return
    
    processor = VideoProcessor()
    
    # Get video info
    info = processor.get_video_info(str(video_path))
    print(f"📹 Video: {video_path.name}")
    print(f"   Duration: {info['duration']:.2f}s")
    print(f"   FPS: {info['fps']:.2f}")
    print(f"   Total Frames: {info['total_frames']}")
    print()
    
    # Test 1: Standard extraction (no optimizations)
    print("=" * 80)
    print("TEST 1: STANDARD EXTRACTION (3 FPS, No Optimizations)")
    print("=" * 80)
    print()
    
    start = time.time()
    frames_standard, _ = processor.extract_frames(
        str(video_path),
        adaptive_sampling=False  # No optimization
    )
    time_standard = time.time() - start
    
    print(f"✅ Extracted {len(frames_standard)} frames in {time_standard:.2f}s")
    print()
    
    # Test 2: Adaptive sampling (skip alternate frames)
    print("=" * 80)
    print("TEST 2: ADAPTIVE SAMPLING (Skip Alternate Frames)")
    print("=" * 80)
    print()
    
    start = time.time()
    frames_adaptive, _ = processor.extract_frames(
        str(video_path),
        adaptive_sampling=True  # Skip every other frame
    )
    time_adaptive = time.time() - start
    
    print(f"✅ Extracted {len(frames_adaptive)} frames in {time_adaptive:.2f}s")
    print(f"📊 Reduction: {len(frames_standard) - len(frames_adaptive)} frames ({((len(frames_standard) - len(frames_adaptive)) / len(frames_standard) * 100):.0f}%)")
    print(f"⚡ Speedup: {time_standard / time_adaptive:.2f}x faster")
    print()
    
    # Test 3: Temporal windowing (focus on incident period)
    print("=" * 80)
    print("TEST 3: TEMPORAL WINDOWING (Focus on 5-9 second period)")
    print("=" * 80)
    print()
    
    # Simulate incident detected between 6-8 seconds
    # Add 1 second buffer on each side = 5-9 seconds
    incident_window = (5.0, 9.0)
    
    start = time.time()
    frames_windowed, _ = processor.extract_frames(
        str(video_path),
        time_window=incident_window,
        adaptive_sampling=False
    )
    time_windowed = time.time() - start
    
    print(f"✅ Extracted {len(frames_windowed)} frames in {time_windowed:.2f}s")
    print(f"📊 Reduction: {len(frames_standard) - len(frames_windowed)} frames ({((len(frames_standard) - len(frames_windowed)) / len(frames_standard) * 100):.0f}%)")
    print(f"⚡ Speedup: {time_standard / time_windowed:.2f}x faster")
    print()
    
    # Test 4: Combined optimization (adaptive + windowing)
    print("=" * 80)
    print("TEST 4: COMBINED OPTIMIZATION (Adaptive + Windowing)")
    print("=" * 80)
    print()
    
    start = time.time()
    frames_combined, _ = processor.extract_frames(
        str(video_path),
        time_window=incident_window,
        adaptive_sampling=True
    )
    time_combined = time.time() - start
    
    print(f"✅ Extracted {len(frames_combined)} frames in {time_combined:.2f}s")
    print(f"📊 Reduction: {len(frames_standard) - len(frames_combined)} frames ({((len(frames_standard) - len(frames_combined)) / len(frames_standard) * 100):.0f}%)")
    print(f"⚡ Speedup: {time_standard / time_combined:.2f}x faster")
    print()
    
    # Summary
    print("=" * 80)
    print("OPTIMIZATION SUMMARY")
    print("=" * 80)
    print()
    print(f"{'Method':<30} {'Frames':<10} {'Time':<10} {'Speedup':<10} {'Savings'}")
    print("-" * 80)
    print(f"{'Standard (3 FPS)':<30} {len(frames_standard):<10} {time_standard:<10.2f} {'1.00x':<10} {'0%'}")
    print(f"{'Adaptive Sampling':<30} {len(frames_adaptive):<10} {time_adaptive:<10.2f} {f'{time_standard/time_adaptive:.2f}x':<10} {f'{((len(frames_standard)-len(frames_adaptive))/len(frames_standard)*100):.0f}%'}")
    print(f"{'Temporal Windowing':<30} {len(frames_windowed):<10} {time_windowed:<10.2f} {f'{time_standard/time_windowed:.2f}x':<10} {f'{((len(frames_standard)-len(frames_windowed))/len(frames_standard)*100):.0f}%'}")
    print(f"{'Combined (Best)':<30} {len(frames_combined):<10} {time_combined:<10.2f} {f'{time_standard/time_combined:.2f}x':<10} {f'{((len(frames_standard)-len(frames_combined))/len(frames_standard)*100):.0f}%'}")
    print("-" * 80)
    print()
    
    # Calculate VLM processing savings
    print("=" * 80)
    print("VLM PROCESSING IMPACT (Estimated)")
    print("=" * 80)
    print()
    
    # Assume 3.5 seconds per frame for VLM processing (from our tests)
    vlm_time_per_frame = 3.5
    
    vlm_standard = len(frames_standard) * vlm_time_per_frame
    vlm_adaptive = len(frames_adaptive) * vlm_time_per_frame
    vlm_windowed = len(frames_windowed) * vlm_time_per_frame
    vlm_combined = len(frames_combined) * vlm_time_per_frame
    
    print(f"{'Method':<30} {'VLM Time':<15} {'Savings':<15} {'Cost Reduction'}")
    print("-" * 80)
    print(f"{'Standard':<30} {f'{vlm_standard:.1f}s':<15} {'-':<15} {'0%'}")
    print(f"{'Adaptive Sampling':<30} {f'{vlm_adaptive:.1f}s':<15} {f'{vlm_standard-vlm_adaptive:.1f}s':<15} {f'{((vlm_standard-vlm_adaptive)/vlm_standard*100):.0f}%'}")
    print(f"{'Temporal Windowing':<30} {f'{vlm_windowed:.1f}s':<15} {f'{vlm_standard-vlm_windowed:.1f}s':<15} {f'{((vlm_standard-vlm_windowed)/vlm_standard*100):.0f}%'}")
    print(f"{'Combined (Best)':<30} {f'{vlm_combined:.1f}s':<15} {f'{vlm_standard-vlm_combined:.1f}s':<15} {f'{((vlm_standard-vlm_combined)/vlm_standard*100):.0f}%'}")
    print("-" * 80)
    print()
    
    print("💡 KEY INSIGHTS:")
    print(f"   • Adaptive sampling: ~50% fewer frames, ~50% cost reduction")
    print(f"   • Temporal windowing: Focus only on incident periods")
    print(f"   • Combined: Maximum efficiency for real-time monitoring")
    print()
    print("=" * 80)


async def test_full_pipeline_optimized():
    """Test full pipeline with optimizations."""
    
    print()
    print("=" * 80)
    print("FULL PIPELINE TEST - OPTIMIZED")
    print("=" * 80)
    print()
    
    video_path = Path("tests/fixtures/videos/1.mp4")
    
    # Enable adaptive sampling globally
    from src.core import video_processor
    processor = video_processor.VideoProcessor()
    processor.adaptive_sampling = True
    
    print("🚀 Processing with adaptive sampling enabled...")
    print()
    
    orchestrator = IncidentOrchestrator()
    
    start = time.time()
    result = await orchestrator.process_video(str(video_path))
    total_time = time.time() - start
    
    print()
    print("=" * 80)
    print("RESULTS")
    print("=" * 80)
    print()
    print(f"Status: {result.status.value}")
    print(f"Processing Time: {total_time:.1f}s")
    
    if result.qualification:
        print(f"Incident Type: {result.qualification.incident_type.value}")
        print(f"Severity: {result.qualification.severity_score}/100")
        print(f"Confidence: {result.qualification.confidence:.0%}")
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    print()
    asyncio.run(test_optimization_comparison())
    # asyncio.run(test_full_pipeline_optimized())
