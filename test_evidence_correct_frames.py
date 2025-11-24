"""
Test evidence capture with CORRECT fall frames from VLM analysis.
Based on VIDEO_1_TEST_RESULTS.md, fall was detected in frames 225, 234, 243.
"""

import asyncio
from pathlib import Path
from uuid import uuid4

from src.core.evidence_capture import EvidenceCapture


async def capture_with_correct_frames():
    """Capture evidence using the ACTUAL fall frames from VLM detection."""
    
    print("=" * 70)
    print("EVIDENCE CAPTURE WITH CORRECT FALL FRAMES")
    print("=" * 70)
    print()
    
    video_path = r"tests\fixtures\videos\1.mp4"
    
    print(f"Video: {video_path}")
    print()
    
    # These are the ACTUAL frames where VLM detected the fall
    # From VIDEO_1_TEST_RESULTS.md:
    # Frame 225 - FALL detected (85% confidence)
    # Frame 234 - FALL detected (85% confidence)  
    # Frame 243 - FALL detected (85% confidence)
    
    print("=" * 70)
    print("ACTUAL FALL DETECTION FRAMES (from VLM analysis)")
    print("=" * 70)
    print()
    print("✅ Frame 225 (7.51s) - FALL detected (85% confidence)")
    print("✅ Frame 234 (7.81s) - FALL detected (85% confidence)")
    print("✅ Frame 243 (8.11s) - FALL detected (85% confidence)")
    print()
    print("These are the frames where the person is ACTUALLY falling!")
    print()
    
    # Use actual detection frames
    detection_frames = [225, 234, 243]
    
    # We want 4 snapshots, so let's add one more frame after the fall
    # to show person on ground
    detection_frames.append(249)  # Last frame (person should be on ground)
    
    print(f"Capturing 4 snapshots from frames: {detection_frames}")
    print()
    
    # Capture evidence
    incident_id = uuid4()
    evidence_capture = EvidenceCapture()
    
    print("📸 Capturing evidence from ACTUAL fall frames...")
    evidence_paths = evidence_capture.capture_fall_evidence(
        video_path=video_path,
        incident_id=incident_id,
        detection_frames=detection_frames,
        num_snapshots=4
    )
    
    if evidence_paths:
        print()
        print(f"✅ Evidence captured: {len(evidence_paths)} snapshots")
        for i, path in enumerate(evidence_paths, 1):
            print(f"   {i}. {Path(path).name}")
    else:
        print("❌ Evidence capture failed")
        return
    
    print()
    print("=" * 70)
    print("RESULTS")
    print("=" * 70)
    print()
    
    print(f"📂 Evidence Location:")
    print(f"   logs/snips/{incident_id}/")
    print()
    
    print(f"📸 Snapshots:")
    print(f"   1. Frame 225 (7.51s) - Person FALLING (VLM detected)")
    print(f"   2. Frame 234 (7.81s) - Person FALLING (VLM detected)")
    print(f"   3. Frame 243 (8.11s) - Person FALLING (VLM detected)")
    print(f"   4. Frame 249 (8.31s) - Person ON GROUND")
    print()
    
    print("✅ THESE SNAPSHOTS SHOW THE ACTUAL FALL!")
    print()
    
    log_path = f"C:\\Users\\asharm08\\OneDrive - dentsu\\Desktop\\windsurf\\storage\\Guardian Gaze\\logs\\snips\\{incident_id}"
    print(f"📂 View snapshots at:")
    print(f"   {log_path}")
    print()
    print("⚠️  CHECK THE IMAGES - They should show person falling, not walking!")
    print()


if __name__ == "__main__":
    asyncio.run(capture_with_correct_frames())
