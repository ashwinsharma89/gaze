"""
Test all videos with 3 FPS and Claude Sonnet 4.5.
Comprehensive testing of the fall detection system.
"""

import asyncio
import sys
from pathlib import Path
import time

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.orchestrator import IncidentOrchestrator
from src.config import settings


async def test_video(orchestrator, video_path: Path, expected_result: str):
    """Test a single video."""
    
    print()
    print("=" * 80)
    print(f"TESTING: {video_path.name}")
    print("=" * 80)
    print(f"Expected: {expected_result}")
    print()
    
    start_time = time.time()
    
    try:
        result = await orchestrator.process_video(str(video_path))
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Extract metadata
        frames_analyzed = result.metadata.get('frames_analyzed', 0)
        detections = result.metadata.get('detections_count', 0)
        
        # Determine if result is correct
        is_fall_expected = "FALL" in expected_result.upper()
        is_fall_detected = result.status.value == "detected"
        is_correct = is_fall_expected == is_fall_detected
        
        print(f"📊 Status: {result.status.value}")
        print(f"📊 Frames: {frames_analyzed}")
        print(f"📊 Detections: {detections}")
        print(f"⏱️  Time: {processing_time:.1f}s")
        
        if frames_analyzed > 0:
            fps = frames_analyzed / processing_time
            print(f"⚡ Speed: {fps:.2f} FPS")
        
        print()
        
        if result.qualification:
            print(f"🎯 Type: {result.qualification.incident_type.value}")
            print(f"🎯 Severity: {result.qualification.severity_score}/100")
            print(f"🎯 Confidence: {result.qualification.confidence:.0%}")
            print(f"🎯 Supporting Frames: {len(result.qualification.supporting_frames)}")
            print()
        
        # Result
        if is_correct:
            print(f"✅ CORRECT: {expected_result}")
        else:
            print(f"❌ INCORRECT: Expected {expected_result}, got {result.status.value}")
        
        return {
            'video': video_path.name,
            'expected': expected_result,
            'detected': is_fall_detected,
            'correct': is_correct,
            'frames': frames_analyzed,
            'detections': detections,
            'time': processing_time,
            'severity': result.qualification.severity_score if result.qualification else 0,
            'confidence': result.qualification.confidence if result.qualification else 0
        }
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


async def main():
    """Test all videos."""
    
    print("=" * 80)
    print("GUARDIAN GAZE - COMPREHENSIVE VIDEO TESTING")
    print("=" * 80)
    print()
    print(f"Configuration:")
    print(f"  Model: {settings.vlm_detailed_model}")
    print(f"  Frame Rate: {settings.video_frame_rate} FPS")
    print(f"  Batch Size: {settings.vlm_batch_size}")
    print(f"  Two-Stage: {settings.enable_two_stage_analysis}")
    print()
    
    # Initialize orchestrator
    print("Initializing orchestrator...")
    orchestrator = IncidentOrchestrator()
    print("✅ Orchestrator ready")
    
    # Test videos
    videos = [
        ("tests/fixtures/videos/1.mp4", "FALL DETECTED"),
        ("tests/fixtures/videos/4.mp4", "NO INCIDENT"),
        ("tests/fixtures/videos/5.mp4", "NO INCIDENT"),
        ("tests/fixtures/videos/6.mp4", "NO INCIDENT"),
    ]
    
    results = []
    
    for video_path_str, expected in videos:
        video_path = Path(video_path_str)
        if video_path.exists():
            result = await test_video(orchestrator, video_path, expected)
            if result:
                results.append(result)
        else:
            print(f"⚠️  Video not found: {video_path}")
    
    # Summary
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()
    
    if results:
        correct = sum(1 for r in results if r['correct'])
        total = len(results)
        accuracy = (correct / total) * 100
        
        total_frames = sum(r['frames'] for r in results)
        total_time = sum(r['time'] for r in results)
        avg_fps = total_frames / total_time if total_time > 0 else 0
        
        print(f"📊 Videos Tested: {total}")
        print(f"✅ Correct: {correct}/{total} ({accuracy:.0f}%)")
        print(f"📊 Total Frames: {total_frames}")
        print(f"⏱️  Total Time: {total_time:.1f}s")
        print(f"⚡ Average Speed: {avg_fps:.2f} FPS")
        print()
        
        print("DETAILED RESULTS:")
        print("-" * 80)
        print(f"{'Video':<12} {'Expected':<15} {'Result':<10} {'Frames':<8} {'Time':<8} {'Severity':<10} {'Status'}")
        print("-" * 80)
        
        for r in results:
            status = "✅" if r['correct'] else "❌"
            result_str = "FALL" if r['detected'] else "NORMAL"
            print(f"{r['video']:<12} {r['expected']:<15} {result_str:<10} {r['frames']:<8} {r['time']:<8.1f} {r['severity']:<10} {status}")
        
        print("-" * 80)
        
        if accuracy == 100:
            print()
            print("🎉 PERFECT! All videos classified correctly!")
        elif accuracy >= 75:
            print()
            print("✅ Good performance, but some improvements needed.")
        else:
            print()
            print("⚠️  Performance needs improvement.")
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
