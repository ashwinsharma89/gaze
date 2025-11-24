"""
Test smart adaptive sampling - automatically disables for short videos.
"""

import asyncio
import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.orchestrator import IncidentOrchestrator
from src.config import settings


async def test_video(video_name: str, expected: str):
    """Test a single video with smart adaptive sampling."""
    
    print("=" * 80)
    print(f"TESTING: {video_name}")
    print("=" * 80)
    print(f"Expected: {expected}")
    print()
    
    video_path = Path(f"tests/fixtures/videos/{video_name}")
    
    if not video_path.exists():
        print(f"❌ Video not found: {video_path}")
        return None
    
    orchestrator = IncidentOrchestrator()
    
    import time
    start = time.time()
    
    # Use default settings (smart adaptive sampling enabled)
    result = await orchestrator.process_video(str(video_path))
    
    elapsed = time.time() - start
    
    print()
    print("=" * 80)
    print("RESULTS")
    print("=" * 80)
    print()
    
    print(f"📊 Status: {result.status.value}")
    print(f"📊 Frames: {len(result.frames)}")
    print(f"📊 Detections: {len(result.detections)}")
    print(f"⏱️  Time: {elapsed:.1f}s")
    print()
    
    if result.qualification:
        q = result.qualification
        print("✅ INCIDENT QUALIFIED")
        print(f"   Type: {q.incident_type.value}")
        print(f"   Severity: {q.severity_score}/100 ({q.severity_level.value})")
        print(f"   Confidence: {q.confidence:.1%}")
        is_correct = "FALL" in expected.upper()
    else:
        print("✅ NO INCIDENT")
        is_correct = "NO" in expected.upper() or "NORMAL" in expected.upper()
    
    print()
    if is_correct:
        print("✅ CORRECT RESULT")
    else:
        print("❌ INCORRECT RESULT")
    
    print()
    print("=" * 80)
    print()
    
    return {
        'video': video_name,
        'expected': expected,
        'status': result.status.value,
        'frames': len(result.frames),
        'detections': len(result.detections),
        'qualified': result.qualification is not None,
        'severity': result.qualification.severity_score if result.qualification else 0,
        'confidence': result.qualification.confidence if result.qualification else 0,
        'time': elapsed,
        'correct': is_correct
    }


async def main():
    """Test multiple videos with smart adaptive sampling."""
    
    print()
    print("=" * 80)
    print("SMART ADAPTIVE SAMPLING TEST")
    print("=" * 80)
    print()
    print("Configuration:")
    print(f"  Model: {settings.vlm_detailed_model}")
    print(f"  Frame Rate: {settings.video_frame_rate} FPS")
    print(f"  Smart Adaptive: ENABLED")
    print(f"  Threshold: 10 seconds (disabled for videos < 10s)")
    print(f"  High Confidence Exception: 95%+ allows single frame")
    print()
    
    # Test videos
    tests = [
        ("1.mp4", "FALL DETECTED"),
        ("2.mp4", "FALL DETECTED"),
        ("4.mp4", "NO INCIDENT"),
        ("5.mp4", "NO INCIDENT"),
        ("6.mp4", "NO INCIDENT"),
    ]
    
    results = []
    
    for video, expected in tests:
        result = await test_video(video, expected)
        if result:
            results.append(result)
    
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
        
        print(f"{'Video':<10} {'Expected':<15} {'Result':<12} {'Frames':<8} {'Detections':<12} {'Severity':<10} {'Status'}")
        print("-" * 80)
        
        for r in results:
            status = "✅" if r['correct'] else "❌"
            result_str = "FALL" if r['qualified'] else "NORMAL"
            severity_str = f"{r['severity']}/100" if r['qualified'] else "-"
            print(f"{r['video']:<10} {r['expected']:<15} {result_str:<12} {r['frames']:<8} {r['detections']:<12} {severity_str:<10} {status}")
        
        print("-" * 80)
        print()
        print(f"✅ Accuracy: {correct}/{total} ({accuracy:.0f}%)")
        print(f"⏱️  Total Time: {sum(r['time'] for r in results):.1f}s")
        print()
        
        if accuracy == 100:
            print("🎉 PERFECT! All videos classified correctly with smart adaptive sampling!")
        elif accuracy >= 80:
            print("✅ Good performance with smart adaptive sampling.")
        else:
            print("⚠️  Some issues detected. Review results above.")
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
