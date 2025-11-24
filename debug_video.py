"""
Debug video processing - show detailed VLM responses.
"""

import asyncio
import sys
from pathlib import Path

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

from src.core.video_processor import VideoProcessor
from src.integrations.vlm import AnthropicVLM
from src.config import settings


async def main():
    """Debug video processing with detailed output."""
    
    video_path = r"C:\Users\asharm08\OneDrive - dentsu\Desktop\windsurf\storage\Guardian Gaze\tests\fixtures\videos\1.mp4"
    
    print("=" * 70)
    print("GUARDIAN GAZE - DEBUG MODE")
    print("=" * 70)
    print()
    print(f"Video: {video_path}")
    print(f"Confidence Threshold: {settings.incident_confidence_threshold}")
    print()
    
    # Extract frames
    print("📹 Extracting frames...")
    processor = VideoProcessor()
    frames, error = processor.extract_frames(video_path)
    
    if error:
        print(f"❌ Error: {error}")
        return
    
    print(f"✅ Extracted {len(frames)} frames")
    print()
    
    # Analyze each frame
    print("🔍 Analyzing frames with Claude...")
    print("-" * 70)
    
    vlm = AnthropicVLM()
    
    for i, frame in enumerate(frames):
        print(f"\n📸 Frame {i+1}/{len(frames)} (timestamp: {frame.timestamp:.2f}s)")
        print(f"   Path: {frame.file_path}")
        
        try:
            response = await vlm.analyze_frame(
                frame_path=frame.file_path,
                timestamp=frame.timestamp,
                frame_number=frame.frame_number
            )
            
            print(f"   Incident Detected: {response.incident_detected}")
            print(f"   Incident Type: {response.incident_type}")
            print(f"   Confidence: {response.confidence:.2%}")
            print(f"   Severity Estimate: {response.severity_estimate}/100")
            print(f"   Description: {response.description[:150]}...")
            
            if response.key_observations:
                print(f"   Key Observations:")
                for obs in response.key_observations[:3]:
                    print(f"      • {obs}")
            
            # Check threshold
            if response.incident_detected:
                if response.confidence >= settings.incident_confidence_threshold:
                    print(f"   ✅ PASSES threshold ({settings.incident_confidence_threshold})")
                else:
                    print(f"   ⚠️  BELOW threshold ({settings.incident_confidence_threshold})")
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    print()
    print("=" * 70)
    print("DEBUG COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
